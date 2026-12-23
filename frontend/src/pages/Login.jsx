import { useState } from 'react';
import { Link, Navigate, useNavigate } from 'react-router-dom';
import {
  FaArrowLeft, FaUserShield, FaUserInjured, FaUserNurse, FaUserMd,
  FaEye, FaEyeSlash, FaLeaf, FaLock, FaUser, FaIdCard,
} from 'react-icons/fa';
import { useAuth } from '../context/AuthContext';
import Alert from '../components/Alert';
import { errorMessage } from '../services/api';

const roles = [
  { key: 'admin', label: 'Admin Login', icon: <FaUserShield />, desc: 'Manage hospital operations, staff, revenue and system settings.', idLabel: 'Username', placeholder: 'Enter admin username' },
  { key: 'patient', label: 'Patient Login', icon: <FaUserInjured />, desc: 'View appointments, reports, notifications and consultations.', idLabel: 'Patient ID', placeholder: 'Enter Patient ID (e.g. PAT-0001)' },
  { key: 'staff', label: 'Staff Login', icon: <FaUserNurse />, desc: 'Register patients, manage bookings and support daily operations.', idLabel: 'Staff Username', placeholder: 'Enter staff username' },
  { key: 'doctor', label: 'Doctor Login', icon: <FaUserMd />, desc: 'Manage appointments, availability, reports and consultations.', idLabel: 'Doctor Username', placeholder: 'Enter doctor username' },
];

const homeByRole = { admin: '/dashboard', staff: '/staff', doctor: '/doctor', patient: '/patient' };

export default function Login() {
  const { login, isAuthenticated, user } = useAuth();
  const navigate = useNavigate();
  const [selected, setSelected] = useState(null);
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [showPassword, setShowPassword] = useState(false);
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);

  if (isAuthenticated) return <Navigate to={homeByRole[user?.role] || '/dashboard'} replace />;

  const submit = async (e) => {
    e.preventDefault();
    setBusy(true); setError('');
    try {
      const res = await login(username, password, selected.key);
      navigate(homeByRole[res.role] || '/dashboard');
    } catch (err) {
      setError(errorMessage(err));
    } finally { setBusy(false); }
  };

  return (
    <div className="mf-login-bg">
      <div className="mf-login-wrap" style={{ maxWidth: 1080 }}>
        <section className="mf-login-panel" style={{ backgroundImage: "linear-gradient(160deg, rgba(47,90,74,.88), rgba(74,122,103,.82)), url('https://images.unsplash.com/photo-1579684385127-1ef15d508118?auto=format&fit=crop&w=1200&q=80')", backgroundSize: 'cover', backgroundPosition: 'center' }}>
          <div>
            <Link className="lp-brand" to="/" style={{ color: '#F7FBF9' }}>
              <span className="lp-brand-mark" style={{ background: 'rgba(255,255,255,.16)', borderColor: 'rgba(255,255,255,.25)', color: '#fff' }}><FaLeaf /></span>
              MediFlow
            </Link>
            <span className="mf-login-kicker" style={{ marginTop: 18 }}>Secure access portal</span>
            <h1>Sign in to the right workspace.</h1>
            <p>Choose your role to access the tools and information meant for you. Each role has its own secure dashboard and permissions.</p>
          </div>
          <Link to="/" className="lp-btn lp-btn-outline mt-4" style={{ color: '#F0F7F3', borderColor: 'rgba(255,255,255,.35)', alignSelf: 'flex-start' }}>
            <FaArrowLeft /> Back to home
          </Link>
        </section>

        <section className="mf-login-card">
          {!selected ? (
            <>
              <div className="mf-login-brand">
                <div className="mark"><FaLeaf /></div>
                <div><h2 className="mf-page-title mb-0">Choose login type</h2><span className="mf-subtitle">Select your role to continue</span></div>
              </div>
              <div className="d-grid gap-3">
                {roles.map((r) => (
                  <button key={r.key} className="role-pick" onClick={() => { setSelected(r); setError(''); setUsername(''); setPassword(''); }}>
                    <div className="role-pick-icon">{r.icon}</div>
                    <div className="text-start"><div className="fw-semibold" style={{ color: 'var(--forest)' }}>{r.label}</div><div className="small" style={{ color: 'var(--muted)' }}>{r.desc}</div></div>
                  </button>
                ))}
              </div>
            </>
          ) : (
            <>
              <button className="btn btn-link px-0 mb-2 text-decoration-none" onClick={() => { setSelected(null); setError(''); }}><FaArrowLeft className="me-2" />Back</button>
              <div className="mf-login-brand">
                <div className="mark">{selected.icon}</div>
                <div><h2 className="mf-page-title mb-0">{selected.label}</h2><span className="mf-subtitle">Enter your credentials to continue</span></div>
              </div>
              <Alert message={error} onClose={() => setError('')} />
              <form onSubmit={submit}>
                <div className="mb-3">
                  <label className="form-label small fw-semibold" htmlFor="login-username">{selected.idLabel}</label>
                  <div className="input-group">
                    <span className="input-group-text">{selected.key === 'patient' ? <FaIdCard /> : <FaUser />}</span>
                    <input id="login-username" className="form-control" value={username} onChange={(e) => setUsername(e.target.value)} required autoFocus placeholder={selected.placeholder} autoComplete="username" />
                  </div>
                </div>
                <div className="mb-4">
                  <label className="form-label small fw-semibold" htmlFor="login-password">Password</label>
                  <div className="input-group mf-password-wrap">
                    <span className="input-group-text"><FaLock /></span>
                    <input id="login-password" type={showPassword ? 'text' : 'password'} className="form-control" value={password} onChange={(e) => setPassword(e.target.value)} required autoComplete="current-password" placeholder="Enter password" />
                    <button type="button" className="mf-password-toggle" onClick={() => setShowPassword((v) => !v)} aria-label={showPassword ? 'Hide password' : 'Show password'}>
                      {showPassword ? <FaEyeSlash /> : <FaEye />}
                    </button>
                  </div>
                </div>
                <button className="btn btn-primary w-100 py-2" disabled={busy}>{busy ? 'Signing in...' : `Sign in as ${selected.label.replace(' Login','')}`}</button>
              </form>
              <p className="mf-auth-note">Access is limited to authorized users. If you need an account, contact the hospital administrator or front desk.</p>
            </>
          )}
        </section>
      </div>
    </div>
  );
}
