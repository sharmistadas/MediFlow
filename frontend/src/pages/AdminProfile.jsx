import { useEffect, useState } from 'react';
import { FaShieldAlt, FaUserTie } from 'react-icons/fa';
import Alert from '../components/Alert';
import Loader from '../components/Loader';
import { errorMessage } from '../services/api';
import { getMe } from '../services/authService';
import { formatDate } from '../utils/format';

export default function AdminProfile() {
  const [admin, setAdmin] = useState(null);
  const [error, setError] = useState('');

  useEffect(() => {
    getMe().then(setAdmin).catch((err) => setError(errorMessage(err)));
  }, []);

  if (!admin && !error) return <Loader label="Loading admin profile..." />;

  const fields = [
    ['Admin ID', admin?.admin_id], ['Username', admin?.username],
    ['Full name', admin?.full_name], ['Email', admin?.email],
    ['Role', admin?.role], ['Active', admin?.is_active ? 'Yes' : 'No'],
    ['Created', formatDate(admin?.created_at)],
  ];

  return (
    <>
      <div className="mb-4"><h2 className="mf-page-title">Admin profile</h2><p className="mf-subtitle mb-0">JWT-protected administrator account</p></div>
      <Alert message={error} onClose={() => setError('')} />
      <div className="row g-3">
        <div className="col-lg-7">
          <div className="mf-card">
            <div className="d-flex align-items-center gap-3 mb-4">
              <div className="mf-stat-icon"><FaUserTie /></div>
              <div><h5 className="fw-bold mb-0">{admin?.full_name}</h5><span className="mf-subtitle">@{admin?.username}</span></div>
            </div>
            <dl className="row mb-0">
              {fields.map(([label, value]) => (
                <div className="col-md-6 mb-3" key={label}>
                  <dt className="mf-subtitle small">{label}</dt><dd className="mb-0">{value ?? '-'}</dd>
                </div>
              ))}
            </dl>
          </div>
        </div>
        <div className="col-lg-5">
          <div className="mf-card">
            <h5 className="fw-bold mb-3"><FaShieldAlt className="me-2 text-primary" />Security notes</h5>
            <ul className="mf-subtitle small mb-0">
              <li>Passwords are stored as bcrypt hashes in SQLite.</li>
              <li>Admin routes require a valid JWT token.</li>
              <li>Roles: admin and superadmin.</li>
              <li>All SQL queries are parameterized.</li>
              <li>Use a strong password and keep credentials private in real deployments.</li>
            </ul>
          </div>
        </div>
      </div>
    </>
  );
}
