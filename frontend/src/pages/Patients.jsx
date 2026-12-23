import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { FaEdit, FaEye, FaPlus, FaTrash } from 'react-icons/fa';
import Alert from '../components/Alert';
import ConfirmDialog from '../components/ConfirmDialog';
import DataTable from '../components/DataTable';
import Loader from '../components/Loader';
import Modal from '../components/Modal';
import { errorMessage } from '../services/api';
import * as patientService from '../services/patientService';
import { formatDate } from '../utils/format';

const emptyForm = {
  full_name: '', age: '', gender: 'Female', phone: '', email: '',
  address: '', city: 'Bhubaneswar', registration_date: '',
};

export default function Patients() {
  const [rows, setRows] = useState([]);
  const [search, setSearch] = useState('');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [showForm, setShowForm] = useState(false);
  const [editing, setEditing] = useState(null);
  const [form, setForm] = useState(emptyForm);
  const [deleteId, setDeleteId] = useState(null);
  const [busy, setBusy] = useState(false);

  const load = () => {
    setLoading(true);
    patientService.getPatients({ search })
      .then(setRows)
      .catch((err) => setError(errorMessage(err)))
      .finally(() => setLoading(false));
  };

  useEffect(load, [search]);

  const change = (event) => setForm((prev) => ({ ...prev, [event.target.name]: event.target.value }));

  const openAdd = () => { setEditing(null); setForm(emptyForm); setShowForm(true); };
  const openEdit = (row) => {
    setEditing(row.patient_id);
    setForm({ ...emptyForm, ...row, age: String(row.age) });
    setShowForm(true);
  };

  const save = async (event) => {
    event.preventDefault();
    setBusy(true);
    setError('');
    const payload = { ...form, age: Number(form.age) };
    if (!form.registration_date) delete payload.registration_date;
    try {
      if (editing) await patientService.updatePatient(editing, payload);
      else await patientService.createPatient(payload);
      setShowForm(false);
      load();
    } catch (err) {
      setError(errorMessage(err));
    } finally {
      setBusy(false);
    }
  };

  const remove = async () => {
    setBusy(true);
    try {
      await patientService.deletePatient(deleteId);
      setDeleteId(null);
      load();
    } catch (err) {
      setError(errorMessage(err));
    } finally {
      setBusy(false);
    }
  };

  const columns = [
    { key: 'patient_id', label: 'ID' },
    { key: 'full_name', label: 'Patient', render: (r) => <Link to={`/patients/${r.patient_id}`}>{r.full_name}</Link> },
    { key: 'age', label: 'Age' },
    { key: 'gender', label: 'Gender' },
    { key: 'phone', label: 'Phone' },
    { key: 'city', label: 'City' },
    { key: 'registration_date', label: 'Registered', render: (r) => formatDate(r.registration_date) },
    {
      key: 'actions', label: 'Actions',
      render: (r) => (
        <div className="d-flex gap-2">
          <Link className="btn btn-sm btn-outline-primary" to={`/patients/${r.patient_id}`} title="Details"><FaEye /></Link>
          <button className="btn btn-sm btn-outline-secondary" onClick={() => openEdit(r)} title="Edit"><FaEdit /></button>
          <button className="btn btn-sm btn-outline-danger" onClick={() => setDeleteId(r.patient_id)} title="Delete"><FaTrash /></button>
        </div>
      ),
    },
  ];

  return (
    <>
      <div className="d-flex flex-wrap justify-content-between align-items-center gap-3 mb-4">
        <div><h2 className="mf-page-title">Patients</h2><p className="mf-subtitle mb-0">Searchable patient directory and profiles</p></div>
        <button className="btn btn-primary" onClick={openAdd}><FaPlus className="me-2" />Add patient</button>
      </div>
      <Alert message={error} onClose={() => setError('')} />
      <div className="mf-card">
        <div className="d-flex justify-content-between align-items-center mb-3">
          <input className="form-control mf-search" placeholder="Search name, phone or email" value={search} onChange={(e) => setSearch(e.target.value)} />
          <span className="badge bg-light text-primary">{rows.length} records</span>
        </div>
        <DataTable columns={columns} rows={rows} loading={loading} keyField="patient_id" />
      </div>

      <Modal
        show={showForm}
        title={editing ? 'Edit patient' : 'Add new patient'}
        onClose={() => setShowForm(false)}
        footer={<>
          <button type="button" className="btn btn-secondary" onClick={() => setShowForm(false)}>Cancel</button>
          <button type="submit" form="patient-form" className="btn btn-primary" disabled={busy}>{busy ? 'Saving...' : 'Save patient'}</button>
        </>}
      >
        <form id="patient-form" onSubmit={save} className="row g-3">
          <div className="col-md-6"><label className="form-label">Full name</label><input name="full_name" className="form-control" value={form.full_name} onChange={change} required /></div>
          <div className="col-md-6"><label className="form-label">Age</label><input name="age" type="number" min="0" max="120" className="form-control" value={form.age} onChange={change} required /></div>
          <div className="col-md-6"><label className="form-label">Gender</label><select name="gender" className="form-select" value={form.gender} onChange={change}><option>Male</option><option>Female</option><option>Other</option></select></div>
          <div className="col-md-6"><label className="form-label">Phone</label><input name="phone" className="form-control" value={form.phone} onChange={change} required /></div>
          <div className="col-md-6"><label className="form-label">Email</label><input name="email" type="email" className="form-control" value={form.email} onChange={change} required /></div>
          <div className="col-md-6"><label className="form-label">City</label><input name="city" className="form-control" value={form.city} onChange={change} /></div>
          <div className="col-12"><label className="form-label">Address</label><input name="address" className="form-control" value={form.address} onChange={change} /></div>
          {!editing && <div className="col-md-6"><label className="form-label">Registration date</label><input name="registration_date" type="date" className="form-control" value={form.registration_date} onChange={change} /></div>}
        </form>
      </Modal>

      <ConfirmDialog
        show={Boolean(deleteId)} loading={busy}
        title="Delete fictional patient?"
        message="This also removes the patient's demo appointments (SQL cascade)."
        onCancel={() => setDeleteId(null)} onConfirm={remove}
      />
    </>
  );
}
