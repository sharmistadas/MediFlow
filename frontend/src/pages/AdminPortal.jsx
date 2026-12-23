import { useEffect, useState } from 'react';
import { FaDownload, FaFilePdf, FaFileWord, FaPrint, FaUsers, FaCalendarAlt, FaUserMd, FaUserTie, FaHospital, FaFirstAid, FaClock } from 'react-icons/fa';
import { portal, downloadBlob } from '../services/portalService';
import { errorMessage } from '../services/api';
import Alert from '../components/Alert';

export default function AdminPortal() {
  const [stats, setStats] = useState(null);
  const [staff, setStaff] = useState([]);
  const [payments, setPayments] = useState([]);
  const [patients, setPatients] = useState([]);
  const [emergencies, setEmergencies] = useState([]);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');
  const [busy, setBusy] = useState(false);

  const load = async () => {
    try {
      const [st, sf, py, pt, em] = await Promise.all([
        portal.adminStats(), portal.adminStaff(), portal.payments(), portal.staffPatients(), portal.emergencies(),
      ]);
      setStats(st); setStaff(sf); setPayments(py); setPatients(pt); setEmergencies(em);
    } catch (e) { setError(errorMessage(e)); }
  };
  useEffect(() => { load(); }, []);

  const createStaff = async (e) => {
    e.preventDefault();
    const form = e.currentTarget;
    setBusy(true); setError(''); setSuccess('');
    const body = Object.fromEntries(new FormData(form).entries());
    try {
      await portal.createStaff(body);
      setSuccess('Staff account created.');
      form?.reset();
      load();
    } catch (err) {
      setError(errorMessage(err));
    } finally { setBusy(false); }
  };

  const addPayment = async (e) => {
    e.preventDefault();
    const form = e.currentTarget;
    setBusy(true); setError(''); setSuccess('');
    const body = Object.fromEntries(new FormData(form).entries());
    try {
      await portal.createPayment({ ...body, patient_id: Number(body.patient_id), amount: Number(body.amount) });
      setSuccess('Payment recorded.');
      form?.reset();
      load();
    } catch (err) {
      setError(errorMessage(err));
    } finally { setBusy(false); }
  };

  const exportFile = async (kind, format, patientId = null) => {
    try {
      const blob = await portal.exportReport(kind, format, patientId);
      const ext = format === 'docx' ? 'docx' : 'pdf';
      const prefix = kind === 'patient' ? `patient-${patientId}` : kind;
      downloadBlob(blob, `mediflow-${prefix}-report.${ext}`);
    } catch (err) { setError(errorMessage(err)); }
  };

  const staffList = staff || [];
  const paymentList = payments || [];
  const patientList = patients || [];
  const emergencyList = emergencies || [];

  return (
    <div>
      <Alert message={error} onClose={() => setError('')} />
      <Alert message={success} variant="success" onClose={() => setSuccess('')} />
      {stats && <>
        <div className="row g-3">
          {[['Patients', stats.total_patients, <FaUsers />], ["Today's patients", stats.today_patients, <FaCalendarAlt />], ['Doctors', stats.total_doctors, <FaUserMd />], ['Staff', stats.total_staff, <FaUserTie />], ['Departments', stats.total_departments, <FaHospital />], ['Active emergencies', stats.active_emergencies, <FaFirstAid />]].map(([l,v,i]) => <div className="col-md-4 col-lg-2" key={l}><div className="mf-stat-card"><span>{i} {l}</span><strong>{v}</strong></div></div>)}
        </div>
        <div className="row g-3 mt-1">
          <div className="col-lg-3"><div className="mf-stat-card"><span><FaDownload /> Today revenue</span><strong>₹{Number(stats.today_revenue || 0).toLocaleString('en-IN')}</strong><small>Collected only</small></div></div>
          <div className="col-lg-3"><div className="mf-stat-card"><span><FaDownload /> Weekly revenue</span><strong>₹{Number(stats.weekly_revenue || 0).toLocaleString('en-IN')}</strong></div></div>
          <div className="col-lg-3"><div className="mf-stat-card"><span><FaDownload /> Monthly revenue</span><strong>₹{Number(stats.monthly_revenue || 0).toLocaleString('en-IN')}</strong></div></div>
          <div className="col-lg-3"><div className="mf-stat-card"><span><FaClock /> Pending payments</span><strong>₹{Number(stats.pending_payments || 0).toLocaleString('en-IN')}</strong></div></div>
        </div>
      </>}

      <div className="row g-3 mt-1">
        <div className="col-lg-4"><div className="mf-card h-100"><h6 className="fw-bold mb-3">Add staff account</h6><form onSubmit={createStaff} className="d-grid gap-2">
          {[['username','Username',true],['full_name','Full name',true],['email','Email',false],['phone','Phone',false],['password','Password',true]].map(([n,l,r]) => <input key={n} name={n} className="form-control form-control-sm" placeholder={l} required={r} />)}
          <select name="role" className="form-select form-select-sm"><option value="staff">Staff</option><option value="receptionist">Receptionist</option></select>
          <button className="btn btn-primary btn-sm" disabled={busy}>Create staff account</button>
        </form></div></div>
        <div className="col-lg-8"><div className="mf-card h-100"><h6 className="fw-bold mb-3">Staff accounts</h6><div className="table-responsive"><table className="table table-sm mb-0"><thead><tr><th>Username</th><th>Name</th><th>Email</th><th>Role</th><th>Active</th></tr></thead><tbody>{staffList.map((s) => <tr key={s.staff_id}><td>{s.username}</td><td>{s.full_name}</td><td>{s.email}</td><td>{s.role}</td><td>{s.is_active ? 'Yes' : 'No'}</td></tr>)}</tbody></table></div></div></div>
      </div>

      <div className="row g-3 mt-1">
        <div className="col-lg-4"><div className="mf-card h-100"><h6 className="fw-bold mb-3">Record payment</h6><form onSubmit={addPayment} className="d-grid gap-2">
          <select name="patient_id" className="form-select form-select-sm" required defaultValue=""><option value="" disabled>Select patient</option>{patientList.map((p) => <option key={p.patient_id} value={p.patient_id}>{p.patient_code} — {p.full_name}</option>)}</select>
          <select name="category" className="form-select form-select-sm"><option>Registration</option><option>Booking</option><option>Consultation</option><option>Scanning</option><option>Other</option></select>
          <input name="amount" type="number" step="0.01" className="form-control form-control-sm" placeholder="Amount" required />
          <select name="status" className="form-select form-select-sm"><option>Completed</option><option>Pending</option><option>Refunded</option><option>Cancelled</option></select>
          <select name="payment_method" className="form-select form-select-sm"><option>Cash</option><option>UPI</option><option>Card</option><option>Net Banking</option></select>
          <input name="notes" className="form-control form-control-sm" placeholder="Notes" />
          <button className="btn btn-primary btn-sm" disabled={busy}>Save payment</button>
        </form></div></div>
        <div className="col-lg-8"><div className="mf-card h-100"><h6 className="fw-bold mb-3">Collections</h6><div className="table-responsive" style={{ maxHeight: 380, overflowY: 'auto' }}><table className="table table-sm mb-0"><thead><tr><th>Patient</th><th>Category</th><th>Amount</th><th>Status</th><th>Method</th><th>Paid at</th></tr></thead><tbody>{paymentList.map((p) => <tr key={p.payment_id}><td>{p.patient_name}</td><td>{p.category}</td><td>₹{Number(p.amount).toLocaleString('en-IN')}</td><td><span className="mf-chip">{p.status}</span></td><td>{p.payment_method}</td><td>{p.paid_at || '—'}</td></tr>)}</tbody></table></div></div></div>
      </div>

      <div className="row g-3 mt-1">
        <div className="col-lg-7"><div className="mf-card h-100"><h6 className="fw-bold mb-3">Reports & exports</h6>
          <div className="d-flex flex-wrap gap-2 mb-3">
            <button className="btn btn-outline-primary btn-sm" onClick={() => exportFile('daily','pdf')}><FaFilePdf className="me-2" />Daily PDF</button>
            <button className="btn btn-outline-primary btn-sm" onClick={() => exportFile('daily','docx')}><FaFileWord className="me-2" />Daily DOCX</button>
            <button className="btn btn-outline-primary btn-sm" onClick={() => exportFile('revenue','pdf')}><FaFilePdf className="me-2" />Revenue PDF</button>
            <button className="btn btn-outline-primary btn-sm" onClick={() => exportFile('revenue','docx')}><FaFileWord className="me-2" />Revenue DOCX</button>
            <button className="btn btn-light btn-sm" onClick={() => window.print()}><FaPrint className="me-2" />Print dashboard</button>
          </div>
          <form onSubmit={(e) => { e.preventDefault(); const id = new FormData(e.currentTarget).get('patient_id'); if (id) exportFile('patient','pdf',id); }} className="d-flex gap-2">
            <select name="patient_id" className="form-select form-select-sm" defaultValue=""><option value="">Select patient for PDF export</option>{patientList.map((p) => <option key={p.patient_id} value={p.patient_id}>{p.patient_code} — {p.full_name}</option>)}</select>
            <button className="btn btn-primary btn-sm">Export patient PDF</button>
          </form>
        </div></div>
        <div className="col-lg-5"><div className="mf-card h-100"><h6 className="fw-bold mb-3">Emergency board</h6>{emergencyList.slice(0,6).map((e) => <div key={e.emergency_id} className="d-flex justify-content-between small mb-2"><span>#{e.emergency_id} {e.name || e.patient_name || ''}</span><span className="mf-chip">{e.status}</span></div>)}{emergencyList.length === 0 && <p className="small text-muted mb-0">No emergency requests.</p>}</div></div>
      </div>
    </div>
  );
}
