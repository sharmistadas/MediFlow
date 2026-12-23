import { NavLink } from 'react-router-dom';
import {
  FaCalendarAlt, FaClipboardList, FaComments, FaFileMedical,
  FaHospital, FaLeaf, FaTachometerAlt, FaUserMd, FaUserTie, FaUsers,
  FaUserInjured, FaNotesMedical, FaVideo, FaProcedures, FaFirstAid ,
} from 'react-icons/fa';
import { useAuth } from '../context/AuthContext';

const adminLinks = [
  { to: '/dashboard', label: 'Dashboard', icon: <FaTachometerAlt />, end: true },
  { to: '/admin-portal', label: 'Operations', icon: <FaClipboardList /> },
  { to: '/patients', label: 'Patients', icon: <FaUsers /> },
  { to: '/doctors', label: 'Doctors', icon: <FaUserMd /> },
  { to: '/departments', label: 'Departments', icon: <FaHospital /> },
  { to: '/appointments', label: 'Appointments', icon: <FaCalendarAlt /> },
  { to: '/chatbot', label: 'AI Assistant', icon: <FaComments /> },
  { to: '/documents', label: 'Documents', icon: <FaFileMedical /> },
  { to: '/profile', label: 'Admin Profile', icon: <FaUserTie /> },
];

const staffLinks = [
  { to: '/staff', label: 'Overview', icon: <FaTachometerAlt />, end: true },
  { to: '/staff/records', label: 'Patient Records', icon: <FaUsers /> },
  { to: '/staff/scans', label: 'Scanning', icon: <FaProcedures /> },
  { to: '/staff/availability', label: 'Availability', icon: <FaUserMd /> },
  { to: '/staff/emergencies', label: 'Emergencies', icon: <FaFirstAid /> },
  { to: '/staff/reports', label: 'Medical Reports', icon: <FaFileMedical /> },
];

const doctorLinks = [
  { to: '/doctor', label: 'Dashboard', icon: <FaTachometerAlt />, end: true },
  { to: '/doctor/patients', label: 'Patient Search', icon: <FaUserInjured /> },
  { to: '/doctor/schedule', label: 'Availability', icon: <FaCalendarAlt /> },
  { to: '/doctor/reports', label: 'Reports', icon: <FaNotesMedical /> },
  { to: '/doctor/consultations', label: 'Consultations', icon: <FaVideo /> },
  { to: '/doctor/emergencies', label: 'Emergency Cases', icon: <FaFirstAid /> },
];

const patientLinks = [
  { to: '/patient', label: 'My Dashboard', icon: <FaTachometerAlt />, end: true },
  { to: '/patient/appointments', label: 'Appointments', icon: <FaCalendarAlt /> },
  { to: '/patient/scans', label: 'Scans & Reports', icon: <FaProcedures /> },
  { to: '/patient/consultations', label: 'Video Consultations', icon: <FaVideo /> },
  { to: '/patient/emergency', label: 'Emergency Help', icon: <FaFirstAid /> },
];

export default function Sidebar() {
  const { user } = useAuth();
  const role = user?.role || 'admin';
  const links = role === 'staff' ? staffLinks : role === 'doctor' ? doctorLinks : role === 'patient' ? patientLinks : adminLinks;

  return (
    <aside className="mf-sidebar">
      <div className="mf-brand">
        <div className="mf-brand-mark"><FaLeaf /></div>
        <div className="mf-brand-text">Medi<span>Flow</span></div>
      </div>
      <div className="mf-nav-label">{role === 'patient' ? 'My care' : 'Hospital management'}</div>
      <nav className="mf-nav">
        {links.map((link) => (
          <NavLink key={link.to} to={link.to} end={link.end} title={link.label}>
            {link.icon}<span className="nav-label">{link.label}</span>
          </NavLink>
        ))}
      </nav>
      <div className="mf-nav-label"><FaClipboardList className="me-1" /> <span className="nav-label">Signed in as {role}</span></div>
    </aside>
  );
}
