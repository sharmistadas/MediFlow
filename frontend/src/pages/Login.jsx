import { useState } from 'react';
import { Navigate, useNavigate } from 'react-router-dom';
import {
  FaArrowLeft, FaCheckCircle, FaEye, FaEyeSlash, FaLeaf,
  FaLock, FaShieldAlt, FaUser,
} from 'react-icons/fa';
import { Link } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import Alert from '../components/Alert';
import { errorMessage } from '../services/api';

export default function Login() {
  const { login, isAuthenticated } = useAuth();
  const navigate = useNavigate();
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [showPassword, setShowPassword] = useState(false);
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);

  if (isAuthenticated) return <Navigate to="/dashboard" replace />;

  const submit = async (event) => {
    event.preventDefault();
    setBusy(true);
    setError('');
    try {
      await login(username, password);
      navigate('/dashboard');
    } catch (err) {
      setError(errorMessage(err));
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="mf-login-bg">
      <div className="mf-login-wrap">
        <section className="mf-login-panel">
          <div>
            <Link className="lp-brand" to="/" style={{ color: '#F7FBF9' }}>
              <span className="lp-brand-mark" style={{ background: 'rgba(255,255,255,.16)', borderColor: 'rgba(255,255,255,.25)', color: '#fff' }}><FaLeaf /></span>
              MediFlow
            </Link>
            <span className="mf-login-kicker"><FaShieldAlt /> Administrator workspace</span>
            <h1>A calmer way to manage hospital operations.</h1>
            <p>Sign in to access patient records, care teams, appointments, documents and the AI enquiry workspace.</p>
            <ul className="mf-login-points">
              <li><FaCheckCircle /> Connected hospital information</li>
              <li><FaCheckCircle /> Clear appointment workflows</li>
              <li><FaCheckCircle /> Document-backed AI enquiries</li>
            </ul>
          </div>
          <Link to="/" className="lp-btn lp-btn-outline mt-4" style={{ color: '#F0F7F3', borderColor: 'rgba(255,255,255,.35)', alignSelf: 'flex-start' }}>
            <FaArrowLeft /> Back to home
          </Link>
        </section>

        <section className="mf-login-card">
          <div className="mf-login-brand">
            <div className="mark"><FaLeaf /></div>
            <div><h2 className="mf-page-title mb-0">Welcome back</h2><span className="mf-subtitle">Sign in to your administrator account</span></div>
          </div>
          <Alert message={error} onClose={() => setError('')} />
          <form onSubmit={submit}>
            <div className="mb-3">
              <label className="form-label small fw-semibold" htmlFor="login-username">Username</label>
              <div className="input-group">
                <span className="input-group-text"><FaUser /></span>
                <input id="login-username" aria-label="Username" className="form-control" value={username} onChange={(e) => setUsername(e.target.value)} required autoFocus autoComplete="username" />
              </div>
            </div>
            <div className="mb-4">
              <label className="form-label small fw-semibold" htmlFor="login-password">Password</label>
              <div className="input-group mf-password-wrap">
                <span className="input-group-text"><FaLock /></span>
                <input id="login-password" aria-label="Password" type={showPassword ? 'text' : 'password'} className="form-control" value={password} onChange={(e) => setPassword(e.target.value)} required autoComplete="current-password" />
                <button type="button" className="mf-password-toggle" onClick={() => setShowPassword((v) => !v)} aria-label={showPassword ? 'Hide password' : 'Show password'}>
                  {showPassword ? <FaEyeSlash /> : <FaEye />}
                </button>
              </div>
            </div>
            <button className="btn btn-primary w-100 py-2" disabled={busy}>
              {busy ? 'Signing in...' : 'Sign in'}
            </button>
          </form>
          <p className="mf-auth-note">Access is limited to authorized administrators. Contact your system administrator if you need an account.</p>
        </section>
      </div>
    </div>
  );
}
