"""Dashboard statistics - all numbers come from SQL aggregate queries."""
from __future__ import annotations

import sqlite3


def get_stats(conn: sqlite3.Connection) -> dict:
    row = conn.execute(
        """SELECT
             (SELECT COUNT(*) FROM patients) AS total_patients,
             (SELECT COUNT(*) FROM doctors) AS total_doctors,
             (SELECT COUNT(*) FROM departments) AS total_departments,
             (SELECT COUNT(*) FROM appointments) AS total_appointments,
             (SELECT COUNT(*) FROM appointments WHERE appointment_date = date('now')) AS today_appointments,
             (SELECT COUNT(*) FROM appointments WHERE status = 'pending') AS pending_appointments,
             (SELECT COUNT(*) FROM appointments WHERE status = 'confirmed') AS confirmed_appointments,
             (SELECT COUNT(*) FROM appointments WHERE status = 'completed') AS completed_appointments,
             (SELECT COUNT(*) FROM appointments WHERE status = 'cancelled') AS cancelled_appointments"""
    ).fetchone()
    stats = dict(row)

    stats["recent_registrations"] = [
        dict(r) for r in conn.execute(
            """SELECT patient_id, full_name, city, registration_date
               FROM patients ORDER BY registration_date DESC, patient_id DESC LIMIT 5"""
        ).fetchall()
    ]
    stats["recent_appointments"] = [
        dict(r) for r in conn.execute(
            """SELECT a.appointment_id, a.appointment_date, a.appointment_time, a.status,
                      p.full_name AS patient_name, d.full_name AS doctor_name
               FROM appointments a
               JOIN patients p ON p.patient_id = a.patient_id
               JOIN doctors d ON d.doctor_id = a.doctor_id
               ORDER BY a.appointment_id DESC LIMIT 5"""
        ).fetchall()
    ]
    stats["status_breakdown"] = [
        dict(r) for r in conn.execute(
            """SELECT status, COUNT(*) AS total FROM appointments
               GROUP BY status ORDER BY total DESC"""
        ).fetchall()
    ]
    stats["department_stats"] = [
        dict(r) for r in conn.execute(
            """SELECT dep.name AS department_name,
                      COUNT(DISTINCT d.doctor_id) AS doctors,
                      COUNT(a.appointment_id) AS appointments
               FROM departments dep
               LEFT JOIN doctors d ON d.department_id = dep.department_id
               LEFT JOIN appointments a ON a.department_id = dep.department_id
               GROUP BY dep.department_id, dep.name
               ORDER BY appointments DESC, dep.name"""
        ).fetchall()
    ]
    return stats
