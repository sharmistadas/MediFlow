"""PDF/DOCX report export endpoints."""
from __future__ import annotations

import io
import sqlite3
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import StreamingResponse

from app.core.security import get_current_user_payload, require_roles
from app.database.connection import get_db

router = APIRouter(prefix="/api/reports-export", tags=["reports-export"])


def _table_data(conn: sqlite3.Connection, kind: str) -> tuple[str, list[str], list[list[str]], str]:
    now = datetime.now().strftime('%Y-%m-%d %H:%M')
    if kind == 'daily':
        title = 'MediFlow Daily Hospital Report'
        headers = ['Metric', 'Value']
        row = conn.execute(
            """SELECT
                (SELECT COUNT(*) FROM patients WHERE date(registration_date)=date('now')) as regs,
                (SELECT COUNT(*) FROM appointments WHERE appointment_date=date('now')) as appts,
                (SELECT COUNT(*) FROM appointments WHERE appointment_date=date('now') AND status='completed') as completed,
                (SELECT COUNT(*) FROM appointments WHERE appointment_date=date('now') AND status='pending') as pending,
                (SELECT COALESCE(SUM(amount),0) FROM payments WHERE status='Completed' AND date(paid_at)=date('now')) as revenue
            """
        ).fetchone()
        rows = [
            ['Date', datetime.now().strftime('%Y-%m-%d')],
            ['New patient registrations', str(row['regs'])],
            ["Today's appointments", str(row['appts'])],
            ['Completed appointments', str(row['completed'])],
            ['Pending appointments', str(row['pending'])],
            ["Today's collected revenue (INR)", f"{row['revenue']:.2f}"],
        ]
        note = 'Includes collected (Completed) payments only. Cancelled/unpaid amounts are excluded from revenue.'
        return title, headers, rows, note
    if kind == 'revenue':
        title = 'MediFlow Revenue Report'
        headers = ['Category', 'Amount (INR)']
        row = conn.execute(
            """SELECT
                COALESCE(SUM(CASE WHEN status='Completed' AND date(paid_at)=date('now') THEN amount END),0) as today,
                COALESCE(SUM(CASE WHEN status='Completed' AND date(paid_at)>=date('now','-6 day') THEN amount END),0) as weekly,
                COALESCE(SUM(CASE WHEN status='Completed' AND strftime('%Y-%m',paid_at)=strftime('%Y-%m','now') THEN amount END),0) as monthly,
                COALESCE(SUM(CASE WHEN status='Completed' AND strftime('%Y',paid_at)=strftime('%Y','now') THEN amount END),0) as yearly,
                COALESCE(SUM(CASE WHEN status='Completed' AND category='Booking' THEN amount END),0) as booking,
                COALESCE(SUM(CASE WHEN status='Completed' AND category='Consultation' THEN amount END),0) as consult,
                COALESCE(SUM(CASE WHEN status='Completed' AND category='Scanning' THEN amount END),0) as scan,
                COALESCE(SUM(CASE WHEN status='Pending' THEN amount END),0) as pending,
                COALESCE(SUM(CASE WHEN status='Completed' THEN amount END),0) as completed
            FROM payments"""
        ).fetchone()
        rows = [
            ["Today's revenue", f"{row['today']:.2f}"],
            ['Weekly revenue', f"{row['weekly']:.2f}"],
            ['Monthly revenue', f"{row['monthly']:.2f}"],
            ['Yearly revenue', f"{row['yearly']:.2f}"],
            ['Booking revenue', f"{row['booking']:.2f}"],
            ['Consultation revenue', f"{row['consult']:.2f}"],
            ['Scanning revenue', f"{row['scan']:.2f}"],
            ['Pending payments (not collected)', f"{row['pending']:.2f}"],
            ['Total collected payments', f"{row['completed']:.2f}"],
        ]
        note = f'Generated: {now}. Revenue totals include only payments with status Completed.'
        return title, headers, rows, note
    raise HTTPException(status_code=400, detail='Unknown report type')


def _patient_report(conn: sqlite3.Connection, patient_id: int):
    p = conn.execute(
        """SELECT p.*, pa.patient_code FROM patients p LEFT JOIN patient_accounts pa ON pa.patient_id=p.patient_id WHERE p.patient_id=?""",
        (patient_id,)).fetchone()
    if not p: raise HTTPException(status_code=404, detail='Patient not found')
    p = dict(p)
    appts = conn.execute(
        """SELECT a.appointment_date,a.appointment_time,a.status,d.full_name as doctor, dep.name as department
           FROM appointments a JOIN doctors d ON d.doctor_id=a.doctor_id JOIN departments dep ON dep.department_id=a.department_id
           WHERE a.patient_id=? ORDER BY a.appointment_date DESC LIMIT 20""", (patient_id,)).fetchall()
    scans = conn.execute(
        """SELECT scan_type, scan_date, scan_time, status FROM scanning_appointments WHERE patient_id=? ORDER BY scan_date DESC LIMIT 20""",
        (patient_id,)).fetchall()
    title = f"MediFlow Patient Report - {p['full_name']} ({p.get('patient_code') or 'N/A'})"
    headers = ['Section', 'Details']
    rows = [
        ['Patient ID', str(p.get('patient_code') or p['patient_id'])],
        ['Name', p['full_name']],
        ['Age/Gender', f"{p['age']} / {p['gender']}"],
        ['Phone', p['phone']],
        ['City', p.get('city') or ''],
        ['Registered', str(p.get('registration_date') or '')],
        ['Appointments (recent)', str(len(appts))],
        ['Scans (recent)', str(len(scans))],
    ]
    for a in appts[:8]:
        rows.append([f"Appointment {a['appointment_date']}", f"{a['appointment_time']} - {a['doctor']} ({a['department']}) [{a['status']}]"])
    for s in scans[:8]:
        rows.append([f"Scan {s['scan_date']}", f"{s['scan_type']} {s['scan_time']} [{s['status']}]"])
    note = f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}. Confidential medical record summary."
    return title, headers, rows, note


def _make_pdf(title: str, headers: list[str], rows: list[list[str]], note: str) -> bytes:
    from reportlab.lib.pagesizes import A4
    from reportlab.lib import colors
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, leftMargin=36, rightMargin=36, topMargin=36, bottomMargin=36)
    styles = getSampleStyleSheet()
    story = [Paragraph('<b>MediFlow</b>', styles['Title']), Paragraph(title, styles['Heading2']),
             Paragraph(f"Generated on {datetime.now().strftime('%Y-%m-%d %H:%M')}", styles['Normal']), Spacer(1, 12)]
    table = Table([headers] + rows, repeatRows=1, colWidths=[180, 320])
    table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#4A7A67')),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor('#F3F8F5')]),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#D7E5DD')),
        ('PADDING', (0,0), (-1,-1), 6),
        ('FONTSIZE', (0,0), (-1,-1), 9),
    ]))
    story.append(table)
    story.append(Spacer(1, 12))
    story.append(Paragraph(note, styles['Normal']))
    doc.build(story)
    return buf.getvalue()


def _make_docx(title: str, headers: list[str], rows: list[list[str]], note: str) -> bytes:
    from docx import Document
    doc = Document()
    doc.add_heading('MediFlow', 0)
    doc.add_heading(title, level=1)
    doc.add_paragraph(f"Generated on {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = 'Light List Accent 1'
    hdr = t.rows[0].cells
    for i,h in enumerate(headers): hdr[i].text = h
    for row in rows:
        rc = t.add_row().cells
        for i, cell in enumerate(row):
            if i < len(rc): rc[i].text = str(cell)
    doc.add_paragraph('')
    doc.add_paragraph(note)
    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()


def _respond(content: bytes, filename: str, media: str):
    return StreamingResponse(io.BytesIO(content), media_type=media,
        headers={'Content-Disposition': f'attachment; filename="{filename}"'})


@router.get('/daily')
def export_daily(format: str = Query('pdf', pattern='^(pdf|docx)$'),
                 payload: dict = Depends(require_roles('admin','superadmin','staff')), conn: sqlite3.Connection = Depends(get_db)):
    title, headers, rows, note = _table_data(conn, 'daily')
    if format == 'docx':
        return _respond(_make_docx(title, headers, rows, note), 'mediflow-daily-report.docx',
                        'application/vnd.openxmlformats-officedocument.wordprocessingml.document')
    return _respond(_make_pdf(title, headers, rows, note), 'mediflow-daily-report.pdf', 'application/pdf')


@router.get('/revenue')
def export_revenue(format: str = Query('pdf', pattern='^(pdf|docx)$'),
                   payload: dict = Depends(require_roles('admin','superadmin')), conn: sqlite3.Connection = Depends(get_db)):
    title, headers, rows, note = _table_data(conn, 'revenue')
    if format == 'docx':
        return _respond(_make_docx(title, headers, rows, note), 'mediflow-revenue-report.docx',
                        'application/vnd.openxmlformats-officedocument.wordprocessingml.document')
    return _respond(_make_pdf(title, headers, rows, note), 'mediflow-revenue-report.pdf', 'application/pdf')


@router.get('/patient/{patient_id}')
def export_patient(patient_id: int, format: str = Query('pdf', pattern='^(pdf|docx)$'),
                   payload: dict = Depends(get_current_user_payload), conn: sqlite3.Connection = Depends(get_db)):
    role = payload.get('role')
    if role == 'patient' and int(payload.get('patient_id')) != int(patient_id):
        raise HTTPException(status_code=403, detail='Not allowed')
    if role not in ('admin','superadmin','staff','doctor','patient'):
        raise HTTPException(status_code=403, detail='Not allowed')
    title, headers, rows, note = _patient_report(conn, patient_id)
    name = f'mediflow-patient-{patient_id}-report.{"docx" if format=="docx" else "pdf"}'
    if format == 'docx':
        return _respond(_make_docx(title, headers, rows, note), name,
                        'application/vnd.openxmlformats-officedocument.wordprocessingml.document')
    return _respond(_make_pdf(title, headers, rows, note), name, 'application/pdf')
