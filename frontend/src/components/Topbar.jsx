import { FaBell, FaSignOutAlt } from 'react-icons/fa';
import { useLocation, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { initial } from '../utils/format';

const titles = {
  '/dashboard': ['Welcome back', 'Here is what is happening across the hospital today.'],
  '/patients': ['Patients', 'Manage patient records and profiles.'],
  '/doctors': ['Doctors', 'View and manage doctor information.'],
  '/departments': ['Departments', 'Organize hospital specialties and teams.'],
  '/appointments': ['Appointments', 'Track and manage appointment schedules.'],
  '/chatbot': ['AI Assistant', 'Answer general hospital enquiries with document-backed responses.'],
  '/documents': ['Documents', 'Manage knowledge documents used by the AI assistant.'],
  '/profile': ['Admin Profile', 'Your account and security details.'],
};

export default function Topbar() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();
  const entry = Object.entries(titles).find(([path]) => location.pathname.startsWith(path));
  const [title, subtitle] = entry ? entry[1] : ['MediFlow', 'Healthcare management platform'];
  const today = new Date().toLocaleDateString('en-IN', { weekday: 'long', day: 'numeric', month: 'long', year: 'numeric' });

  const handleLogout = async () => {
    await logout();
    navigate('/login');
  };

  return (
    <header className="mf-topbar">
      <div>
        <p className="mf-topbar-title">{title}{location.pathname === '/dashboard' && user?.full_name ? `, ${user.full_name.split(' ')[0]}` : ''}</p>
        <p className="mf-topbar-sub">{subtitle}</p>
      </div>
      <div className="d-flex align-items-center gap-3 flex-wrap">
        <span className="mf-subtitle small d-none d-lg-inline">{today}</span>
        <button className="btn btn-light btn-sm" aria-label="Notifications" title="Notifications" type="button" style={{ width: 40, height: 40, borderRadius: 12 }}>
          <FaBell />
        </button>
        <button className="btn btn-link text-decoration-none text-dark d-flex align-items-center gap-2 px-0" onClick={() => navigate('/profile')}>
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
