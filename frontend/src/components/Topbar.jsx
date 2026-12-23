import { useEffect, useState } from 'react';
import { FaBell, FaSignOutAlt } from 'react-icons/fa';
import { useLocation, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { initial } from '../utils/format';
import { portal } from '../services/portalService';

const severityColors = {
  alert: '#C8795F',
  error: '#C8795F',
  danger: '#C8795F',
  warning: '#D8A23E',
  reminder: '#D8A23E',
  success: '#2E6B52',
  info: '#4A7BA7',
};

const titles = {
  '/dashboard': ['Welcome back', 'Hospital operations at a glance.'],
  '/admin-portal': ['Operations', 'Staff, collections, exports and notices.'],
  '/staff': ['Employee workspace', 'Front-desk operations overview.'],
  '/employee': ['Employee workspace', 'Front-desk operations overview.'],
  '/doctor': ['Doctor workspace', 'Your patients, schedule and consultations.'],
  '/patient': ['My health dashboard', 'Your appointments, reports and care updates.'],
};

export default function Topbar() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();
  const [alerts, setAlerts] = useState([]);
  const [showAlerts, setShowAlerts] = useState(false);
  const entry = Object.entries(titles).find(([path]) => location.pathname.startsWith(path));
  const [title, subtitle] = entry ? entry[1] : ['MediFlow', 'Healthcare management platform'];
  const today = new Date().toLocaleDateString('en-IN', { weekday: 'long', day: 'numeric', month: 'long', year: 'numeric' });

  useEffect(() => {
    portal.notifications().then(setAlerts).catch(() => {});
  }, [location.pathname]);

  const handleLogout = async () => {
    try { await logout(); } finally { navigate('/login'); }
  };

  const openAlert = async (id) => {
    try { await portal.readNotification(id); setAlerts((list) => list.map((a) => a.notification_id === id ? { ...a, is_read: 1 } : a)); } catch { /* ignore */ }
    setShowAlerts(false);
  };

  return (
    <header className="mf-topbar">
      <div>
        <p className="mf-topbar-title">{title}{location.pathname === '/dashboard' && user?.full_name ? `, ${user.full_name.split(' ')[0]}` : ''}</p>
        <p className="mf-topbar-sub">{subtitle}</p>
      </div>
      <div className="d-flex align-items-center gap-3 flex-wrap">
        <span className="mf-subtitle small d-none d-lg-inline">{today}</span>
        <div style={{ position: 'relative' }}>
          <button className="btn btn-light btn-sm" aria-label="Notifications" title="Notifications" type="button" style={{ width: 40, height: 40, borderRadius: 12, position: 'relative' }} onClick={() => setShowAlerts((v) => !v)}>
            <FaBell />
            {alerts.some((a) => !a.is_read) && <span className="position-absolute top-0 start-100 translate-middle badge rounded-pill" style={{ background: '#C8795F', fontSize: 10 }}>{alerts.filter((a) => !a.is_read).length}</span>}
          </button>
          {showAlerts && (
            <div className="card shadow-sm border-0 position-absolute end-0 mt-2 p-2" style={{ width: 330, zIndex: 50 }}>
              <div className="d-flex justify-content-between align-items-center px-2 py-1">
                <strong className="small">Notifications</strong>
                <button className="btn btn-link btn-sm p-0 text-decoration-none small" onClick={() => setShowAlerts(false)}>Close</button>
              </div>
              <div style={{ maxHeight: 320, overflowY: 'auto' }}>
                {alerts.length === 0 && <div className="p-3 small text-muted">No notifications yet.</div>}
                {alerts.map((a) => {
                  const color = severityColors[a.type] || severityColors.info;
                  return (
                    <button key={a.notification_id} className="w-100 text-start border-0 bg-white p-2 small" onClick={() => openAlert(a.notification_id)} style={{ borderBottom: '1px solid #E8EDE9', borderLeft: `3px solid ${color}`, opacity: a.is_read ? 0.65 : 1 }}>
                      <div className="fw-semibold">{a.title}</div>
                      <div className="text-muted">{a.message}</div>
                      <div className="text-muted" style={{ fontSize: 10, color }}>{a.type || 'info'} · {a.created_at}</div>
                    </button>
                  );
                })}
              </div>
            </div>
          )}
        </div>
        <button className="btn btn-link text-decoration-none text-dark d-flex align-items-center gap-2 px-0" onClick={() => navigate(user?.role === 'admin' ? '/profile' : '/login')}>
          <span className="mf-avatar">{initial(user?.full_name || user?.username || 'A')}</span>
          <span className="d-none d-sm-inline small fw-semibold" style={{ color: 'var(--text)' }}>{user?.full_name || user?.username}</span>
        </button>
        <button className="btn btn-outline-primary btn-sm" onClick={handleLogout} title="Logout">
          <FaSignOutAlt /> <span className="d-none d-sm-inline ms-1">Logout</span>
        </button>
      </div>
    </header>
  );
}
