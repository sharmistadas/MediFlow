import { useEffect, useState } from 'react';
import { Link, useLocation } from 'react-router-dom';
import { FaEdit, FaPlus, FaTrash } from 'react-icons/fa';
import Alert from '../components/Alert';
import Badge from '../components/Badge';
import ConfirmDialog from '../components/ConfirmDialog';
import DataTable from '../components/DataTable';
import Modal from '../components/Modal';
import { errorMessage } from '../services/api';
import * as appointmentService from '../services/appointmentService';
import { formatDate } from '../utils/format';

export default function Appointments() {
  const location = useLocation();
  const [rows, setRows] = useState([]);
  const [notice, setNotice] = useState(
    location.state?.booked ? `Demo appointment #${location.state.booked} booked.` : '',
  );
  const [search, setSearch] = useState('');
  const [status, setStatus] = useState('');
  const [date, setDate] = useState('');
  const [error, setError] = useState('');
  const [editing, setEditing] = useState(null);
  const [editStatus, setEditStatus] = useState('pending');
  const [deleteId, setDeleteId] = useState(null);
  const [busy, setBusy] = useState(false);

  const load = () => {
    const params = { search };
    if (status) params.status = status;
    if (date) params.appointment_date = date;
    appointmentService.getAppointments(params)
      .then(setRows)
      .catch((err) => setError(errorMessage(err)));
  };
  useEffect(load, [search, status, date]);

  const saveStatus = async () => {
    setBusy(true);
    try {
      await appointmentService.updateAppointment(editing.appointment_id, { status: editStatus });
      setEditing(null);
      setNotice('Appointment status updated.');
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
      await appointmentService.deleteAppointment(deleteId);
      setDeleteId(null);
      setNotice('Appointment deleted.');
      load();
    } catch (err) {
      setError(errorMessage(err));
    } finally {
      setBusy(false);
    }
  };

  const columns = [
    { key: 'appointment_id', label: 'ID' },
    { key: 'patient_name', label: 'Patient' },
    { key: 'doctor_name', label: 'Doctor' },
    { key: 'department_name', label: 'Department' },
    { key: 'appointment_date', label: 'Date', render: (r) => formatDate(r.appointment_date) },
    { key: 'appointment_time', label: 'Time' },
    { key: 'status', label: 'Status', render: (r) => <Badge value={r.status} /> },
    { key: 'actions', label: 'Actions', render: (r) => <div className="d-flex gap-2">
      <button className="btn btn-sm btn-outline-secondary" onClick={() => { setEditing(r); setEditStatus(r.status); }}><FaEdit /></button>
      <button className="btn btn-sm btn-outline-danger" onClick={() => setDeleteId(r.appointment_id)}><FaTrash /></button>
    </div> },
  ];

  return (
    <>
      <div className="d-flex flex-wrap justify-content-between align-items-center gap-3 mb-4">
        <div><h2 className="mf-page-title">Appointments</h2><p className="mf-subtitle mb-0">Fictional demo slots · unique doctor + date + time enforced by SQL</p></div>
        <Link to="/appointments/new" className="btn btn-primary"><FaPlus className="me-2" />Book appointment</Link>
      </div>
      <Alert message={error} onClose={() => setError('')} />
      <Alert message={notice} type="success" onClose={() => setNotice('')} />
      <div className="mf-card">
        <div className="row g-2 mb-3">
          <div className="col-md-5"><input className="form-control" placeholder="Search patient, doctor or reason" value={search} onChange={(e) => setSearch(e.target.value)} /></div>
          <div className="col-md-3"><select className="form-select" value={status} onChange={(e) => setStatus(e.target.value)}><option value="">All statuses</option><option>pending</option><option>confirmed</option><option>completed</option><option>cancelled</option></select></div>
          <div className="col-md-3"><input type="date" className="form-control" value={date} onChange={(e) => setDate(e.target.value)} /></div>
          <div className="col-md-1 d-grid"><span className="badge bg-light text-primary py-2">{rows.length}</span></div>
        </div>
        <DataTable columns={columns} rows={rows} loading={false} keyField="appointment_id" />
      </div>

      <Modal show={Boolean(editing)} title={`Update appointment #${editing?.appointment_id}`} onClose={() => setEditing(null)}
        footer={<>
          <button className="btn btn-secondary" onClick={() => setEditing(null)}>Cancel</button>
          <button className="btn btn-primary" onClick={saveStatus} disabled={busy}>{busy ? 'Saving...' : 'Update status'}</button>
        </>}>
        <label className="form-label">Status</label>
        <select className="form-select" value={editStatus} onChange={(e) => setEditStatus(e.target.value)}>
          <option>pending</option><option>confirmed</option><option>completed</option><option>cancelled</option>
        </select>
      </Modal>
      <ConfirmDialog show={Boolean(deleteId)} loading={busy} message="Delete this demo appointment?" onCancel={() => setDeleteId(null)} onConfirm={remove} />
    </>
  );
}
