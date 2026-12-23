import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom';
import { useAuth } from './context/AuthContext';
import MainLayout from './layouts/MainLayout';
import { homeFor } from './utils/roles';
import Landing from './pages/Landing';
import ExploreFeatures from './pages/ExploreFeatures';
import Login from './pages/Login';
import AdminLogin from './pages/AdminLogin';
import DoctorLogin from './pages/DoctorLogin';
import EmployeeLogin from './pages/EmployeeLogin';
import Dashboard from './pages/Dashboard';
import AdminPortal from './pages/AdminPortal';
import StaffDashboard from './pages/StaffDashboard';
import DoctorDashboard from './pages/DoctorDashboard';
import PatientDashboard from './pages/PatientDashboard';
import Patients from './pages/Patients';
import AddPatient from './pages/AddPatient';
import PatientDetails from './pages/PatientDetails';
import Doctors from './pages/Doctors';
import DoctorDetails from './pages/DoctorDetails';
import Departments from './pages/Departments';
import Appointments from './pages/Appointments';
import BookAppointment from './pages/BookAppointment';
import Chatbot from './pages/Chatbot';
import Documents from './pages/Documents';
import AdminProfile from './pages/AdminProfile';

function Protected({ children, roles }) {
  const { isAuthenticated, user } = useAuth();
  if (!isAuthenticated) return <Navigate to="/login" replace />;
  if (roles && !roles.includes(user?.role)) return <Navigate to={homeFor(user?.role)} replace />;
  return children;
}

const admin = ['admin', 'superadmin'];
const staffAccess = ['staff', ...admin];
const doctorAccess = ['doctor'];
const patientAccess = ['patient'];

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<Landing />} />
        <Route path="/explore-features" element={<ExploreFeatures />} />
        <Route path="/login" element={<Login />} />
        <Route path="/login/admin" element={<AdminLogin />} />
        <Route path="/login/doctor" element={<DoctorLogin />} />
        <Route path="/login/employee" element={<EmployeeLogin />} />

        {/* Shared appointments access for admin and employees */}
        <Route element={<Protected roles={staffAccess}><MainLayout /></Protected>}>
          <Route path="/appointments" element={<Appointments />} />
          <Route path="/appointments/new" element={<BookAppointment />} />
        </Route>

        {/* Admin area (original admin features preserved) */}
        <Route element={<Protected roles={admin}><MainLayout /></Protected>}>
          <Route path="/dashboard" element={<Dashboard />} />
          <Route path="/admin-portal" element={<AdminPortal />} />
          <Route path="/patients" element={<Patients />} />
          <Route path="/patients/new" element={<AddPatient />} />
          <Route path="/patients/:id" element={<PatientDetails />} />
          <Route path="/doctors" element={<Doctors />} />
          <Route path="/doctors/:id" element={<DoctorDetails />} />
          <Route path="/departments" element={<Departments />} />
          <Route path="/chatbot" element={<Chatbot />} />
          <Route path="/documents" element={<Documents />} />
          <Route path="/profile" element={<AdminProfile />} />
        </Route>

        {/* Staff area */}
        <Route element={<Protected roles={staffAccess}><MainLayout /></Protected>}>
          <Route path="/staff" element={<StaffDashboard section="overview" />} />
          <Route path="/staff/records" element={<StaffDashboard section="records" />} />
          <Route path="/staff/scans" element={<StaffDashboard section="scans" />} />
          <Route path="/staff/availability" element={<StaffDashboard section="availability" />} />
          <Route path="/staff/emergencies" element={<StaffDashboard section="emergencies" />} />
          <Route path="/staff/reports" element={<StaffDashboard section="reports" />} />
          {/* Employee dashboard aliases used by the Employee Portal */}
          <Route path="/employee" element={<StaffDashboard section="overview" />} />
          <Route path="/employee/records" element={<StaffDashboard section="records" />} />
          <Route path="/employee/scans" element={<StaffDashboard section="scans" />} />
          <Route path="/employee/availability" element={<StaffDashboard section="availability" />} />
          <Route path="/employee/emergencies" element={<StaffDashboard section="emergencies" />} />
          <Route path="/employee/reports" element={<StaffDashboard section="reports" />} />
        </Route>

        {/* Doctor area */}
        <Route element={<Protected roles={doctorAccess}><MainLayout /></Protected>}>
          <Route path="/doctor" element={<DoctorDashboard section="overview" />} />
          <Route path="/doctor/patients" element={<DoctorDashboard section="patients" />} />
          <Route path="/doctor/schedule" element={<DoctorDashboard section="schedule" />} />
          <Route path="/doctor/reports" element={<DoctorDashboard section="reports" />} />
          <Route path="/doctor/consultations" element={<DoctorDashboard section="consultations" />} />
          <Route path="/doctor/emergencies" element={<DoctorDashboard section="emergencies" />} />
        </Route>

        {/* Patient area */}
        <Route element={<Protected roles={patientAccess}><MainLayout /></Protected>}>
          <Route path="/patient" element={<PatientDashboard />} />
          <Route path="/patient/appointments" element={<PatientDashboard />} />
          <Route path="/patient/scans" element={<PatientDashboard />} />
          <Route path="/patient/consultations" element={<PatientDashboard />} />
          <Route path="/patient/emergency" element={<PatientDashboard />} />
        </Route>

        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </BrowserRouter>
  );
}
