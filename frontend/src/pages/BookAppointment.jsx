import { useEffect, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import Alert from '../components/Alert';
import { errorMessage } from '../services/api';
import { createAppointment } from '../services/appointmentService';
import { getDepartments } from '../services/departmentService';
import { getDoctors } from '../services/doctorService';
import { getPatients } from '../services/patientService';

export default function BookAppointment() {
  const navigate = useNavigate();
  const [patients, setPatients] = useState([]);
  const [doctors, setDoctors] = useState([]);
  const [departments, setDepartments] = useState([]);
  const [form, setForm] = useState({
    patient_id: '', doctor_id: '', department_id: '',
    appointment_date: '', appointment_time: '09:00', reason: '', status: 'pending',
  });
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    Promise.all([
      getPatients({ limit: 500 }),
      getDoctors({ limit: 500 }),
      getDepartments({ limit: 500 }),
    ])
      .then(([p, d, dep]) => {
        setPatients(p); setDoctors(d); setDepartments(dep);
        setForm((prev) => ({
          ...prev,
          patient_id: prev.patient_id || p[0]?.patient_id || '',
          doctor_id: prev.doctor_id || d[0]?.doctor_id || '',
          department_id: prev.department_id || dep[0]?.department_id || '',
        }));
      })
      .catch((err) => setError(errorMessage(err)));
  }, []);

  const change = (e) => setForm((prev) => ({ ...prev, [e.target.name]: e.target.value }));

  const submit = async (event) => {
    event.preventDefault();
    setBusy(true);
    setError('');
    try {
      const created = await createAppointment({
        ...form,
        patient_id: Number(form.patient_id),
        doctor_id: Number(form.doctor_id),
        department_id: Number(form.department_id),
      });
      navigate('/appointments', { state: { booked: created.appointment_id } });
    } catch (err) {
      setError(errorMessage(err));
    } finally {
      setBusy(false);
    }
  };

  return (
    <>
      <div className="mb-4"><h2 className="mf-page-title">Book appointment</h2><p className="mf-subtitle mb-0">All slots are fictional; duplicate doctor + date + time is blocked by SQL</p></div>
      <Alert message={error} onClose={() => setError('')} />
      <div className="mf-card" style={{ maxWidth: 840 }}>
        <form onSubmit={submit} className="row g-3">
          <div className="col-md-6"><label className="form-label">Patient (fictional)</label><select name="patient_id" className="form-select" value={form.patient_id} onChange={change} required>{patients.map((p) => <option key={p.patient_id} value={p.patient_id}>{p.full_name}</option>)}</select></div>
          <div className="col-md-6"><label className="form-label">Department</label><select name="department_id" className="form-select" value={form.department_id} onChange={change} required>{departments.map((d) => <option key={d.department_id} value={d.department_id}>{d.name}</option>)}</select></div>
          <div className="col-md-6"><label className="form-label">Doctor (demo)</label><select name="doctor_id" className="form-select" value={form.doctor_id} onChange={change} required>{doctors.map((d) => <option key={d.doctor_id} value={d.doctor_id}>{d.full_name}</option>)}</select></div>
          <div className="col-md-3"><label className="form-label">Date</label><input name="appointment_date" type="date" className="form-control" value={form.appointment_date} onChange={change} required /></div>
          <div className="col-md-3"><label className="form-label">Time</label><input name="appointment_time" type="time" className="form-control" value={form.appointment_time} onChange={change} required /></div>
          <div className="col-12"><label className="form-label">Reason</label><textarea name="reason" className="form-control" rows="3" value={form.reason} onChange={change} /></div>
          <div className="col-md-4"><label className="form-label">Initial status</label><select name="status" className="form-select" value={form.status} onChange={change}><option>pending</option><option>confirmed</option></select></div>
          <div className="col-12 mt-3">
            <button className="btn btn-primary" disabled={busy}>{busy ? 'Booking...' : 'Book demo appointment'}</button>
            <Link to="/appointments" className="btn btn-secondary ms-2">Cancel</Link>
          </div>
        </form>
      </div>
    </>
  );
}
