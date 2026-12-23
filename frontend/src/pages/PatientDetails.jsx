import { useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import Alert from '../components/Alert';
import Badge from '../components/Badge';
import DataTable from '../components/DataTable';
import Loader from '../components/Loader';
import { errorMessage } from '../services/api';
import { getPatient, getPatientAppointments } from '../services/patientService';
import { formatDate } from '../utils/format';

export default function PatientDetails() {
  const { id } = useParams();
  const [patient, setPatient] = useState(null);
  const [appointments, setAppointments] = useState([]);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([getPatient(id), getPatientAppointments(id)])
      .then(([p, a]) => { setPatient(p); setAppointments(a); })
      .catch((err) => setError(errorMessage(err)))
      .finally(() => setLoading(false));
  }, [id]);

  if (loading) return <Loader label="Loading patient profile..." />;
  if (!patient) return <Alert message={error || 'Patient not found'} />;

  const fields = [
    ['Patient ID', patient.patient_id], ['Full name', patient.full_name],
    ['Age', patient.age], ['Gender', patient.gender], ['Phone', patient.phone],
    ['Email', patient.email], ['Address', patient.address], ['City', patient.city],
    ['Registration date', formatDate(patient.registration_date)],
  ];

  return (
    <>
      <div className="d-flex justify-content-between align-items-center mb-4">
        <div><h2 className="mf-page-title">{patient.full_name}</h2><p className="mf-subtitle mb-0">Patient profile and appointment history</p></div>
        <Link to="/patients" className="btn btn-outline-secondary">Back to patients</Link>
      </div>
      <Alert message={error} onClose={() => setError('')} />
      <div className="row g-3">
        <div className="col-lg-5">
          <div className="mf-card">
            <h5 className="fw-bold mb-3">Patient details</h5>
            <dl className="row mb-0">
              {fields.map(([label, value]) => (
                <div className="col-6 mb-3" key={label}>
                  <dt className="mf-subtitle small">{label}</dt>
                  <dd className="mb-0">{value || '-'}</dd>
                </div>
              ))}
            </dl>
          </div>
        </div>
        <div className="col-lg-7">
          <div className="mf-card">
            <h5 className="fw-bold mb-3">Appointment history</h5>
            <DataTable
              keyField="appointment_id"
              columns={[
                { key: 'appointment_date', label: 'Date', render: (r) => formatDate(r.appointment_date) },
                { key: 'appointment_time', label: 'Time' },
                { key: 'doctor_name', label: 'Doctor' },
                { key: 'department_name', label: 'Department' },
                { key: 'status', label: 'Status', render: (r) => <Badge value={r.status} /> },
              ]}
              rows={appointments}
            />
          </div>
        </div>
      </div>
    </>
  );
}
