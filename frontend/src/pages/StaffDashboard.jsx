import { useEffect, useState } from 'react';
import { FaDownload, FaFileMedical, FaProcedures, FaUserMd, FaFirstAid, FaUsers, FaCalendarAlt, FaClock } from 'react-icons/fa';
import { portal, downloadBlob } from '../services/portalService';
import { getDoctors } from '../services/doctorService';
import { getDepartments } from '../services/departmentService';
import { errorMessage } from '../services/api';
import Alert from '../components/Alert';

export default function StaffDashboard({ section = 'overview' }) {
  const [stats, setStats] = useState(null);
  const [patients, setPatients] = useState([]);
  const [scans, setScans] = useState([]);
  const [availability, setAvailability] = useState([]);
  const [emergencies, setEmergencies] = useState([]);
  const [reports, setReports] = useState([]);
  const [doctors, setDoctors] = useState([]);
  const [departments, setDepartments] = useState([]);
  const [search, setSearch] = useState('');
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');
  const [busy, setBusy] = useState(false);
  const [registration, setRegistration] = useState(null);

  const load = async () => {
    try {
      const [s, p, sc, av, em, rp] = await Promise.all([
        portal.staffStats(), portal.staffPatients(search), portal.scans(), portal.availability(), portal.emergencies(), portal.reports(),
      ]);
      setStats(s); setPatients(p); setScans(sc); setAvailability(av); setEmergencies(em); setReports(rp);
      getDoctors({ limit: 500 }).then(setDoctors).catch(() => {});
      getDepartments({ limit: 500 }).then(setDepartments).catch(() => {});
    } catch (e) { setError(errorMessage(e)); }
  };
  useEffect(() => { load(); }, [search]);

  const submitRegistration = async (e) => {
    e.preventDefault();
    const form = e.currentTarget;
    setBusy(true); setError(''); setSuccess('');
    const body = Object.fromEntries(new FormData(form).entries());
    try {
      const res = await portal.registerPatient(body);
      setRegistration(res);
      setSuccess(`${res.full_name} registered. Patient ID ${res.patient_code} is ready for login.`);
      form?.reset();
      load();
    } catch (err) { setError(errorMessage(err)); } finally { setBusy(false); }
  };

  const submitScan = async (e) => {
    e.preventDefault();
    const form = e.currentTarget;
    setBusy(true); setError(''); setSuccess('');
    const body = Object.fromEntries(new FormData(form).entries());
    try {
      await portal.createScan({ ...body, patient_id: Number(body.patient_id), doctor_id: body.doctor_id ? Number(body.doctor_id) : null, department_id: body.department_id ? Number(body.department_id) : null, fee: body.fee ? Number(body.fee) : null });
      setSuccess('Scanning appointment scheduled and patient notified.');
      form?.reset();
      load();
    } catch (err) { setError(errorMessage(err)); } finally { setBusy(false); }
  };

  const submitAvailability = async (e) => {
    e.preventDefault();
    const form = e.currentTarget;
    setBusy(true); setError(''); setSuccess('');
    const body = Object.fromEntries(new FormData(form).entries());
    try {
      await portal.saveAvailability({ ...body, doctor_id: Number(body.doctor_id), slot_minutes: Number(body.slot_minutes || 30) });
      setSuccess('Availability saved.');
      form?.reset();
      load();
    } catch (err) { setError(errorMessage(err)); } finally { setBusy(false); }
  };

  const submitEmergency = async (e) => {
    e.preventDefault();
    const body = Object.fromEntries(new FormData(e.currentTarget).entries());
    if (!body.emergency_id) { setError('No emergency case selected.'); return; }
    setBusy(true); setError(''); setSuccess('');
    const patch = {
      status: body.status,
      assigned_doctor_id: body.assigned_doctor_id ? Number(body.assigned_doctor_id) : null,
    };
    if (body.details && body.details.trim()) patch.details = body.details.trim();
    try {
      await portal.updateEmergency(Number(body.emergency_id), patch);
      setSuccess('Emergency case updated.'); load();
    } catch (err) { setError(errorMessage(err)); } finally { setBusy(false); }
  };

  const submitReport = async (e) => {
    e.preventDefault();
    const formEl = e.currentTarget;
    setBusy(true); setError(''); setSuccess('');
    const formData = new FormData(formEl);
    try {
      await portal.uploadReport(formData);
      setSuccess('Medical report saved and patient notified.');
      formEl?.reset();
      load();
    } catch (err) { setError(errorMessage(err)); } finally { setBusy(false); }
  };

  const download = async (id, title) => {
    try { downloadBlob(await portal.downloadReport(id), `${(title || 'report').replace(/\W+/g, '-')}-${id}`); }
    catch (err) { setError(errorMessage(err)); }
  };

  const statCards = stats ? [
    ['Patients', stats.total_patients, <FaUsers />], ['Today appointments', stats.today_appointments, <FaCalendarAlt />],
    ['Today scans', stats.today_scans, <FaProcedures />], ['Active emergencies', stats.active_emergencies, <FaFirstAid />],
    ['Pending payments', stats.pending_payments, <FaClock />],
  ] : [];
  const patientList = patients || [];
  const scanList = scans || [];
  const availabilityList = availability || [];
  const emergencyList = emergencies || [];
  const reportList = reports || [];
  const doctorList = doctors || [];
  const departmentList = departments || [];

  return (
    <div>
      <Alert message={error} onClose={() => setError('')} />
      <Alert message={success} variant="success" onClose={() => setSuccess('')} />
      {section === 'overview' && stats && <>
        <div className="row g-3">{statCards.map(([label, value, icon]) => <div className="col-md-4 col-lg-2" key={label}><div className="mf-stat-card"><span>{icon} {label}</span><strong>{value}</strong></div></div>)}</div>
        <div className="row g-3 mt-1">
          <div className="col-lg-6"><div className="mf-card"><h6 className="fw-bold mb-3">Recent registrations</h6><div className="table-responsive"><table className="table table-sm mb-0"><thead><tr><th>Patient</th><th>ID</th><th>Phone</th></tr></thead><tbody>{(stats.recent_patients || []).map((p) => <tr key={p.patient_id}><td>{p.full_name}</td><td>{p.patient_code}</td><td>{p.phone}</td></tr>)}</tbody></table></div></div></div>
          <div className="col-lg-6"><div className="mf-card"><h6 className="fw-bold mb-3">Today's scanning schedule</h6><div className="table-responsive"><table className="table table-sm mb-0"><thead><tr><th>Patient</th><th>Scan</th><th>Time</th><th>Status</th></tr></thead><tbody>{(stats.upcoming_scans || []).map((s) => <tr key={s.scan_id}><td>{s.patient_name}</td><td>{s.scan_type}</td><td>{s.scan_time}</td><td><span className="mf-chip">{s.status}</span></td></tr>)}</tbody></table></div></div></div>
        </div>
      </>}

      {section === 'records' && <>
        <div className="row g-3">
          <div className="col-lg-5"><div className="mf-card h-100"><h6 className="fw-bold mb-3">Register new patient</h6>
            <form onSubmit={submitRegistration} className="row g-2">
              {[['full_name','Full name',true],['age','Age',true],['gender','Gender',true],['phone','Phone',true],['email','Email',false],['address','Address',false],['city','City',false],['password','Initial password',false],['registration_fee','Registration fee',false]].map(([n,l,r]) => <div className={n === 'address' ? 'col-12' : 'col-6'} key={n}><label className="form-label small mb-1">{l}</label><input name={n} className="form-control form-control-sm" required={r} type={n === 'age' || n === 'registration_fee' ? 'number' : 'text'} /></div>)}
              <div className="col-6"><label className="form-label small mb-1">Payment status</label><select name="payment_status" className="form-select form-select-sm"><option>Pending</option><option>Completed</option></select></div>
              <div className="col-6"><label className="form-label small mb-1">Department</label><select name="department" className="form-select form-select-sm"><option value="">Not assigned</option>{departmentList.map((d) => <option key={d.department_id} value={d.name}>{d.name}</option>)}</select></div>
              <div className="col-12"><button className="btn btn-primary btn-sm" disabled={busy}>Generate Patient ID & register</button></div>
            </form>
            {registration && <div className="alert alert-success mt-3 small mb-0">Patient ID: <strong>{registration.patient_code}</strong><br />Temporary password: <strong>{registration.temporary_password}</strong></div>}
          </div></div>
          <div className="col-lg-7"><div className="mf-card h-100"><div className="d-flex justify-content-between align-items-center mb-3"><h6 className="fw-bold mb-0">Patient directory</h6><input className="form-control form-control-sm w-auto" placeholder="Search name / phone / ID" value={search} onChange={(e) => setSearch(e.target.value)} /></div>
            <div className="table-responsive" style={{ maxHeight: 520, overflowY: 'auto' }}><table className="table table-sm mb-0"><thead><tr><th>ID</th><th>Name</th><th>Phone</th><th>Registered</th></tr></thead><tbody>{patientList.map((p) => <tr key={p.patient_id}><td>{p.patient_code}</td><td>{p.full_name}</td><td>{p.phone}</td><td>{p.registration_date}</td></tr>)}</tbody></table></div>
          </div></div>
        </div>
      </>}

      {section === 'scans' && <>
        <div className="row g-3"><div className="col-lg-4"><div className="mf-card"><h6 className="fw-bold mb-3">Schedule scanning</h6><form onSubmit={submitScan} className="d-grid gap-2">
          <select name="patient_id" className="form-select form-select-sm" required defaultValue=""><option value="" disabled>Select patient</option>{patientList.map((p) => <option key={p.patient_id} value={p.patient_id}>{p.patient_code} — {p.full_name}</option>)}</select>
          <input name="scan_type" className="form-control form-control-sm" placeholder="Scan type" required />
          <input name="scan_date" type="date" className="form-control form-control-sm" required />
          <input name="scan_time" type="time" className="form-control form-control-sm" required />
          <select name="department_id" className="form-select form-select-sm"><option value="">Department (optional)</option>{departmentList.map((d) => <option key={d.department_id} value={d.department_id}>{d.name}</option>)}</select>
          <select name="status" className="form-select form-select-sm"><option>Scheduled</option><option>Waiting</option><option>In Progress</option><option>Completed</option><option>Report Pending</option><option>Report Ready</option><option>Cancelled</option></select>
          <input name="fee" type="number" step="0.01" className="form-control form-control-sm" placeholder="Fee" />
          <input name="notes" className="form-control form-control-sm" placeholder="Notes" />
          <button className="btn btn-primary btn-sm" disabled={busy}>Schedule scan</button>
        </form></div></div>
        <div className="col-lg-8"><div className="mf-card"><h6 className="fw-bold mb-3">Scanning appointments</h6><div className="table-responsive"><table className="table table-sm mb-0"><thead><tr><th>Patient</th><th>Scan</th><th>Date</th><th>Status</th><th>Update</th></tr></thead><tbody>{scanList.map((s) => <tr key={s.scan_id}><td>{s.patient_name}</td><td>{s.scan_type}</td><td>{s.scan_date} {s.scan_time}</td><td><span className="mf-chip">{s.status}</span></td><td><select className="form-select form-select-sm w-auto" value={s.status} onChange={async (e) => { try { await portal.updateScan(s.scan_id, e.target.value); load(); } catch (err) { setError(errorMessage(err)); } }}>{['Scheduled','Waiting','In Progress','Completed','Report Pending','Report Ready','Cancelled'].map((x) => <option key={x}>{x}</option>)}</select></td></tr>)}</tbody></table></div></div></div></div>
      </>}

      {section === 'availability' && <>
        <div className="row g-3"><div className="col-lg-4"><div className="mf-card"><h6 className="fw-bold mb-3">Add doctor availability</h6><form onSubmit={submitAvailability} className="d-grid gap-2">
          <select name="doctor_id" className="form-select form-select-sm" required defaultValue=""><option value="" disabled>Select doctor</option>{doctorList.map((d) => <option key={d.doctor_id} value={d.doctor_id}>{d.full_name}</option>)}</select>
          <select name="day_of_week" className="form-select form-select-sm"><option>Monday</option><option>Tuesday</option><option>Wednesday</option><option>Thursday</option><option>Friday</option><option>Saturday</option><option>Sunday</option></select>
          <input name="start_time" type="time" className="form-control form-control-sm" required /><input name="end_time" type="time" className="form-control form-control-sm" required />
          <input name="slot_minutes" type="number" className="form-control form-control-sm" defaultValue="30" />
          <input name="note" className="form-control form-control-sm" placeholder="Note (optional)" />
          <button className="btn btn-primary btn-sm" disabled={busy}>Save slot</button>
        </form></div></div>
        <div className="col-lg-8"><div className="mf-card"><h6 className="fw-bold mb-3">Doctor schedules</h6><div className="table-responsive"><table className="table table-sm mb-0"><thead><tr><th>Doctor</th><th>Day</th><th>Time</th><th>Slots</th><th>Note</th></tr></thead><tbody>{availabilityList.map((a) => <tr key={a.availability_id}><td>{a.doctor_name}</td><td>{a.day_of_week}</td><td>{a.start_time}–{a.end_time}</td><td>{a.slot_minutes} min {a.is_available ? '' : '(unavailable)'}</td><td>{a.note}</td></tr>)}</tbody></table></div></div></div></div>
      </>}

      {section === 'emergencies' && <div className="mf-card"><h6 className="fw-bold mb-3">Emergency requests</h6>
        <form onSubmit={submitEmergency} className="row g-2 align-items-end mb-3">
          <div className="col-md-2"><label className="small">Request</label><select name="emergency_id" className="form-select form-select-sm" required defaultValue=""><option value="" disabled>Select case</option>{emergencyList.map((e) => <option key={e.emergency_id} value={e.emergency_id}>#{e.emergency_id} {e.name}</option>)}</select></div>
          <div className="col-md-2"><label className="small">Status</label><select name="status" className="form-select form-select-sm"><option>Requested</option><option>Assigned</option><option>In Progress</option><option>Resolved</option><option>Cancelled</option></select></div>
          <div className="col-md-3"><label className="small">Assign doctor</label><select name="assigned_doctor_id" className="form-select form-select-sm"><option value="">No doctor</option>{doctorList.map((d) => <option key={d.doctor_id} value={d.doctor_id}>{d.full_name}</option>)}</select></div>
          <div className="col-md-4"><label className="small">Progress notes</label><input name="details" className="form-control form-control-sm" /></div>
          <div className="col-md-1"><button className="btn btn-primary btn-sm" disabled={busy || emergencyList.length === 0}>Update</button></div>
        </form>
        <div className="table-responsive"><table className="table table-sm mb-0"><thead><tr><th>ID</th><th>Patient</th><th>Phone</th><th>Details</th><th>Status</th><th>Doctor</th></tr></thead><tbody>{emergencyList.map((e) => <tr key={e.emergency_id}><td>#{e.emergency_id}</td><td>{e.name || e.patient_name || '—'}</td><td>{e.phone}</td><td>{e.details}</td><td><span className="mf-chip">{e.status}</span></td><td>{e.assigned_doctor_name || '—'}</td></tr>)}</tbody></table></div>
      </div>}

      {section === 'reports' && <div className="row g-3"><div className="col-lg-4"><div className="mf-card"><h6 className="fw-bold mb-3">Upload medical report</h6><form onSubmit={submitReport} className="d-grid gap-2" encType="multipart/form-data">
        <select name="patient_id" className="form-select form-select-sm" required defaultValue=""><option value="" disabled>Select patient</option>{patientList.map((p) => <option key={p.patient_id} value={p.patient_id}>{p.patient_code} — {p.full_name}</option>)}</select>
        <input name="title" className="form-control form-control-sm" placeholder="Report title" required />
        <select name="report_type" className="form-select form-select-sm"><option>General</option><option>Scanning</option><option>Diagnostic</option><option>Lab</option></select>
        <select name="status" className="form-select form-select-sm"><option>Pending</option><option>Completed</option><option>Report Ready</option></select>
        <input name="file" type="file" className="form-control form-control-sm" />
        <textarea name="notes" className="form-control form-control-sm" placeholder="Notes" rows="2" />
        <button className="btn btn-primary btn-sm" disabled={busy}>Save report</button>
      </form></div></div>
      <div className="col-lg-8"><div className="mf-card"><h6 className="fw-bold mb-3"><FaFileMedical className="me-2" />Medical records</h6><div className="table-responsive"><table className="table table-sm mb-0"><thead><tr><th>Patient</th><th>Title</th><th>Type</th><th>Status</th><th>File</th></tr></thead><tbody>{reportList.map((r) => <tr key={r.report_id}><td>{r.patient_name}</td><td>{r.title}</td><td>{r.report_type}</td><td><span className="mf-chip">{r.status}</span></td><td>{r.file_path ? <button className="btn btn-link btn-sm p-0" onClick={() => download(r.report_id, r.title)}><FaDownload /> Download</button> : '—'}</td></tr>)}</tbody></table></div></div></div></div>}
    </div>
  );
}
