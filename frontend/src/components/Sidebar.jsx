import { NavLink } from 'react-router-dom';
import {
  FaCalendarAlt, FaClipboardList, FaComments, FaFileMedical,
  FaHospital, FaLeaf, FaTachometerAlt, FaUserMd, FaUserTie, FaUsers,
} from 'react-icons/fa';

const links = [
  { to: '/dashboard', label: 'Dashboard', icon: <FaTachometerAlt />, end: true },
  { to: '/patients', label: 'Patients', icon: <FaUsers /> },
  { to: '/doctors', label: 'Doctors', icon: <FaUserMd /> },
  { to: '/departments', label: 'Departments', icon: <FaHospital /> },
  { to: '/appointments', label: 'Appointments', icon: <FaCalendarAlt /> },
  { to: '/chatbot', label: 'AI Assistant', icon: <FaComments /> },
  { to: '/documents', label: 'Documents', icon: <FaFileMedical /> },
  { to: '/profile', label: 'Admin Profile', icon: <FaUserTie /> },
];

export default function Sidebar() {
  return (
    <aside className="mf-sidebar">
      <div className="mf-brand">
        <div className="mf-brand-mark"><FaLeaf /></div>
        <div className="mf-brand-text">Medi<span>Flow</span></div>
      </div>
      <div className="mf-nav-label">Hospital management</div>
      <nav className="mf-nav">
        {links.map((link) => (
          <NavLink key={link.to} to={link.to} end={link.end} title={link.label}>
            {link.icon}<span className="nav-label">{link.label}</span>
          </NavLink>
        ))}
      </nav>
      <div className="mf-nav-label"><FaClipboardList className="me-1" /> <span className="nav-label">Healthcare platform</span></div>
    </aside>
  );
}
