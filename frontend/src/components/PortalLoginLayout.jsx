import { useState } from 'react';
import { Link, Navigate, useNavigate } from 'react-router-dom';
import {
  FaArrowLeft, FaArrowRight, FaCheckCircle, FaEye, FaEyeSlash,
  FaIdCard, FaLock, FaShieldAlt,
} from 'react-icons/fa';
import { useAuth } from '../context/AuthContext';
import { errorMessage } from '../services/api';
import Alert from './Alert';
import BrandLogo from './BrandLogo';

export default function PortalLoginLayout({ config }) {
  const { login, isAuthenticated } = useAuth();
  const navigate = useNavigate();
  const [identifier, setIdentifier] = useState('');
  const [password, setPassword] = useState('');
  const [showPassword, setShowPassword] = useState(false);
  const [rememberMe, setRememberMe] = useState(false);
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);

  if (isAuthenticated) return <Navigate to={config.home} replace />;

  const submit = async (event) => {
    event.preventDefault();
    setBusy(true);
    setError('');
    try {
      await login(identifier.trim(), password, config.role, rememberMe);
      navigate(config.home, { replace: true });
    } catch (err) {
      setError(errorMessage(err));
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="pl-login-page">
      <div className="pl-login-background" aria-hidden="true">
        <img
          src={config.image}
          srcSet={`${config.imageSmall} 900w, ${config.image} 1800w, ${config.imageLarge} 2200w`}
          sizes="100vw"
          alt=""
          style={{ objectPosition: config.imagePosition }}
        />
        <div className="pl-login-overlay" />
      </div>

      <div className="pl-login-shell">
        <header className="pl-login-top">
          <BrandLogo light />
          <Link className="pl-login-back" to="/explore-features">
            <FaArrowLeft /> Back to features
          </Link>
        </header>

        <div className="pl-login-grid">
          <section className="pl-login-intro">
            <span className="pl-login-kicker"><FaShieldAlt /> {config.eyebrow}</span>
            <div className="pl-login-intro-icon">{config.icon}</div>
            <h1>{config.heading}</h1>
            <p>{config.intro}</p>
            <div className="pl-login-assurance">
              <span><FaCheckCircle /> Role-based access control</span>
              <span><FaCheckCircle /> Secure password hashing</span>
              <span><FaCheckCircle /> Protected dashboard routes</span>
            </div>
          </section>

          <section className="pl-login-form-card">
            <div className="pl-login-card-head">
              <div className="pl-login-card-icon">{config.icon}</div>
              <div>
                <h2>{config.title}</h2>
                <p>Enter your credentials to continue securely.</p>
              </div>
            </div>

            <Alert message={error} onClose={() => setError('')} />

            <form onSubmit={submit}>
              <div className="mb-3">
                <label className="form-label small fw-semibold" htmlFor={`identifier-${config.role}`}>
                  {config.idLabel}
                </label>
                <div className="input-group pl-input-group">
                  <span className="input-group-text"><FaIdCard /></span>
                  <input
                    id={`identifier-${config.role}`}
                    className="form-control"
                    value={identifier}
                    onChange={(event) => setIdentifier(event.target.value)}
                    placeholder={config.placeholder}
                    required
                    autoFocus
                    autoComplete="username"
                  />
                </div>
              </div>

              <div className="mb-3">
                <label className="form-label small fw-semibold" htmlFor={`password-${config.role}`}>
                  Password
                </label>
                <div className="input-group pl-input-group pl-password-wrap">
                  <span className="input-group-text"><FaLock /></span>
                  <input
                    id={`password-${config.role}`}
                    type={showPassword ? 'text' : 'password'}
                    className="form-control"
                    value={password}
                    onChange={(event) => setPassword(event.target.value)}
                    required
                    autoComplete="current-password"
                    placeholder="Enter password"
                  />
                  <button
                    type="button"
                    className="pl-password-toggle"
                    onClick={() => setShowPassword((value) => !value)}
                    aria-label={showPassword ? 'Hide password' : 'Show password'}
                  >
                    {showPassword ? <FaEyeSlash /> : <FaEye />}
                    <span>{showPassword ? 'Hide' : 'Show'}</span>
                  </button>
                </div>
              </div>

              <div className="pl-remember-row">
                <input
                  id={`remember-${config.role}`}
                  type="checkbox"
                  checked={rememberMe}
                  onChange={(event) => setRememberMe(event.target.checked)}
                />
                <label htmlFor={`remember-${config.role}`}>Remember Me</label>
              </div>

              <button className="lp-btn lp-btn-primary pl-submit" type="submit" disabled={busy}>
                {busy ? 'Signing in...' : 'Login'} {!busy && <FaArrowRight />}
              </button>
            </form>

            <p className="pl-login-note">
              Access is limited to authorized {config.title.replace(' Portal', '')} users. Contact the hospital administrator if you need an account.
            </p>
          </section>
        </div>
      </div>
    </div>
  );
}
