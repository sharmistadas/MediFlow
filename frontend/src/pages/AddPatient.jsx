import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import Alert from '../components/Alert';
import { errorMessage } from '../services/api';
import { createPatient } from '../services/patientService';

const initial = {
  full_name: '', age: '', gender: 'Female', phone: '', email: '',
  address: '', city: 'Bhubaneswar', registration_date: '',
};

export default function AddPatient() {
  const navigate = useNavigate();
  const [form, setForm] = useState(initial);
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);
  const change = (e) => setForm((prev) => ({ ...prev, [e.target.name]: e.target.value }));

  const submit = async (event) => {
    event.preventDefault();
    setBusy(true);
    setError('');
    const payload = { ...form, age: Number(form.age) };
    if (!payload.registration_date) delete payload.registration_date;
    try {
      const created = await createPatient(payload);
      navigate(`/patients/${created.patient_id}`);
    } catch (err) {
      setError(errorMessage(err));
    } finally {
      setBusy(false);
    }
  };

  return (
    <>
      <div className="mb-4"><h2 className="mf-page-title">Add patient</h2><p className="mf-subtitle mb-0">Create a fictional demo patient record</p></div>
      <Alert message={error} onClose={() => setError('')} />
      <div className="mf-card" style={{ maxWidth: 820 }}>
        <form onSubmit={submit} className="row g-3">
          <div className="col-md-6"><label className="form-label">Full name *</label><input name="full_name" className="form-control" value={form.full_name} onChange={change} required minLength="2" /></div>
          <div className="col-md-6"><label className="form-label">Age *</label><input name="age" type="number" min="0" max="120" className="form-control" value={form.age} onChange={change} required /></div>
          <div className="col-md-6"><label className="form-label">Gender *</label><select name="gender" className="form-select" value={form.gender} onChange={change}><option>Male</option><option>Female</option><option>Other</option></select></div>
          <div className="col-md-6"><label className="form-label">Phone * (unique)</label><input name="phone" className="form-control" value={form.phone} onChange={change} required /></div>
          <div className="col-md-6"><label className="form-label">Email * (unique)</label><input name="email" type="email" className="form-control" value={form.email} onChange={change} required /></div>
          <div className="col-md-6"><label className="form-label">City</label><input name="city" className="form-control" value={form.city} onChange={change} /></div>
          <div className="col-12"><label className="form-label">Address</label><input name="address" className="form-control" value={form.address} onChange={change} /></div>
          <div className="col-md-6"><label className="form-label">Registration date</label><input name="registration_date" type="date" className="form-control" value={form.registration_date} onChange={change} /></div>
          <div className="col-12 mt-3">
            <button className="btn btn-primary" disabled={busy}>{busy ? 'Saving...' : 'Save patient'}</button>
            <button type="button" className="btn btn-secondary ms-2" onClick={() => navigate('/patients')}>Cancel</button>
          </div>
        </form>
      </div>
    </>
  );
}
