import { useEffect, useState } from 'react';
import { FaEdit, FaPlus, FaTrash, FaUsers } from 'react-icons/fa';
import Alert from '../components/Alert';
import ConfirmDialog from '../components/ConfirmDialog';
import DataTable from '../components/DataTable';
import Modal from '../components/Modal';
import { errorMessage } from '../services/api';
import * as departmentService from '../services/departmentService';

export default function Departments() {
  const [rows, setRows] = useState([]);
  const [search, setSearch] = useState('');
  const [error, setError] = useState('');
  const [show, setShow] = useState(false);
  const [editing, setEditing] = useState(null);
  const [form, setForm] = useState({ name: '', description: '' });
  const [deleteId, setDeleteId] = useState(null);
  const [detail, setDetail] = useState(null);
  const [doctors, setDoctors] = useState([]);
  const [busy, setBusy] = useState(false);

  const load = () => {
    departmentService.getDepartments({ search })
      .then(setRows)
      .catch((err) => setError(errorMessage(err)));
  };
  useEffect(load, [search]);

  const openDetail = async (row) => {
    setDetail(row);
    try {
      setDoctors(await departmentService.getDepartmentDoctors(row.department_id));
    } catch (err) {
      setError(errorMessage(err));
    }
  };

  const save = async (event) => {
    event.preventDefault();
    setBusy(true);
    try {
      if (editing) await departmentService.updateDepartment(editing, form);
      else await departmentService.createDepartment(form);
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
      await departmentService.deleteDepartment(deleteId);
      setDeleteId(null);
      load();
    } catch (err) {
      setError(errorMessage(err));
    } finally {
      setBusy(false);
    }
  };

  const columns = [
    { key: 'department_id', label: 'ID' },
    { key: 'name', label: 'Department', render: (r) => <button className="btn btn-link p-0" onClick={() => openDetail(r)}>{r.name}</button> },
    { key: 'description', label: 'Description' },
    { key: 'doctor_count', label: 'Doctors', render: (r) => <span className="badge bg-primary">{r.doctor_count}</span> },
    { key: 'actions', label: 'Actions', render: (r) => <div className="d-flex gap-2">
      <button className="btn btn-sm btn-outline-primary" onClick={() => openDetail(r)} title="Details"><FaUsers /></button>
      <button className="btn btn-sm btn-outline-secondary" onClick={() => { setEditing(r.department_id); setForm({ name: r.name, description: r.description }); setShow(true); }}><FaEdit /></button>
      <button className="btn btn-sm btn-outline-danger" onClick={() => setDeleteId(r.department_id)}><FaTrash /></button>
    </div> },
  ];

  return (
    <>
      <div className="d-flex flex-wrap justify-content-between align-items-center gap-3 mb-4">
        <div><h2 className="mf-page-title">Departments</h2><p className="mf-subtitle mb-0">Hospital specialties and department information</p></div>
        <button className="btn btn-primary" onClick={() => { setEditing(null); setForm({ name: '', description: '' }); setShow(true); }}><FaPlus className="me-2" />Add department</button>
      </div>
      <Alert message={error} onClose={() => setError('')} />
      <div className="mf-card">
        <input className="form-control mf-search mb-3" placeholder="Search departments" value={search} onChange={(e) => setSearch(e.target.value)} />
        <DataTable columns={columns} rows={rows} loading={false} keyField="department_id" />
      </div>

      <Modal show={show} title={editing ? 'Edit department' : 'Add department'} onClose={() => setShow(false)}
        footer={<>
          <button type="button" className="btn btn-secondary" onClick={() => setShow(false)}>Cancel</button>
          <button type="submit" form="department-form" className="btn btn-primary" disabled={busy}>{busy ? 'Saving...' : 'Save'}</button>
        </>}>
        <form id="department-form" onSubmit={save} className="row g-3">
          <div className="col-12"><label className="form-label">Name</label><input className="form-control" value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} required /></div>
          <div className="col-12"><label className="form-label">Description</label><textarea className="form-control" rows="3" value={form.description} onChange={(e) => setForm({ ...form, description: e.target.value })} /></div>
        </form>
      </Modal>

      <Modal show={Boolean(detail)} title={detail?.name || 'Department'} onClose={() => setDetail(null)} size="modal-lg"
        footer={<button className="btn btn-secondary" onClick={() => setDetail(null)}>Close</button>}>
        <p className="mf-subtitle">{detail?.description}</p>
        <h6 className="fw-bold">Doctors in this department</h6>
        <DataTable keyField="doctor_id" rows={doctors}
          columns={[
            { key: 'full_name', label: 'Doctor' },
            { key: 'qualification', label: 'Qualification' },
            { key: 'availability_status', label: 'Availability' },
            { key: 'is_demo', label: 'Type', render: (r) => r.is_demo ? 'Demo' : 'Verified' },
          ]}
        />
      </Modal>

      <ConfirmDialog show={Boolean(deleteId)} loading={busy} message="Delete this department? It must have no doctors." onCancel={() => setDeleteId(null)} onConfirm={remove} />
    </>
  );
}
