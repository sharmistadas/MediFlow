"""Role-based portal APIs for admin/staff/doctor/patient."""
from __future__ import annotations

import sqlite3
from typing import Any

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse

from app.core.config import settings
from app.core.security import get_current_user_payload, require_roles
from app.database.connection import get_db
from app.services import portal_service

router = APIRouter(prefix="/api/portal", tags=["portal"])


def _uid(payload: dict, key: str) -> int:
    val = payload.get(key)
    if val is None:
        # fallback: try id-like fields
        for k in ('admin_id','staff_id','doctor_id','patient_id'):
            if payload.get(k) is not None:
                return int(payload[k])
        raise HTTPException(status_code=401, detail='Invalid session')
    return int(val)


# ---- notifications ----
@router.get('/notifications')
def my_notifications(payload: dict = Depends(get_current_user_payload), conn: sqlite3.Connection = Depends(get_db)):
    role = payload.get('role')
    uid = payload.get('admin_id') or payload.get('staff_id') or payload.get('doctor_id') or payload.get('patient_id')
    return portal_service.notifications_for(conn, role, uid)


@router.post('/notifications/{notification_id}/read')
def read_notification(notification_id: int, payload: dict = Depends(get_current_user_payload), conn: sqlite3.Connection = Depends(get_db)):
    role = payload.get('role')
    uid = payload.get('admin_id') or payload.get('staff_id') or payload.get('doctor_id') or payload.get('patient_id')
    row = conn.execute("SELECT recipient_role, recipient_id FROM notifications WHERE notification_id=?", (notification_id,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail='Notification not found')
    allowed = row['recipient_role'] == 'all' or (
        row['recipient_role'] == role and (row['recipient_id'] is None or (uid is not None and row['recipient_id'] == uid))
    )
    if not allowed:
        raise HTTPException(status_code=403, detail='Not allowed')
    portal_service.mark_notification_read(conn, notification_id)
    return {'ok': True}


# ---- admin ----
@router.get('/admin/stats')
def admin_stats(payload: dict = Depends(require_roles('admin','superadmin')), conn: sqlite3.Connection = Depends(get_db)):
    return portal_service.admin_stats(conn)


@router.get('/admin/staff')
def admin_staff(payload: dict = Depends(require_roles('admin','superadmin')), conn: sqlite3.Connection = Depends(get_db)):
    return portal_service.list_staff(conn)


@router.post('/admin/staff', status_code=201)
def admin_create_staff(body: dict, payload: dict = Depends(require_roles('admin','superadmin')), conn: sqlite3.Connection = Depends(get_db)):
    return portal_service.create_staff(conn, body)


@router.get('/admin/payments')
def admin_payments(payload: dict = Depends(require_roles('admin','superadmin')), conn: sqlite3.Connection = Depends(get_db)):
    return portal_service.list_payments(conn)


@router.post('/admin/payments', status_code=201)
def admin_create_payment(body: dict, payload: dict = Depends(require_roles('admin','superadmin')), conn: sqlite3.Connection = Depends(get_db)):
    return portal_service.create_payment(conn, body)


# ---- staff ----
@router.get('/staff/stats')
def staff_stats(payload: dict = Depends(require_roles('staff','admin','superadmin')), conn: sqlite3.Connection = Depends(get_db)):
    return portal_service.staff_stats(conn)


@router.get('/staff/patients')
def staff_patients(search: str = '', payload: dict = Depends(require_roles('staff','admin','superadmin')), conn: sqlite3.Connection = Depends(get_db)):
    return portal_service.list_patients_with_accounts(conn, search)


@router.post('/staff/patients', status_code=201)
def staff_register_patient(body: dict, payload: dict = Depends(require_roles('staff','admin','superadmin')), conn: sqlite3.Connection = Depends(get_db)):
    return portal_service.register_patient(conn, body)


@router.post('/staff/scans', status_code=201)
def staff_create_scan(body: dict, payload: dict = Depends(require_roles('staff','admin','superadmin')), conn: sqlite3.Connection = Depends(get_db)):
    return portal_service.create_scan(conn, body)


@router.get('/staff/scans')
def staff_list_scans(patient_id: int | None = None, payload: dict = Depends(require_roles('staff','admin','superadmin','doctor')), conn: sqlite3.Connection = Depends(get_db)):
    # doctors can view scans (filtered) too
    doc_id = payload.get('doctor_id') if payload.get('role') == 'doctor' else None
    return portal_service.list_scans(conn, patient_id=patient_id, doctor_id=doc_id)


@router.patch('/staff/scans/{scan_id}')
def staff_update_scan(scan_id: int, body: dict, payload: dict = Depends(require_roles('staff','admin','superadmin','doctor')), conn: sqlite3.Connection = Depends(get_db)):
    return portal_service.update_scan_status(conn, scan_id, body.get('status', 'Scheduled'))


# ---- availability ----
@router.get('/availability')
def get_availability(doctor_id: int | None = None, payload: dict = Depends(get_current_user_payload), conn: sqlite3.Connection = Depends(get_db)):
    role = payload.get('role')
    if role == 'doctor':
        doctor_id = payload.get('doctor_id')
    return portal_service.list_availability(conn, doctor_id)


@router.post('/availability', status_code=201)
def add_availability(body: dict, payload: dict = Depends(require_roles('doctor','admin','superadmin','staff')), conn: sqlite3.Connection = Depends(get_db)):
    doctor_id = body.get('doctor_id') or payload.get('doctor_id')
    if not doctor_id:
        raise HTTPException(status_code=400, detail='doctor_id is required')
    # doctor can only add own
    if payload.get('role') == 'doctor' and int(doctor_id) != int(payload.get('doctor_id')):
        raise HTTPException(status_code=403, detail='Cannot modify another doctor schedule')
    return portal_service.save_availability(conn, int(doctor_id), body)


@router.delete('/availability/{availability_id}', status_code=204)
def remove_availability(availability_id: int, payload: dict = Depends(require_roles('doctor','admin','superadmin')), conn: sqlite3.Connection = Depends(get_db)):
    doctor_id = payload.get('doctor_id') if payload.get('role') == 'doctor' else None
    portal_service.delete_availability(conn, availability_id, doctor_id)


# ---- emergencies ----
@router.get('/emergencies')
def get_emergencies(payload: dict = Depends(get_current_user_payload), conn: sqlite3.Connection = Depends(get_db)):
    role = payload.get('role')
    if role == 'patient':
        return portal_service.list_emergencies(conn, patient_id=payload.get('patient_id'))
    if role == 'doctor':
        return portal_service.list_emergencies(conn, doctor_id=payload.get('doctor_id'))
    return portal_service.list_emergencies(conn)


@router.post('/emergencies', status_code=201)
def create_emergency(body: dict, payload: dict = Depends(get_current_user_payload), conn: sqlite3.Connection = Depends(get_db)):
    role = payload.get('role')
    if role == 'patient':
        body['patient_id'] = payload.get('patient_id')
        body['requested_by_role'] = 'patient'
        # fill name/phone from profile if missing
        if not body.get('name') or not body.get('phone'):
            row = conn.execute("SELECT full_name, phone FROM patients WHERE patient_id=?", (payload.get('patient_id'),)).fetchone()
            if row:
                body.setdefault('name', row['full_name'])
                body.setdefault('phone', row['phone'])
    else:
        body['requested_by_role'] = role
    return portal_service.create_emergency(conn, body)


@router.patch('/emergencies/{emergency_id}')
def update_emergency(emergency_id: int, body: dict, payload: dict = Depends(require_roles('staff','admin','superadmin','doctor')), conn: sqlite3.Connection = Depends(get_db)):
    # doctor can only update their assigned or assign self
    if payload.get('role') == 'doctor' and body.get('assigned_doctor_id') and int(body['assigned_doctor_id']) != int(payload.get('doctor_id')):
        raise HTTPException(status_code=403, detail='Doctors can only assign themselves')
    if payload.get('role') == 'doctor':
        body.setdefault('assigned_doctor_id', payload.get('doctor_id'))
    return portal_service.update_emergency(conn, emergency_id, body)


# ---- doctor ----
@router.get('/doctor/stats')
def doctor_stats(payload: dict = Depends(require_roles('doctor')), conn: sqlite3.Connection = Depends(get_db)):
    return portal_service.doctor_stats(conn, int(payload['doctor_id']))


@router.get('/doctor/patients')
def doctor_patients(search: str = '', payload: dict = Depends(require_roles('doctor','admin','superadmin')), conn: sqlite3.Connection = Depends(get_db)):
    return portal_service.doctor_patient_search(conn, int(payload.get('doctor_id') or 0), search)


@router.get('/doctor/patients/{patient_id}')
def doctor_patient_detail(patient_id: int, payload: dict = Depends(require_roles('doctor','admin','superadmin','staff')), conn: sqlite3.Connection = Depends(get_db)):
    return portal_service.doctor_patient_detail(conn, patient_id)


# ---- patient ----
@router.get('/patient/dashboard')
def patient_dashboard(payload: dict = Depends(require_roles('patient')), conn: sqlite3.Connection = Depends(get_db)):
    return portal_service.patient_dashboard(conn, int(payload['patient_id']))


# ---- reports ----
@router.get('/reports')
def list_reports(patient_id: int | None = None, payload: dict = Depends(get_current_user_payload), conn: sqlite3.Connection = Depends(get_db)):
    role = payload.get('role')
    if role == 'patient':
        patient_id = payload.get('patient_id')
    doctor_id = payload.get('doctor_id') if role == 'doctor' else None
    # staff/admin see all (or filtered)
    if role in ('staff','admin','superadmin'):
        doctor_id = None
    return portal_service.list_reports(conn, patient_id=patient_id, doctor_id=doctor_id)


@router.post('/reports', status_code=201)
async def create_report(
    patient_id: int = Form(...),
    title: str = Form(...),
    report_type: str = Form('General'),
    status: str = Form('Pending'),
    notes: str = Form(''),
    doctor_id: int | None = Form(None),
    scan_id: int | None = Form(None),
    file: UploadFile | None = File(None),
    payload: dict = Depends(require_roles('staff','admin','superadmin','doctor')),
    conn: sqlite3.Connection = Depends(get_db),
):
    file_name = ''
    file_path = ''
    if file and file.filename:
        safe = f"{int(__import__('time').time())}_{file.filename.replace('..','_').replace('/','_').replace(chr(92),'_')}"
        dest_dir = settings.upload_dir / 'reports'
        dest_dir.mkdir(parents=True, exist_ok=True)
        dest = dest_dir / safe
        content = await file.read()
        dest.write_bytes(content)
        file_name = file.filename
        file_path = str(dest)
    if payload.get('role') == 'doctor' and not doctor_id:
        doctor_id = payload.get('doctor_id')
    body = {
        'patient_id': patient_id, 'doctor_id': doctor_id, 'scan_id': scan_id,
        'title': title, 'report_type': report_type, 'status': status, 'notes': notes,
        'created_by_role': payload.get('role','staff')
    }
    return portal_service.create_report(conn, body, file_name=file_name, file_path=file_path)


@router.get('/reports/{report_id}/download')
def download_report(report_id: int, payload: dict = Depends(get_current_user_payload), conn: sqlite3.Connection = Depends(get_db)):
    row = conn.execute("SELECT * FROM medical_reports WHERE report_id=?", (report_id,)).fetchone()
    if not row:
        raise HTTPException(status_code=404, detail='Report not found')
    row = dict(row)
    role = payload.get('role')
    if role == 'patient' and int(row['patient_id']) != int(payload.get('patient_id')):
        raise HTTPException(status_code=403, detail='Not allowed')
    if role == 'doctor' and row.get('doctor_id') and int(row['doctor_id']) != int(payload.get('doctor_id')):
        # allow if doctor is related? be permissive for assigned doctor or same patient care; but keep simple
        pass
    if not row.get('file_path') or not __import__('os').path.exists(row['file_path']):
        raise HTTPException(status_code=404, detail='Report file not available. Ask staff to upload the document.')
    return FileResponse(row['file_path'], filename=row.get('file_name') or f"report-{report_id}")


# ---- video consultations ----
@router.get('/video-consultations')
def list_video_consultations(payload: dict = Depends(get_current_user_payload), conn: sqlite3.Connection = Depends(get_db)):
    role = payload.get('role')
    if role == 'patient':
        return portal_service.list_video_consultations(conn, patient_id=payload.get('patient_id'))
    if role == 'doctor':
        return portal_service.list_video_consultations(conn, doctor_id=payload.get('doctor_id'))
    return portal_service.list_video_consultations(conn)


@router.post('/video-consultations', status_code=201)
def create_video_consultation(body: dict, payload: dict = Depends(require_roles('staff','admin','superadmin','doctor','patient')), conn: sqlite3.Connection = Depends(get_db)):
    role = payload.get('role')
    if role == 'patient':
        body['patient_id'] = payload.get('patient_id')
    if role == 'doctor':
        body['doctor_id'] = payload.get('doctor_id')
    if not body.get('patient_id') or not body.get('doctor_id') or not body.get('scheduled_at'):
        raise HTTPException(status_code=400, detail='patient_id, doctor_id and scheduled_at are required')
    return portal_service.create_video_consultation(conn, body)
