import { useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import Alert from '../components/Alert';
import Badge from '../components/Badge';
import Loader from '../components/Loader';
import { errorMessage } from '../services/api';
import { getDoctor } from '../services/doctorService';

export default function DoctorDetails() {
  const { id } = useParams();
  const [doctor, setDoctor] = useState(null);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    getDoctor(id)
      .then(setDoctor)
      .catch((err) => setError(errorMessage(err)))
      .finally(() => setLoading(false));
  }, [id]);

  if (loading) return <Loader label="Loading doctor profile..." />;
  if (!doctor) return <Alert message={error || 'Doctor not found'} />;

  const fields = [
    ['Doctor ID', doctor.doctor_id], ['Name', doctor.full_name],
    ['Department', doctor.department_name], ['Qualification', doctor.qualification],
    ['Experience', `${doctor.experience_years} years`], ['Contact', doctor.contact],
    ['Availability', <Badge value={doctor.availability_status} />],
    ['Record type', doctor.is_demo ? 'Fictional educational record' : 'Verified record'],
    ['Source', doctor.source_reference],
  ];

  return (
    <>
      <div className="d-flex justify-content-between align-items-center mb-4">
        <div><h2 className="mf-page-title">{doctor.full_name}</h2><p className="mf-subtitle mb-0">Doctor profile</p></div>
        <Link to="/doctors" className="btn btn-outline-secondary">Back to doctors</Link>
      </div>
      {doctor.is_demo && <div className="alert alert-warning">This is a Fictional educational record. No real schedule, fee or availability is represented.</div>}
      <Alert message={error} onClose={() => setError('')} />
      <div className="mf-card" style={{ maxWidth: 760 }}>
        <dl className="row mb-0">
          {fields.map(([label, value]) => (
            <div className="col-md-6 mb-3" key={label}>
              <dt className="mf-subtitle small">{label}</dt><dd className="mb-0">{value || '-'}</dd>
            </div>
          ))}
        </dl>
      </div>
    </>
  );
}
