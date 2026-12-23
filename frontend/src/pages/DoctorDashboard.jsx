import { useEffect, useState } from 'react';
import { FaDownload, FaFileMedical, FaVideo, FaFirstAid, FaCalendarAlt, FaUsers, FaClock, FaSearch, FaTrash } from 'react-icons/fa';
import { portal, downloadBlob } from '../services/portalService';
import { errorMessage } from '../services/api';
import { useAuth } from '../context/AuthContext';
import Alert from '../components/Alert';

export default function DoctorDashboard({ section = 'overview' }) {
  const { user } = useAuth();
  const [stats, setStats] = useState(null);
  const [patients, setPatients] = useState([]);
  const [detail, setDetail] = useState(null);
  const [query, setQuery] = useState('');
  const [availability, setAvailability] = useState([]);
  const [reports, setReports] = useState([]);
  const [emergencies, setEmergencies] = useState([]);
  const [consultations, setConsultations] = useState([]);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');
  const [busy, setBusy] = useState(false);

  const load = async () => {
    try {
      const [st, av, rp, em, co] = await Promise.all([
        portal.doctorStats(), portal.availability(), portal.reports(), portal.emergencies(), portal.consultations(),
      ]);
      setStats(st); setAvailability(av); setReports(rp); setEmergencies(em); setConsultations(co);
      const pl = await portal.doctorPatients(query); setPatients(pl);
    } catch (e) { setError(errorMessage(e)); }
  };
  useEffect(() => { load(); }, [query]);

  const search = async (e) => {
    e.preventDefault();
    try { setPatients(await portal.doctorPatients(query)); } catch (err) { setError(errorMessage(err)); }
  };

  const openPatient = async (id) => {
    try { setDetail(await portal.doctorPatient(id)); } catch (err) { setError(errorMessage(err)); }
  };

  const addAvailability = async (e) => {
    e.preventDefault();
    const form = e.currentTarget;
    setBusy(true); setError(''); setSuccess('');
    const body = Object.fromEntries(new FormData(form).entries());
    try {
      await portal.saveAvailability({
        ...body,
        doctor_id: user?.user_id,
        is_available: body.is_available === '1' || body.is_available === 'true',
        slot_minutes: Number(body.slot_minutes || 30),
      });
      setSuccess('Availability saved.');
      form?.reset();
      load();
    } catch (err) { setError(errorMessage(err)); } finally { setBusy(false); }
  };

  const removeAvailability = async (id) => {
    try { await portal.deleteAvailability(id); load(); } catch (err) { setError(errorMessage(err)); }
  };

  const updateEmergency = async (e) => {
    e.preventDefault();
    const body = Object.fromEntries(new FormData(e.currentTarget).entries());
    if (!body.emergency_id) { setError('No emergency case selected.'); return; }
    setBusy(true); setError(''); setSuccess('');
    const patch = { status: body.status, assigned_doctor_id: user?.user_id };
    if (body.details && body.details.trim()) patch.details = body.details.trim();
    try { await portal.updateEmergency(Number(body.emergency_id), patch); setSuccess('Emergency case updated.'); load(); }
    catch (err) { setError(errorMessage(err)); } finally { setBusy(false); }
  };

  const bookVideo = async (e) => {
    e.preventDefault();
    const form = e.currentTarget;
    setBusy(true); setError(''); setSuccess('');
    const body = Object.fromEntries(new FormData(form).entries());
    try {
      await portal.createConsultation({ patient_id: Number(body.patient_id), doctor_id: user?.user_id, scheduled_at: body.scheduled_at, notes: body.notes });
      setSuccess('Consultation scheduled.');
      form?.reset();
      load();
    } catch (err) { setError(errorMessage(err)); } finally { setBusy(false); }
  };

  const download = async (id, title) => {
    try { downloadBlob(await portal.downloadReport(id), `${(title || 'report').replace(/\W+/g, '-')}-${id}`); }
    catch (err) { setError(errorMessage(err)); }
  };

  const patientList = patients || [];
  const availabilityList = availability || [];
  const reportList = reports || [];
  const emergencyList = emergencies || [];
  const consultationList = consultations || [];
  const scheduleList = stats?.today_schedule || [];
  const doctorId = user?.user_id;

  return (
    <div>
      <Alert message={error} onClose={() => setError('')} />
      <Alert message={success} variant="success" onClose={() => setSuccess('')} />
      {section === 'overview' && stats && <>
        <div className="row g-3">
          {[['Appointments', stats.total_appointments, <FaCalendarAlt />], ['Pending', stats.pending_appointments, <FaClock />], ['Completed', stats.completed_appointments, <FaUsers />], ['Emergency cases', stats.emergency_cases, <FaFirstAid />]].map(([l,v,i]) => <div className="col-md-3" key={l}><div className="mf-stat-card"><span>{i} {l}</span><strong>{v}</strong></div></div>)}
        </div>
        <div className="mf-card mt-3"><h6 className="fw-bold mb-3">Upcoming schedule</h6><div className="table-responsive"><table className="table table-sm mb-0"><thead><tr><th>Date</th><th>Time</th><th>Patient</th><th>Reason</th><th>Status</th></tr></thead><tbody>{scheduleList.map((a) => <tr key={a.appointment_id}><td>{a.appointment_date}</td><td>{a.appointment_time}</td><td>{a.patient_name} <small className="text-muted">{a.patient_code}</small></td><td>{a.reason}</td><td><span className="mf-chip">{a.status}</span></td></tr>)}</tbody></table></div></div>
      </>}

      {section === 'patients' && <>
        <form onSubmit={search} className="d-flex gap-2 mb-3"><input className="form-control" placeholder="Search by Patient ID, name or phone" value={query} onChange={(e) => setQuery(e.target.value)} /><button className="btn btn-primary"><FaSearch className="me-2" />Search</button></form>
        <div className="row g-3"><div className="col-lg-5"><div className="mf-card"><h6 className="fw-bold mb-3">Patients</h6><div className="table-responsive" style={{ maxHeight: 520, overflowY: 'auto' }}><table className="table table-sm mb-0"><thead><tr><th>ID</th><th>Name</th><th>Phone</th></tr></thead><tbody>{patientList.map((p) => <tr key={p.patient_id} onClick={() => openPatient(p.patient_id)} style={{ cursor: 'pointer' }}><td>{p.patient_code}</td><td>{p.full_name}</td><td>{p.phone}</td></tr>)}</tbody></table></div></div></div>
        <div className="col-lg-7"><div className="mf-card"><h6 className="fw-bold mb-3">Authorized patient record</h6>{!detail && <p className="text-muted small mb-0">Select a patient to view their record, scans and reports.</p>}
          {detail && <><div className="d-grid gap-2 small mb-3"><div className="d-flex justify-content-between"><span>Name</span><strong>{detail.full_name} ({detail.patient_code})</strong></div><div className="d-flex justify-content-between"><span>Age / Gender</span><strong>{detail.age} / {detail.gender}</strong></div><div className="d-flex justify-content-between"><span>Phone</span><strong>{detail.phone}</strong></div><div className="d-flex justify-content-between"><span>History</span><strong>{detail.medical_history || '—'}</strong></div></div>
          <h6 className="small fw-bold">Recent appointments</h6><div className="table-responsive"><table className="table table-sm"><tbody>{(detail.appointments || []).slice(0,5).map((a) => <tr key={a.appointment_id}><td>{a.appointment_date}</td><td>{a.doctor_name}</td><td><span className="mf-chip">{a.status}</span></td></tr>)}</tbody></table></div>
          <h6 className="small fw-bold">Scans & reports</h6>{(detail.scans || []).slice(0,5).map((s) => <div key={s.scan_id} className="small d-flex justify-content-between"><span>{s.scan_type} — {s.scan_date}</span><span className="mf-chip">{s.status}</span></div>)}
          {(detail.reports || []).map((r) => <div key={r.report_id} className="small d-flex justify-content-between mt-1"><span>{r.title} ({r.status})</span>{r.file_path && <button className="btn btn-link btn-sm p-0" onClick={() => download(r.report_id, r.title)}><FaDownload /> Download</button>}</div>)}
          </>}
        </div></div></div>
      </>}

      {section === 'schedule' && <div className="row g-3"><div className="col-lg-4"><div className="mf-card"><h6 className="fw-bold mb-3">Set availability</h6><form onSubmit={addAvailability} className="d-grid gap-2">
        <select name="day_of_week" className="form-select form-select-sm"><option>Monday</option><option>Tuesday</option><option>Wednesday</option><option>Thursday</option><option>Friday</option><option>Saturday</option><option>Sunday</option></select>
        <input name="start_time" type="time" className="form-control form-control-sm" required /><input name="end_time" type="time" className="form-control form-control-sm" required />
        <input name="slot_minutes" type="number" defaultValue="30" className="form-control form-control-sm" />
        <select name="is_available" className="form-select form-select-sm"><option value="1">Available</option><option value="0">Unavailable</option></select>
        <input name="note" className="form-control form-control-sm" placeholder="Note" />
        <button className="btn btn-primary btn-sm" disabled={busy}>Save availability</button>
      </form></div></div>
      <div className="col-lg-8"><div className="mf-card"><h6 className="fw-bold mb-3">My availability</h6><div className="table-responsive"><table className="table table-sm mb-0"><thead><tr><th>Day</th><th>Time</th><th>Slot</th><th>Status</th><th></th></tr></thead><tbody>{availabilityList.filter((a) => a.doctor_id === doctorId).map((a) => <tr key={a.availability_id}><td>{a.day_of_week}</td><td>{a.start_time}–{a.end_time}</td><td>{a.slot_minutes} min</td><td><span className="mf-chip">{a.is_available ? 'Available' : 'Unavailable'}</span></td><td><button className="btn btn-sm btn-outline-danger" onClick={() => removeAvailability(a.availability_id)}><FaTrash /></button></td></tr>)}</tbody></table></div></div></div></div>}

      {section === 'reports' && <div className="mf-card"><h6 className="fw-bold mb-3"><FaFileMedical className="me-2" />Reports for my patients</h6><div className="table-responsive"><table className="table table-sm mb-0"><thead><tr><th>Patient</th><th>Title</th><th>Type</th><th>Status</th><th>Download</th></tr></thead><tbody>{reportList.map((r) => <tr key={r.report_id}><td>{r.patient_name}</td><td>{r.title}</td><td>{r.report_type}</td><td><span className="mf-chip">{r.status}</span></td><td>{r.file_path ? <button className="btn btn-link btn-sm p-0" onClick={() => download(r.report_id, r.title)}><FaDownload /> Download</button> : '—'}</td></tr>)}</tbody></table></div></div>}

      {section === 'consultations' && <div className="row g-3"><div className="col-lg-4"><div className="mf-card"><h6 className="fw-bold mb-3">Schedule video consultation</h6><form onSubmit={bookVideo} className="d-grid gap-2">
        <select name="patient_id" className="form-select form-select-sm" required defaultValue=""><option value="" disabled>Select patient</option>{patientList.map((p) => <option key={p.patient_id} value={p.patient_id}>{p.patient_code} — {p.full_name}</option>)}</select>
        <input name="scheduled_at" type="datetime-local" className="form-control form-control-sm" required /><input name="notes" className="form-control form-control-sm" placeholder="Notes" />
        <button className="btn btn-primary btn-sm" disabled={busy}>Schedule consultation</button>
      </form></div></div><div className="col-lg-8"><div className="mf-card"><h6 className="fw-bold mb-3"><FaVideo className="me-2" />Consultations</h6>{consultationList.map((c) => <div key={c.consultation_id} className="d-flex justify-content-between align-items-center small mb-2"><span>{c.patient_name} · {c.scheduled_at} <span className="mf-chip ms-1">{c.status}</span></span><a href={c.join_url} target="_blank" rel="noreferrer" className="btn btn-outline-primary btn-sm"><FaVideo className="me-1" />Join room</a></div>)}{consultationList.length === 0 && <p className="text-muted small mb-0">No consultations scheduled.</p>}</div></div></div>}

      {section === 'emergencies' && <div className="mf-card"><h6 className="fw-bold mb-3"><FaFirstAid className="me-2" />Emergency cases</h6>
        <form onSubmit={updateEmergency} className="row g-2 align-items-end mb-3"><div className="col-md-2"><label className="small">Case</label><select name="emergency_id" className="form-select form-select-sm" required defaultValue=""><option value="" disabled>Select case</option>{emergencyList.map((e) => <option key={e.emergency_id} value={e.emergency_id}>#{e.emergency_id} {e.name}</option>)}</select></div><div className="col-md-3"><label className="small">Status</label><select name="status" className="form-select form-select-sm"><option>Assigned</option><option>In Progress</option><option>Resolved</option></select></div><div className="col-md-6"><label className="small">Consultation notes</label><input name="details" className="form-control form-control-sm" /></div><div className="col-md-1"><button className="btn btn-primary btn-sm" disabled={busy || emergencyList.length === 0}>Update</button></div></form>
        <div className="table-responsive"><table className="table table-sm mb-0"><thead><tr><th>ID</th><th>Patient</th><th>Details</th><th>Status</th><th>Doctor</th></tr></thead><tbody>{emergencyList.map((e) => <tr key={e.emergency_id}><td>#{e.emergency_id}</td><td>{e.name || e.patient_name || '—'}</td><td>{e.details}</td><td><span className="mf-chip">{e.status}</span></td><td>{e.assigned_doctor_name || '—'}</td></tr>)}</tbody></table></div>
      </div>}
    </div>
  );
}
