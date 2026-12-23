import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { FaEdit, FaEye, FaPlus, FaTrash } from 'react-icons/fa';
import Alert from '../components/Alert';
import Badge from '../components/Badge';
import ConfirmDialog from '../components/ConfirmDialog';
import DataTable from '../components/DataTable';
import Modal from '../components/Modal';
import { errorMessage } from '../services/api';
import { getDepartments } from '../services/departmentService';
import * as doctorService from '../services/doctorService';

const empty = {
  full_name: '', department_id: '', qualification: '', experience_years: '0',
  contact: '', availability_status: 'available', is_demo: true,
  source_reference: 'Synthetic educational record',
};

export default function Doctors() {
  const [rows, setRows] = useState([]);
  const [departments, setDepartments] = useState([]);
  const [search, setSearch] = useState('');
  const [departmentId, setDepartmentId] = useState('');
  const [error, setError] = useState('');
  const [show, setShow] = useState(false);
  const [editing, setEditing] = useState(null);
  const [form, setForm] = useState(empty);
  const [deleteId, setDeleteId] = useState(null);
  const [busy, setBusy] = useState(false);

  const load = () => {
    const params = { search };
    if (departmentId) params.department_id = departmentId;
    doctorService.getDoctors(params)
      .then(setRows)
      .catch((err) => setError(errorMessage(err)));
  };

  useEffect(() => {
    getDepartments({ limit: 200 }).then(setDepartments).catch((err) => setError(errorMessage(err)));
  }, []);
  useEffect(load, [search, departmentId]);

  const change = (e) => setForm((prev) => ({ ...prev, [e.target.name]: e.target.value }));
  const openAdd = () => { setEditing(null); setForm({ ...empty, department_id: departments[0]?.department_id || '' }); setShow(true); };
  const openEdit = (row) => {
    setEditing(row.doctor_id);
    setForm({
      ...empty, ...row,
      experience_years: row.experience_years == null ? '0' : String(row.experience_years),
      is_demo: Boolean(row.is_demo),
    });
    setShow(true);
  };

  const save = async (event) => {
    event.preventDefault();
    setBusy(true);
    const years = Number(form.experience_years);
    const payload = {
      ...form,
      department_id: Number(form.department_id),
      experience_years: Number.isFinite(years) && years >= 0 ? years : 0,
    };
    try {
      if (editing) await doctorService.updateDoctor(editing, payload);
      else await doctorService.createDoctor(payload);
      setShow(false);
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
      await doctorService.deleteDoctor(deleteId);
      setDeleteId(null);
      load();
    } catch (err) {
      setError(errorMessage(err));
    } finally {
      setBusy(false);
    }
  };

  const columns = [
    { key: 'doctor_id', label: 'ID' },
    { key: 'full_name', label: 'Doctor', render: (r) => <Link to={`/doctors/${r.doctor_id}`}>{r.full_name}</Link> },
    { key: 'department_name', label: 'Department' },
    { key: 'qualification', label: 'Qualification' },
    { key: 'experience_years', label: 'Experience' },
    { key: 'availability_status', label: 'Status', render: (r) => <Badge value={r.availability_status} /> },
    { key: 'is_demo', label: 'Type', render: (r) => r.is_demo ? <span className="badge bg-warning text-dark">Fictional</span> : <span className="badge bg-info">Verified</span> },
    {
      key: 'actions', label: 'Actions',
      render: (r) => <div className="d-flex gap-2">
        <Link className="btn btn-sm btn-outline-primary" to={`/doctors/${r.doctor_id}`}><FaEye /></Link>
        <button className="btn btn-sm btn-outline-secondary" onClick={() => openEdit(r)}><FaEdit /></button>
        <button className="btn btn-sm btn-outline-danger" onClick={() => setDeleteId(r.doctor_id)}><FaTrash /></button>
      </div>,
    },
  ];

  return (
    <>
      <div className="d-flex flex-wrap justify-content-between align-items-center gap-3 mb-4">
        <div><h2 className="mf-page-title">Doctors</h2><p className="mf-subtitle mb-0">Manage doctor profiles, departments and availability</p></div>
        <button className="btn btn-primary" onClick={openAdd}><FaPlus className="me-2" />Add doctor</button>
      </div>
      <Alert message={error} onClose={() => setError('')} />
      <div className="mf-card">
        <div className="row g-2 mb-3">
          <div className="col-md-6"><input className="form-control" placeholder="Search doctors" value={search} onChange={(e) => setSearch(e.target.value)} /></div>
          <div className="col-md-4">
            <select className="form-select" value={departmentId} onChange={(e) => setDepartmentId(e.target.value)}>
              <option value="">All departments</option>
              {departments.map((d) => <option key={d.department_id} value={d.department_id}>{d.name}</option>)}
            </select>
          </div>
          <div className="col-md-2 d-grid"><span className="badge bg-light text-primary py-2">{rows.length} doctors</span></div>
        </div>
        <DataTable columns={columns} rows={rows} loading={false} keyField="doctor_id" />
      </div>

      <Modal
        show={show} title={editing ? 'Edit doctor' : 'Add doctor'} onClose={() => setShow(false)}
        footer={<>
          <button type="button" className="btn btn-secondary" onClick={() => setShow(false)}>Cancel</button>
          <button type="submit" form="doctor-form" className="btn btn-primary" disabled={busy}>{busy ? 'Saving...' : 'Save'}</button>
        </>}
      >
        <form id="doctor-form" onSubmit={save} className="row g-3">
          <div className="col-md-6"><label className="form-label">Doctor name</label><input name="full_name" className="form-control" value={form.full_name} onChange={change} required /></div>
          <div className="col-md-6"><label className="form-label">Department</label><select name="department_id" className="form-select" value={form.department_id} onChange={change} required>{departments.map((d) => <option key={d.department_id} value={d.department_id}>{d.name}</option>)}</select></div>
          <div className="col-md-6"><label className="form-label">Qualification</label><input name="qualification" className="form-control" value={form.qualification} onChange={change} /></div>
          <div className="col-md-6"><label className="form-label">Experience (years)</label><input name="experience_years" type="number" min="0" className="form-control" value={form.experience_years} onChange={change} /></div>
          <div className="col-md-6"><label className="form-label">Contact</label><input name="contact" className="form-control" value={form.contact} onChange={change} /></div>
          <div className="col-md-6"><label className="form-label">Availability</label><select name="availability_status" className="form-select" value={form.availability_status} onChange={change}><option>available</option><option>busy</option><option>unavailable</option></select></div>
          <div className="col-12"><label className="form-label">Source reference</label><input name="source_reference" className="form-control" value={form.source_reference} onChange={change} /></div>
        </form>
      </Modal>
      <ConfirmDialog show={Boolean(deleteId)} loading={busy} message="Delete this doctor record?" onCancel={() => setDeleteId(null)} onConfirm={remove} />
    </>
  );
}
