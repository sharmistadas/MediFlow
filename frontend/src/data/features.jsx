import {
  FaCalendarAlt, FaChartLine, FaFileMedical, FaFirstAid, FaHospital,
  FaProcedures, FaUserInjured, FaUserMd, FaUserTie, FaVideo,
} from 'react-icons/fa';

export const HOSPITAL_FEATURES = [
  {
    title: 'Patient Management',
    icon: <FaUserInjured />,
    description: 'Register patients, keep records searchable and review histories in one place.',
    details: [
      'Create and update synthetic patient profiles with contact details.',
      'Search by name, phone, email or patient code.',
      'Open a patient record to review appointments and associated workflows.',
    ],
  },
  {
    title: 'Doctor Management',
    icon: <FaUserMd />,
    description: 'Maintain doctor profiles, specialties, qualifications and availability.',
    details: [
      'Organize doctors by department and experience.',
      'Review clinical profiles in a consistent directory.',
      'Connect doctors to appointments, scans and consultation workflows.',
    ],
  },
  {
    title: 'Employee Management',
    icon: <FaUserTie />,
    description: 'Manage hospital staff accounts and assign front-desk responsibilities.',
    details: [
      'Administrators can create employee accounts with role-based access.',
      'Employees register patients and coordinate daily workflows.',
      'Each portal sees only the tools its role is allowed to use.',
    ],
  },
  {
    title: 'Department Management',
    icon: <FaHospital />,
    description: 'Keep every specialty structured, searchable and easy to explore.',
    details: [
      'Maintain a clean directory of hospital departments.',
      'Link doctors and appointments to the right specialty.',
      'Review department-level activity from the admin workspace.',
    ],
  },
  {
    title: 'Appointment Booking',
    icon: <FaCalendarAlt />,
    description: 'Book visits with conflict-safe slots and clear status tracking.',
    details: [
      'Choose patient, doctor, department, date and time.',
      'Duplicate doctor slots are blocked automatically.',
      'Filter appointments by date, status and doctor.',
    ],
  },
  {
    title: 'Scanning and Diagnostic Management',
    icon: <FaProcedures />,
    description: 'Schedule scans and follow diagnostic requests across care teams.',
    details: [
      'Employees schedule scans for patients and doctors.',
      'Doctors review diagnostic cases linked to their patients.',
      'Scan appointments remain connected to the patient record.',
    ],
  },
  {
    title: 'Medical Reports',
    icon: <FaFileMedical />,
    description: 'Upload, organize and download medical reports securely.',
    details: [
      'Authorized roles can attach reports to patients and scans.',
      'Doctors and patients can review relevant reports.',
      'Server-generated PDF and DOCX summaries support reporting needs.',
    ],
  },
  {
    title: 'Emergency Management',
    icon: <FaFirstAid />,
    description: 'Raise urgent requests and keep assigned doctors informed.',
    details: [
      'Employees can create emergency requests with patient context.',
      'Doctors see cases assigned to them and update their status.',
      'Notifications keep care teams aware of changes.',
    ],
  },
  {
    title: 'Online Video Consultation',
    icon: <FaVideo />,
    description: 'Schedule real consultation rooms and join through secure links.',
    details: [
      'Consultations are linked to patients and doctors.',
      'A joinable room URL is generated for each scheduled session.',
      'Patients and doctors see consultations in their own dashboards.',
    ],
  },
  {
    title: 'Hospital Revenue Management',
    icon: <FaChartLine />,
    description: 'Track collections, payments and revenue reports for administration.',
    details: [
      'Administrators record payments and review collection activity.',
      'Revenue dashboards summarize financial workflows.',
      'Exportable reports support daily and revenue reviews.',
    ],
  },
];
