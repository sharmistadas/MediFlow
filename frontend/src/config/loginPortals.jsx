import { FaStethoscope, FaUserShield, FaUsers } from 'react-icons/fa';

const unsplash = (photoId, width) =>
  `https://images.unsplash.com/${photoId}?auto=format&fit=crop&w=${width}&q=85`;

export const LOGIN_PORTALS = {
  admin: {
    role: 'admin',
    title: 'Admin Portal',
    description:
      'Manage hospital operations, doctors, employees, departments, patients, appointments, financial reports and hospital revenue.',
    buttonLabel: 'Admin Login',
    idLabel: 'Admin ID or Email',
    placeholder: 'Enter Admin ID or email',
    path: '/login/admin',
    home: '/dashboard',
    icon: <FaUserShield />,
    eyebrow: 'Administrator workspace',
    heading: 'Run the hospital from one clear place.',
    intro:
      'Sign in to oversee operations, teams, patient records, appointments and financial reporting.',
    image: unsplash('photo-1556761175-b413da4baf72', 1800),
    imageSmall: unsplash('photo-1556761175-b413da4baf72', 900),
    imageLarge: unsplash('photo-1556761175-b413da4baf72', 2200),
    imagePosition: 'center',
  },
  doctor: {
    role: 'doctor',
    title: 'Doctor Portal',
    description:
      'Manage your availability, patient appointments, medical history, scanning reports, consultations and emergency cases.',
    buttonLabel: 'Doctor Login',
    idLabel: 'Doctor ID or Email',
    placeholder: 'Enter Doctor ID or email',
    path: '/login/doctor',
    home: '/doctor',
    icon: <FaStethoscope />,
    eyebrow: 'Clinical workspace',
    heading: 'Your clinic, patients and schedule in focus.',
    intro:
      'Sign in to review appointments, update availability, open patient histories and join consultations.',
    image: unsplash('photo-1622253692010-333f2da6031d', 1800),
    imageSmall: unsplash('photo-1622253692010-333f2da6031d', 900),
    imageLarge: unsplash('photo-1622253692010-333f2da6031d', 2200),
    imagePosition: 'center 28%',
  },
  employee: {
    role: 'staff',
    title: 'Employee Portal',
    description:
      'Manage patient registration, appointments, doctor availability, scanning schedules, medical reports and emergency requests.',
    buttonLabel: 'Employee Login',
    idLabel: 'Employee ID or Email',
    placeholder: 'Enter Employee ID or email',
    path: '/login/employee',
    home: '/employee',
    icon: <FaUsers />,
    eyebrow: 'Hospital staff workspace',
    heading: 'Keep every front-desk workflow moving.',
    intro:
      'Sign in to register patients, coordinate scans and appointments, upload reports and raise emergency requests.',
    image: unsplash('photo-1576091160399-112ba8d25d1d', 1800),
    imageSmall: unsplash('photo-1576091160399-112ba8d25d1d', 900),
    imageLarge: unsplash('photo-1576091160399-112ba8d25d1d', 2200),
    imagePosition: 'center 35%',
  },
};

export const PORTAL_CARDS = [LOGIN_PORTALS.admin, LOGIN_PORTALS.doctor, LOGIN_PORTALS.employee];
