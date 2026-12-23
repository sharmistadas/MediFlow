import { useEffect, useState } from 'react';
import { FaCalendarAlt, FaDownload, FaFileMedical, FaPhoneAlt, FaPrint, FaVideo, FaProcedures, FaExclamationTriangle, FaBell } from 'react-icons/fa';
import { portal, downloadBlob } from '../services/portalService';
import { errorMessage } from '../services/api';
import Alert from '../components/Alert';

const EMERGENCY_NUMBER = import.meta.env.VITE_EMERGENCY_NUMBER || '';

export default function PatientDashboard() {
  const [data, setData] = useState(null);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');
  const [details, setDetails] = useState('');
  const [busy, setBusy] = useState(false);
  const [slot, setSlot] = useState('');

  const load = () => portal.patientDashboard().then(setData).catch((e) => setError(errorMessage(e)));
  useEffect(() => { load(); }, []);

  const requestEmergency = async (e) => {
    e.preventDefault();
    setBusy(true); setError(''); setSuccess('');
    try {
      await portal.createEmergency({ details });
      setSuccess('Emergency request sent. Staff have been notified.');
      setDetails('');
      load();
    } catch (err) { setError(errorMessage(err)); } finally { setBusy(false); }
  };

  const bookVideo = async (e) => {
    e.preventDefault();
    setBusy(true); setError(''); setSuccess('');
    const form = new FormData(e.currentTarget);
    try {
      await portal.createConsultation({
        doctor_id: Number(form.get('doctor_id')),
        scheduled_at: form.get('scheduled_at'),
        notes: form.get('notes'),
      });
      setSuccess('Video consultation scheduled. Join link is now available below.');
      setSlot('');
      load();
    } catch (err) { setError(errorMessage(err)); } finally { setBusy(false); }
  };

  const downloadReport = async (id, title) => {
    try {
      const blob = await portal.downloadReport(id);
      downloadBlob(blob, `${(title || 'report').replace(/\W+/g, '-')}-${id}`);
    } catch (err) { setError(errorMessage(err)); }
  };

  const exportSummary = async () => {
    if (!data?.profile?.patient_id) return;
    try {
      const blob = await portal.exportReport('daily', 'pdf', data.profile.patient_id);
      downloadBlob(blob, `mediflow-patient-${data.profile.patient_code || data.profile.patient_id}.pdf`);
    } catch (err) { setError(errorMessage(err)); }
  };

  if (!data) return <div className="mf-card"><p className="mb-0">Loading dashboard...</p></div>;
  const p = data.profile || {};
  const appointments = data.appointments || [];
  const scans = data.scans || [];
  const reports = data.reports || [];
  const notifications = data.notifications || [];
  const consultations = data.consultations || [];
  const emergencies = data.emergencies || [];
  const nextAppt = (data.upcoming_appointments || [])[0];
  const nextScan = scans.filter((s) => s.scan_date >= new Date().toISOString().slice(0, 10))[0];

  return (
    <div>
      <Alert message={error} onClose={() => setError('')} />
      <Alert message={success} variant="success" onClose={() => setSuccess('')} />
      <div className="row g-3">
        <div className="col-lg-4">
          <div className="mf-card h-100">
            <div className="d-flex justify-content-between align-items-start">
              <div>
                <span className="mf-subtitle">Patient ID</span>
                <h4 className="mt-1 mb-0" style={{ color: 'var(--forest)' }}>{p.patient_code}</h4>
              </div>
              <span className="mf-chip"><FaFileMedical /> Registered {p.registration_date}</span>
            </div>
            <h5 className="mt-4 mb-1">{p.full_name}</h5>
            <p className="mf-subtitle mb-3">Your profile and care summary</p>
            <div className="d-grid gap-2 small">
              <div className="d-flex justify-content-between"><span className="text-muted">Age / Gender</span><strong>{p.age} / {p.gender}</strong></div>
              <div className="d-flex justify-content-between"><span className="text-muted">Phone</span><strong>{p.phone}</strong></div>
              <div className="d-flex justify-content-between"><span className="text-muted">City</span><strong>{p.city || '—'}</strong></div>
              <div className="d-flex justify-content-between"><span className="text-muted">Assigned doctor</span><strong>{nextAppt?.doctor_name || data.appointments?.[0]?.doctor_name || '—'}</strong></div>
            </div>
            <div className="d-grid gap-2 mt-3">
              <button className="btn btn-outline-primary btn-sm" onClick={exportSummary}><FaDownload className="me-2" />Download my report (PDF)</button>
              <button className="btn btn-light btn-sm" onClick={() => window.print()}><FaPrint className="me-2" />Print summary</button>
            </div>
          </div>
        </div>
        <div className="col-lg-8">
          <div className="row g-3">
            <div className="col-md-4"><div className="mf-stat-card"><span>Appointments</span><strong>{appointments.length}</strong><small>Total bookings</small></div></div>
            <div className="col-md-4"><div className="mf-stat-card"><span>Scans</span><strong>{scans.length}</strong><small>Scheduled + history</small></div></div>
            <div className="col-md-4"><div className="mf-stat-card"><span>Reports</span><strong>{reports.length}</strong><small>Available records</small></div></div>
          </div>
          <div className="mf-card mt-3">
            <h6 className="fw-bold mb-3"><FaCalendarAlt className="me-2" />Next appointments</h6>
            <div className="table-responsive">
              <table className="table mb-0"><thead><tr><th>Date</th><th>Time</th><th>Doctor</th><th>Department</th><th>Status</th></tr></thead>
                <tbody>
                  {nextAppt ? <tr><td>{nextAppt.appointment_date}</td><td>{nextAppt.appointment_time}</td><td>{nextAppt.doctor_name}</td><td>{nextAppt.department_name}</td><td><span className="mf-chip">{nextAppt.status}</span></td></tr>
                    : <tr><td colSpan="5" className="text-muted">No upcoming doctor appointment.</td></tr>}
                  {nextScan && <tr><td>{nextScan.scan_date}</td><td>{nextScan.scan_time}</td><td>Scanning</td><td>{nextScan.department_name || 'Diagnostics'}</td><td><span className="mf-chip">{nextScan.status}</span></td></tr>}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      </div>

      <div className="row g-3 mt-1">
        <div className="col-lg-7">
          <div className="mf-card h-100">
            <div className="d-flex justify-content-between align-items-center mb-3"><h6 className="fw-bold mb-0"><FaProcedures className="me-2" />Scanning & reports</h6><span className="mf-subtitle small">{scans.length} records</span></div>
            <div className="table-responsive">
              <table className="table table-sm mb-0"><thead><tr><th>Scan</th><th>Date</th><th>Status</th><th>Report</th></tr></thead><tbody>
                {scans.map((s) => {
                  const report = reports.find((r) => r.scan_id === s.scan_id);
                  return <tr key={s.scan_id}><td>{s.scan_type}</td><td>{s.scan_date} {s.scan_time}</td><td><span className="mf-chip">{s.status}</span></td>
                    <td>{report ? (report.file_path ? <button className="btn btn-link btn-sm p-0" onClick={() => downloadReport(report.report_id, report.title)}><FaDownload /> Download</button> : <span className="small text-muted">{report.status}</span>) : <span className="small text-muted">Pending</span>}</td></tr>;
                })}
                {scans.length === 0 && <tr><td colSpan="4" className="text-muted">No scanning appointments yet.</td></tr>}
              </tbody></table>
            </div>
          </div>
        </div>
        <div className="col-lg-5">
          <div className="mf-card h-100">
            <h6 className="fw-bold mb-3"><FaBell className="me-2" />Notifications</h6>
            {notifications.slice(0, 5).map((n) => <div key={n.notification_id} className="mb-2 pb-2" style={{ borderBottom: '1px solid var(--line)' }}><div className="small fw-semibold">{n.title}</div><div className="small text-muted">{n.message}</div></div>)}
            {notifications.length === 0 && <p className="text-muted small mb-0">No notifications yet.</p>}
          </div>
        </div>
      </div>

      <div className="row g-3 mt-1">
        <div className="col-lg-6">
          <div className="mf-card h-100">
            <h6 className="fw-bold mb-3"><FaVideo className="me-2" />Video consultations</h6>
            <form onSubmit={bookVideo} className="row g-2">
              <div className="col-6"><select name="doctor_id" className="form-select form-select-sm" required defaultValue="">
                <option value="" disabled>Select doctor</option>
                {[...new Map(appointments.map((a) => [a.doctor_id, a.doctor_name])).entries()].map(([id, name]) => <option key={id} value={id}>{name}</option>)}
              </select></div>
              <div className="col-6"><input name="scheduled_at" type="datetime-local" className="form-control form-control-sm" required value={slot} onChange={(e) => setSlot(e.target.value)} /></div>
              <div className="col-12"><input name="notes" className="form-control form-control-sm" placeholder="Reason for consultation (optional)" /></div>
              <div className="col-12"><button className="btn btn-primary btn-sm" disabled={busy}>Book consultation</button></div>
            </form>
            <div className="mt-3">
              {consultations.map((c) => <div key={c.consultation_id} className="d-flex justify-content-between align-items-center small mb-2">
                <span>{c.doctor_name} · {c.scheduled_at} <span className="mf-chip ms-1">{c.status}</span></span>
                <a href={c.join_url} target="_blank" rel="noreferrer" className="btn btn-outline-primary btn-sm"><FaVideo className="me-1" />Join</a>
              </div>)}
              {consultations.length === 0 && <p className="text-muted small mb-0">No video consultations booked.</p>}
            </div>
          </div>
        </div>
        <div className="col-lg-6">
          <div className="mf-card h-100" style={{ borderColor: '#E6C7BD', background: '#FFF9F6' }}>
            <h6 className="fw-bold mb-2" style={{ color: '#A5503A' }}><FaExclamationTriangle className="me-2" />Emergency assistance</h6>
            <p className="small text-muted">For a life-threatening emergency, call the configured emergency number. If not configured, contact the hospital front desk immediately.</p>
            {EMERGENCY_NUMBER ? <a className="btn btn-danger btn-sm mb-3" href={`tel:${EMERGENCY_NUMBER}`}><FaPhoneAlt className="me-2" />Emergency Call ({EMERGENCY_NUMBER})</a>
              : <span className="d-block mb-3 small fw-semibold" style={{ color: '#A5503A' }}>Emergency number not configured. Request assistance below.</span>}
            <form onSubmit={requestEmergency} className="d-grid gap-2">
              <textarea className="form-control form-control-sm" rows="2" required placeholder="Describe the emergency" value={details} onChange={(e) => setDetails(e.target.value)} />
              <button className="btn btn-outline-danger btn-sm" disabled={busy}>Request emergency assistance</button>
            </form>
            <div className="mt-3">
              {emergencies.map((e) => <div key={e.emergency_id} className="small d-flex justify-content-between"><span>Request #{e.emergency_id}</span><span className="mf-chip">{e.status}</span></div>)}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
