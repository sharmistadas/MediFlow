"""Portal service: role-specific operations for admin/staff/doctor/patient."""
from __future__ import annotations

import sqlite3
from datetime import datetime, date

from fastapi import HTTPException

from app.core.security import hash_password
from app.services.patient_service import (
    duplicate_patient_conflict,
    integrity_conflict_detail,
    unique_generated_email,
)


def _rows(rows) -> list[dict]:
    return [dict(r) for r in rows]


def _row(row) -> dict | None:
    return dict(row) if row else None


# -------------------- notifications --------------------

def notifications_for(conn: sqlite3.Connection, role: str, user_id: int | None) -> list[dict]:
    if role == 'admin':
        return _rows(conn.execute(
            "SELECT * FROM notifications WHERE recipient_role IN ('admin','all') ORDER BY notification_id DESC LIMIT 50"
        ).fetchall())
    if user_id is None:
        return []
    return _rows(conn.execute(
        """SELECT * FROM notifications
           WHERE (recipient_role=? AND (recipient_id=? OR recipient_id IS NULL))
           ORDER BY notification_id DESC LIMIT 50""",
        (role, user_id)
    ).fetchall())


def mark_notification_read(conn: sqlite3.Connection, notification_id: int) -> None:
    conn.execute("UPDATE notifications SET is_read=1 WHERE notification_id=?", (notification_id,))


def create_notification(conn: sqlite3.Connection, role: str, recipient_id: int | None, title: str, message: str, ntype: str = 'info') -> None:
    conn.execute(
        "INSERT INTO notifications (recipient_role, recipient_id, title, message, type) VALUES (?,?,?,?,?)",
        (role, recipient_id, title, message, ntype),
    )


# -------------------- admin --------------------

def admin_stats(conn: sqlite3.Connection) -> dict:
    row = conn.execute(
        """SELECT
             (SELECT COUNT(*) FROM patients) AS total_patients,
             (SELECT COUNT(*) FROM patients WHERE date(registration_date)=date('now')) AS today_patients,
             (SELECT COUNT(*) FROM doctors) AS total_doctors,
             (SELECT COUNT(*) FROM staff WHERE is_active=1) AS total_staff,
             (SELECT COUNT(*) FROM departments) AS total_departments,
             (SELECT COUNT(*) FROM appointments) AS total_appointments,
             (SELECT COUNT(*) FROM appointments WHERE appointment_date=date('now')) AS today_appointments,
             (SELECT COUNT(*) FROM appointments WHERE status='completed') AS completed_appointments,
             (SELECT COUNT(*) FROM appointments WHERE status='pending') AS pending_appointments,
             (SELECT COUNT(*) FROM appointments WHERE status='cancelled') AS cancelled_appointments,
             (SELECT COUNT(*) FROM emergency_requests WHERE status IN ('Requested','Assigned','In Progress')) AS active_emergencies,
             (SELECT COALESCE(SUM(amount),0) FROM payments WHERE status='Completed' AND date(paid_at)=date('now')) AS today_revenue,
             (SELECT COALESCE(SUM(amount),0) FROM payments WHERE status='Completed' AND date(paid_at)>=date('now','-6 day')) AS weekly_revenue,
             (SELECT COALESCE(SUM(amount),0) FROM payments WHERE status='Completed' AND strftime('%Y-%m',paid_at)=strftime('%Y-%m','now')) AS monthly_revenue,
             (SELECT COALESCE(SUM(amount),0) FROM payments WHERE status='Completed' AND strftime('%Y',paid_at)=strftime('%Y','now')) AS yearly_revenue,
             (SELECT COALESCE(SUM(amount),0) FROM payments WHERE status='Completed' AND category='Booking') AS booking_revenue,
             (SELECT COALESCE(SUM(amount),0) FROM payments WHERE status='Completed' AND category='Consultation') AS consultation_revenue,
             (SELECT COALESCE(SUM(amount),0) FROM payments WHERE status='Completed' AND category='Scanning') AS scanning_revenue,
             (SELECT COALESCE(SUM(amount),0) FROM payments WHERE status='Pending') AS pending_payments,
             (SELECT COALESCE(SUM(amount),0) FROM payments WHERE status='Completed') AS completed_payments
        """
    ).fetchone()
    data = dict(row)
    data['recent_registrations'] = _rows(conn.execute(
        "SELECT patient_id, full_name, city, registration_date FROM patients ORDER BY patient_id DESC LIMIT 5").fetchall())
    data['recent_appointments'] = _rows(conn.execute(
        """SELECT a.appointment_id,a.appointment_date,a.appointment_time,a.status,
                  p.full_name AS patient_name,d.full_name AS doctor_name
           FROM appointments a JOIN patients p ON p.patient_id=a.patient_id
           JOIN doctors d ON d.doctor_id=a.doctor_id ORDER BY a.appointment_id DESC LIMIT 5""").fetchall())
    data['status_breakdown'] = _rows(conn.execute(
        "SELECT status, COUNT(*) AS total FROM appointments GROUP BY status ORDER BY total DESC").fetchall())
    data['department_stats'] = _rows(conn.execute(
        """SELECT dep.name AS department_name,
                  COUNT(DISTINCT d.doctor_id) AS doctors,
                  COUNT(a.appointment_id) AS appointments,
                  COALESCE(SUM(CASE WHEN pay.status='Completed' THEN pay.amount END),0) AS revenue
           FROM departments dep
           LEFT JOIN doctors d ON d.department_id=dep.department_id
           LEFT JOIN appointments a ON a.department_id=dep.department_id
           LEFT JOIN payments pay ON pay.appointment_id=a.appointment_id
           GROUP BY dep.department_id, dep.name ORDER BY appointments DESC""").fetchall())
    return data


def list_staff(conn: sqlite3.Connection) -> list[dict]:
    return _rows(conn.execute(
        "SELECT staff_id, username, full_name, email, phone, role, is_active, created_at FROM staff ORDER BY staff_id DESC"
    ).fetchall())


def create_staff(conn: sqlite3.Connection, payload: dict) -> dict:
    username = (payload.get('username') or '').strip().lower()
    full_name = (payload.get('full_name') or '').strip()
    password = payload.get('password') or ''
    if not username or not full_name or len(password) < 6:
        raise HTTPException(status_code=422, detail='username, full_name, and password (min 6 chars) are required')
    try:
        cur = conn.execute(
            """INSERT INTO staff (username, full_name, email, phone, password_hash, role, is_active)
               VALUES (?,?,?,?,?,?,1)""",
            (username, full_name, (payload.get('email') or '').strip().lower(),
             (payload.get('phone') or '').strip(), hash_password(password), (payload.get('role') or 'staff').strip() or 'staff')
        )
    except sqlite3.IntegrityError as e:
        raise HTTPException(status_code=409, detail='Staff username already exists') from e
    return dict(conn.execute("SELECT staff_id, username, full_name, email, phone, role, is_active, created_at FROM staff WHERE staff_id=?", (cur.lastrowid,)).fetchone())


def list_payments(conn: sqlite3.Connection) -> list[dict]:
    return _rows(conn.execute(
        """SELECT pay.*, p.full_name AS patient_name
           FROM payments pay JOIN patients p ON p.patient_id=pay.patient_id
           ORDER BY pay.payment_id DESC LIMIT 200""").fetchall())


def create_payment(conn: sqlite3.Connection, payload: dict) -> dict:
    paid_at = payload.get('paid_at')
    if payload.get('status') == 'Completed' and not paid_at:
        paid_at = datetime.now().isoformat(sep=' ', timespec='seconds')
    cur = conn.execute(
        """INSERT INTO payments (patient_id,appointment_id,scan_id,category,amount,status,payment_method,notes,paid_at)
           VALUES (?,?,?,?,?,?,?,?,?)""",
        (payload['patient_id'], payload.get('appointment_id'), payload.get('scan_id'), payload['category'],
         float(payload.get('amount',0)), payload.get('status','Pending'), payload.get('payment_method','Cash'),
         payload.get('notes',''), paid_at)
    )
    return dict(conn.execute("SELECT * FROM payments WHERE payment_id=?", (cur.lastrowid,)).fetchone())
 

# -------------------- staff / patient registration --------------------

def staff_stats(conn: sqlite3.Connection) -> dict:
    row = conn.execute(
        """SELECT
            (SELECT COUNT(*) FROM patients) AS total_patients,
            (SELECT COUNT(*) FROM appointments WHERE appointment_date=date('now')) AS today_appointments,
            (SELECT COUNT(*) FROM scanning_appointments WHERE scan_date=date('now')) AS today_scans,
            (SELECT COUNT(*) FROM emergency_requests WHERE status IN ('Requested','Assigned','In Progress')) AS active_emergencies,
            (SELECT COUNT(*) FROM payments WHERE status='Pending') AS pending_payments
        """).fetchone()
    data = dict(row)
    data['recent_patients'] = _rows(conn.execute(
        """SELECT p.patient_id, p.full_name, p.phone, p.registration_date, pa.patient_code
           FROM patients p LEFT JOIN patient_accounts pa ON pa.patient_id=p.patient_id
           ORDER BY p.patient_id DESC LIMIT 6""").fetchall())
    data['upcoming_scans'] = _rows(conn.execute(
        """SELECT s.scan_id,s.scan_type,s.scan_date,s.scan_time,s.status,p.full_name as patient_name
           FROM scanning_appointments s JOIN patients p ON p.patient_id=s.patient_id
           ORDER BY s.scan_date DESC, s.scan_time DESC LIMIT 6""").fetchall())
    return data


def register_patient(conn: sqlite3.Connection, payload: dict) -> dict:
    reg = payload.get('registration_date') or date.today().isoformat()
    full_name = (payload.get('full_name') or '').strip()
    phone = (payload.get('phone') or '').strip()
    gender = (payload.get('gender') or '').strip()
    email = (payload.get('email') or '').strip().lower()
    try:
        age = int(payload['age'])
    except (KeyError, TypeError, ValueError) as exc:
        raise HTTPException(status_code=422, detail='A valid numeric age is required') from exc
    if not full_name or not phone or gender not in ('Male', 'Female', 'Other') or not (0 <= age <= 120):
        raise HTTPException(status_code=422, detail='full_name, valid age, gender and phone are required')
    # The patients table requires a unique non-null email; derive a guaranteed
    # unique one from the phone number when the front-desk form leaves email blank.
    if not email:
        email = unique_generated_email(conn, phone)
    conflict = duplicate_patient_conflict(conn, phone, email)
    if conflict:
        raise HTTPException(status_code=409, detail=conflict)
    try:
        cur = conn.execute(
            """INSERT INTO patients (full_name, age, gender, phone, email, address, city, registration_date)
               VALUES (?,?,?,?,?,?,?,?)""",
            (full_name, age, gender, phone, email,
             payload.get('address',''), payload.get('city','Bhubaneswar'), reg)
        )
    except sqlite3.IntegrityError as e:
        raise HTTPException(status_code=409, detail=integrity_conflict_detail(e)) from e
    patient_id = cur.lastrowid
    code = f"PAT-{patient_id:04d}"
    password = payload.get('password') or 'patient123'
    conn.execute(
        """INSERT OR IGNORE INTO patient_accounts (patient_id, patient_code, password_hash, is_active)
           VALUES (?,?,?,1)""", (patient_id, code, hash_password(password)))
    if payload.get('registration_fee'):
        status = payload.get('payment_status','Pending')
        paid_at = datetime.now().isoformat(sep=' ', timespec='seconds') if status == 'Completed' else None
        conn.execute(
            """INSERT INTO payments (patient_id,category,amount,status,payment_method,notes,paid_at)
               VALUES (?,?,?,?,?,?,?)""",
            (patient_id,'Registration',float(payload['registration_fee']), status, payload.get('payment_method','Cash'), 'Registration fee', paid_at)
        )
    create_notification(conn,'patient',patient_id,'Welcome to MediFlow',f'Your account is ready. Patient ID: {code}.','info')
    create_notification(conn,'admin',None,'New patient registered',f"{full_name} ({code}) was registered.",'info')
    data = dict(conn.execute("SELECT * FROM patients WHERE patient_id=?", (patient_id,)).fetchone())
    data['patient_code'] = code
    data['temporary_password'] = password
    return data


def list_patients_with_accounts(conn: sqlite3.Connection, search: str = '') -> list[dict]:
    sql = """SELECT p.*, pa.patient_code, pa.is_active as account_active
             FROM patients p LEFT JOIN patient_accounts pa ON pa.patient_id=p.patient_id WHERE 1=1"""
    params=[]
    if search:
        t=f"%{search}%"
        sql += " AND (p.full_name LIKE ? OR p.phone LIKE ? OR IFNULL(pa.patient_code,'') LIKE ?)"
        params.extend([t,t,t])
    sql += " ORDER BY p.patient_id DESC LIMIT 300"
    return _rows(conn.execute(sql, params).fetchall())


def create_scan(conn: sqlite3.Connection, payload: dict) -> dict:
    cur = conn.execute(
        """INSERT INTO scanning_appointments (patient_id,doctor_id,department_id,scan_type,scan_date,scan_time,status,notes)
           VALUES (?,?,?,?,?,?,?,?)""",
        (payload['patient_id'], payload.get('doctor_id'), payload.get('department_id'), payload['scan_type'],
         payload['scan_date'], payload['scan_time'], payload.get('status','Scheduled'), payload.get('notes',''))
    )
    scan_id = cur.lastrowid
    if payload.get('fee'):
        status = payload.get('payment_status','Pending')
        paid_at = datetime.now().isoformat(sep=' ', timespec='seconds') if status == 'Completed' else None
        conn.execute(
            """INSERT INTO payments (patient_id,scan_id,category,amount,status,payment_method,notes,paid_at)
               VALUES (?,?,?,?,?,?,?,?)""",
            (payload['patient_id'], scan_id, 'Scanning', float(payload['fee']), status,
             payload.get('payment_method','Cash'), payload['scan_type'], paid_at)
        )
    create_notification(conn,'patient',payload['patient_id'],'Scanning appointment scheduled',f"{payload['scan_type']} on {payload['scan_date']} {payload['scan_time']}.",'reminder')
    return dict(conn.execute("SELECT * FROM scanning_appointments WHERE scan_id=?", (scan_id,)).fetchone())


def list_scans(conn: sqlite3.Connection, patient_id: int | None = None, doctor_id: int | None = None) -> list[dict]:
    sql = """SELECT s.*, p.full_name AS patient_name, pa.patient_code, d.full_name AS doctor_name, dep.name AS department_name
             FROM scanning_appointments s
             JOIN patients p ON p.patient_id=s.patient_id
             LEFT JOIN patient_accounts pa ON pa.patient_id=p.patient_id
             LEFT JOIN doctors d ON d.doctor_id=s.doctor_id
             LEFT JOIN departments dep ON dep.department_id=s.department_id WHERE 1=1"""
    params=[]
    if patient_id: sql += " AND s.patient_id=?"; params.append(patient_id)
    if doctor_id: sql += " AND s.doctor_id=?"; params.append(doctor_id)
    sql += " ORDER BY s.scan_date DESC, s.scan_time DESC LIMIT 300"
    return _rows(conn.execute(sql, params).fetchall())


def update_scan_status(conn: sqlite3.Connection, scan_id: int, status: str) -> dict:
    row = conn.execute("SELECT * FROM scanning_appointments WHERE scan_id=?", (scan_id,)).fetchone()
    if not row: raise HTTPException(status_code=404, detail='Scan not found')
    conn.execute("UPDATE scanning_appointments SET status=?, updated_at=datetime('now') WHERE scan_id=?", (status, scan_id))
    row = dict(conn.execute("SELECT * FROM scanning_appointments WHERE scan_id=?", (scan_id,)).fetchone())
    create_notification(conn,'patient', row['patient_id'], 'Scan status updated', f"Your scan ({row['scan_type']}) status is now: {status}.", 'info')
    return row


def list_availability(conn: sqlite3.Connection, doctor_id: int | None = None) -> list[dict]:
    sql = """SELECT da.*, d.full_name AS doctor_name, dep.name AS department_name
             FROM doctor_availability da JOIN doctors d ON d.doctor_id=da.doctor_id
             LEFT JOIN departments dep ON dep.department_id=d.department_id WHERE 1=1"""
    params=[]
    if doctor_id: sql += " AND da.doctor_id=?"; params.append(doctor_id)
    sql += " ORDER BY d.full_name, da.availability_id DESC"
    return _rows(conn.execute(sql, params).fetchall())


def _as_bool(value, default: bool = True) -> bool:
    """Parse boolean values coming from JSON or HTML form strings ('0'/'false' => False)."""
    if value is None:
        return default
    if isinstance(value, bool):
        return value
    if isinstance(value, (int, float)):
        return bool(value)
    text = str(value).strip().lower()
    if text in ('', '0', 'false', 'no', 'off', 'none', 'null'):
        return False
    return True


def save_availability(conn: sqlite3.Connection, doctor_id: int, payload: dict) -> dict:
    cur = conn.execute(
        """INSERT INTO doctor_availability (doctor_id,day_of_week,start_time,end_time,slot_minutes,is_available,note)
           VALUES (?,?,?,?,?,?,?)""",
        (doctor_id, payload['day_of_week'], payload['start_time'], payload['end_time'],
         int(payload.get('slot_minutes') or 30), 1 if _as_bool(payload.get('is_available'), True) else 0,
         payload.get('note',''))
    )
    return dict(conn.execute("SELECT * FROM doctor_availability WHERE availability_id=?", (cur.lastrowid,)).fetchone())


def delete_availability(conn: sqlite3.Connection, availability_id: int, doctor_id: int | None = None) -> None:
    row = conn.execute("SELECT * FROM doctor_availability WHERE availability_id=?", (availability_id,)).fetchone()
    if not row: raise HTTPException(status_code=404, detail='Availability not found')
    if doctor_id and row['doctor_id'] != doctor_id: raise HTTPException(status_code=403, detail='Not allowed')
    conn.execute("DELETE FROM doctor_availability WHERE availability_id=?", (availability_id,))


def create_emergency(conn: sqlite3.Connection, payload: dict) -> dict:
    cur = conn.execute(
        """INSERT INTO emergency_requests (patient_id,requested_by_role,name,phone,details,status,assigned_doctor_id)
           VALUES (?,?,?,?,?,'Requested',?)""",
        (payload.get('patient_id'), payload.get('requested_by_role','patient'), payload.get('name',''),
         payload.get('phone',''), payload.get('details',''), payload.get('assigned_doctor_id'))
    )
    create_notification(conn,'staff',None,'Emergency request received',f"Emergency request from {payload.get('name','a patient')}.","alert")
    create_notification(conn,'admin',None,'Emergency request received',f"Emergency request from {payload.get('name','a patient')}.","alert")
    return dict(conn.execute("SELECT * FROM emergency_requests WHERE emergency_id=?", (cur.lastrowid,)).fetchone())


def list_emergencies(conn: sqlite3.Connection, patient_id: int | None = None, doctor_id: int | None = None) -> list[dict]:
    sql = """SELECT e.*, p.full_name AS patient_name, d.full_name AS assigned_doctor_name
             FROM emergency_requests e
             LEFT JOIN patients p ON p.patient_id=e.patient_id
             LEFT JOIN doctors d ON d.doctor_id=e.assigned_doctor_id WHERE 1=1"""
    params=[]
    if patient_id: sql += " AND e.patient_id=?"; params.append(patient_id)
    if doctor_id: sql += " AND e.assigned_doctor_id=?"; params.append(doctor_id)
    sql += " ORDER BY e.emergency_id DESC LIMIT 200"
    return _rows(conn.execute(sql, params).fetchall())


def update_emergency(conn: sqlite3.Connection, emergency_id: int, payload: dict) -> dict:
    row = conn.execute("SELECT * FROM emergency_requests WHERE emergency_id=?", (emergency_id,)).fetchone()
    if not row: raise HTTPException(status_code=404, detail='Emergency request not found')
    # Status-only updates from the staff/doctor boards send an empty details field;
    # keep existing notes instead of silently erasing them.
    details = payload.get('details')
    if details is None or (isinstance(details, str) and not details.strip()):
        details = row['details']
    conn.execute(
        """UPDATE emergency_requests SET status=?, assigned_doctor_id=?, details=?, updated_at=datetime('now') WHERE emergency_id=?""",
        (payload.get('status') or row['status'],
         payload.get('assigned_doctor_id', row['assigned_doctor_id']),
         details, emergency_id)
    )
    row = dict(conn.execute("SELECT * FROM emergency_requests WHERE emergency_id=?", (emergency_id,)).fetchone())
    if row['patient_id']:
        create_notification(conn,'patient', row['patient_id'], 'Emergency request update', f"Your emergency request status: {row['status']}.", 'alert')
    if row['assigned_doctor_id']:
        create_notification(conn,'doctor', row['assigned_doctor_id'], 'Emergency case assigned/updated', f"Emergency case #{row['emergency_id']} status: {row['status']}.", 'alert')
    return row

# -------------------- doctor --------------------

def doctor_stats(conn: sqlite3.Connection, doctor_id: int) -> dict:
    row = conn.execute(
        """SELECT
            (SELECT COUNT(*) FROM appointments WHERE doctor_id=?) AS total_appointments,
            (SELECT COUNT(*) FROM appointments WHERE doctor_id=? AND status='pending') AS pending_appointments,
            (SELECT COUNT(*) FROM appointments WHERE doctor_id=? AND status='completed') AS completed_appointments,
            (SELECT COUNT(*) FROM appointments WHERE doctor_id=? AND appointment_date=date('now')) AS today_appointments,
            (SELECT COUNT(*) FROM emergency_requests WHERE assigned_doctor_id=? AND status IN ('Requested','Assigned','In Progress')) AS emergency_cases,
            (SELECT COUNT(*) FROM scanning_appointments WHERE doctor_id=? ) AS scan_cases
        """, (doctor_id,doctor_id,doctor_id,doctor_id,doctor_id,doctor_id)).fetchone()
    data = dict(row)
    data['today_schedule'] = _rows(conn.execute(
        """SELECT a.appointment_id,a.appointment_date,a.appointment_time,a.status,a.reason,
                  p.full_name AS patient_name, pa.patient_code
           FROM appointments a JOIN patients p ON p.patient_id=a.patient_id
           LEFT JOIN patient_accounts pa ON pa.patient_id=p.patient_id
           WHERE a.doctor_id=? AND a.appointment_date >= date('now')
           ORDER BY a.appointment_date, a.appointment_time LIMIT 20""", (doctor_id,)).fetchall())
    return data


def doctor_patient_search(conn: sqlite3.Connection, doctor_id: int, query: str) -> list[dict]:
    q = (query or '').strip()
    if not q:
        # Default view: patients this doctor has appointments with, falling back
        # to recent patients when the doctor has no appointments yet.
        rows = conn.execute(
            """SELECT DISTINCT p.*, pa.patient_code
               FROM patients p
               LEFT JOIN patient_accounts pa ON pa.patient_id=p.patient_id
               JOIN appointments a ON a.patient_id=p.patient_id
               WHERE a.doctor_id=? ORDER BY p.patient_id DESC LIMIT 50""",
            (doctor_id,)
        ).fetchall()
        if not rows:
            rows = conn.execute(
                """SELECT p.*, pa.patient_code
                   FROM patients p
                   LEFT JOIN patient_accounts pa ON pa.patient_id=p.patient_id
                   ORDER BY p.patient_id DESC LIMIT 50"""
            ).fetchall()
        return _rows(rows)
    t = f"%{q}%"
    return _rows(conn.execute(
        """SELECT DISTINCT p.*, pa.patient_code
           FROM patients p
           LEFT JOIN patient_accounts pa ON pa.patient_id=p.patient_id
           LEFT JOIN appointments a ON a.patient_id=p.patient_id
           WHERE (p.full_name LIKE ? OR IFNULL(pa.patient_code,'') LIKE ? OR p.phone LIKE ?)
           ORDER BY p.patient_id DESC LIMIT 50""",
        (t,t,t)
    ).fetchall())


def doctor_patient_detail(conn: sqlite3.Connection, patient_id: int) -> dict:
    p = conn.execute(
        """SELECT p.*, pa.patient_code FROM patients p
           LEFT JOIN patient_accounts pa ON pa.patient_id=p.patient_id WHERE p.patient_id=?""", (patient_id,)).fetchone()
    if not p: raise HTTPException(status_code=404, detail='Patient not found')
    data = dict(p)
    data['appointments'] = _rows(conn.execute(
        """SELECT a.*, d.full_name as doctor_name, dep.name as department_name
           FROM appointments a JOIN doctors d ON d.doctor_id=a.doctor_id
           JOIN departments dep ON dep.department_id=a.department_id
           WHERE a.patient_id=? ORDER BY a.appointment_date DESC LIMIT 20""", (patient_id,)).fetchall())
    data['scans'] = list_scans(conn, patient_id=patient_id)
    data['reports'] = list_reports(conn, patient_id=patient_id)
    return data


# -------------------- patient portal --------------------

def patient_dashboard(conn: sqlite3.Connection, patient_id: int) -> dict:
    p = conn.execute(
        """SELECT p.*, pa.patient_code FROM patients p
           LEFT JOIN patient_accounts pa ON pa.patient_id=p.patient_id WHERE p.patient_id=?""", (patient_id,)).fetchone()
    if not p: raise HTTPException(status_code=404, detail='Patient not found')
    data = {'profile': dict(p)}
    data['upcoming_appointments'] = _rows(conn.execute(
        """SELECT a.*, d.full_name AS doctor_name, dep.name AS department_name
           FROM appointments a JOIN doctors d ON d.doctor_id=a.doctor_id
           JOIN departments dep ON dep.department_id=a.department_id
           WHERE a.patient_id=? AND a.appointment_date >= date('now')
           ORDER BY a.appointment_date, a.appointment_time LIMIT 10""", (patient_id,)).fetchall())
    data['appointments'] = _rows(conn.execute(
        """SELECT a.*, d.full_name AS doctor_name, dep.name AS department_name
           FROM appointments a JOIN doctors d ON d.doctor_id=a.doctor_id
           JOIN departments dep ON dep.department_id=a.department_id
           WHERE a.patient_id=? ORDER BY a.appointment_date DESC LIMIT 20""", (patient_id,)).fetchall())
    data['scans'] = list_scans(conn, patient_id=patient_id)
    data['reports'] = list_reports(conn, patient_id=patient_id)
    data['notifications'] = notifications_for(conn, 'patient', patient_id)
    data['emergencies'] = list_emergencies(conn, patient_id=patient_id)
    data['consultations'] = _rows(conn.execute(
        """SELECT v.*, d.full_name AS doctor_name FROM video_consultations v
           JOIN doctors d ON d.doctor_id=v.doctor_id WHERE v.patient_id=?
           ORDER BY v.scheduled_at DESC LIMIT 20""", (patient_id,)).fetchall())
    return data


# -------------------- reports --------------------

def list_reports(conn: sqlite3.Connection, patient_id: int | None = None, doctor_id: int | None = None) -> list[dict]:
    sql = """SELECT r.*, p.full_name AS patient_name, pa.patient_code, d.full_name AS doctor_name
             FROM medical_reports r
             JOIN patients p ON p.patient_id=r.patient_id
             LEFT JOIN patient_accounts pa ON pa.patient_id=p.patient_id
             LEFT JOIN doctors d ON d.doctor_id=r.doctor_id WHERE 1=1"""
    params=[]
    if patient_id: sql += " AND r.patient_id=?"; params.append(patient_id)
    if doctor_id: sql += " AND r.doctor_id=?"; params.append(doctor_id)
    sql += " ORDER BY r.report_id DESC LIMIT 200"
    return _rows(conn.execute(sql, params).fetchall())


def create_report(conn: sqlite3.Connection, payload: dict, file_name: str = '', file_path: str = '') -> dict:
    cur = conn.execute(
        """INSERT INTO medical_reports (patient_id,doctor_id,scan_id,title,report_type,file_name,file_path,status,notes,created_by_role)
           VALUES (?,?,?,?,?,?,?,?,?,?)""",
        (payload['patient_id'], payload.get('doctor_id'), payload.get('scan_id'), payload['title'],
         payload.get('report_type','General'), file_name, file_path, payload.get('status','Pending'),
         payload.get('notes',''), payload.get('created_by_role','staff'))
    )
    create_notification(conn,'patient', payload['patient_id'], 'Medical report updated', f"Report '{payload['title']}' is {payload.get('status','Pending')}.", 'info')
    return dict(conn.execute("SELECT * FROM medical_reports WHERE report_id=?", (cur.lastrowid,)).fetchone())


# -------------------- video consultations --------------------

def create_video_consultation(conn: sqlite3.Connection, payload: dict) -> dict:
    room = payload.get('room_name') or f"mediflow-{payload['patient_id']}-{payload['doctor_id']}-{int(datetime.now().timestamp())}"
    join_url = payload.get('join_url') or f"https://meet.jit.si/{room}"
    cur = conn.execute(
        """INSERT INTO video_consultations (patient_id,doctor_id,appointment_id,scheduled_at,room_name,join_url,status,notes)
           VALUES (?,?,?,?,?,?,?,?)""",
        (payload['patient_id'], payload['doctor_id'], payload.get('appointment_id'), payload['scheduled_at'],
         room, join_url, payload.get('status','Scheduled'), payload.get('notes',''))
    )
    create_notification(conn,'patient', payload['patient_id'], 'Video consultation scheduled', f"Video consultation scheduled at {payload['scheduled_at']}.", 'reminder')
    create_notification(conn,'doctor', payload['doctor_id'], 'Video consultation scheduled', f"Video consultation scheduled at {payload['scheduled_at']}.", 'reminder')
    return dict(conn.execute("SELECT * FROM video_consultations WHERE consultation_id=?", (cur.lastrowid,)).fetchone())


def list_video_consultations(conn: sqlite3.Connection, patient_id: int | None = None, doctor_id: int | None = None) -> list[dict]:
    sql = """SELECT v.*, p.full_name AS patient_name, pa.patient_code, d.full_name AS doctor_name
             FROM video_consultations v
             JOIN patients p ON p.patient_id=v.patient_id
             LEFT JOIN patient_accounts pa ON pa.patient_id=p.patient_id
             JOIN doctors d ON d.doctor_id=v.doctor_id WHERE 1=1"""
    params=[]
    if patient_id: sql += " AND v.patient_id=?"; params.append(patient_id)
    if doctor_id: sql += " AND v.doctor_id=?"; params.append(doctor_id)
    sql += " ORDER BY v.scheduled_at DESC LIMIT 100"
    return _rows(conn.execute(sql, params).fetchall())
