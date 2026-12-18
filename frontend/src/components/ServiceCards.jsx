import {
  FaCalendarAlt, FaCheckDouble, FaComments, FaHospital,
  FaShieldAlt, FaUserMd, FaUsers,
} from 'react-icons/fa';

const services = [
  { icon: <FaUsers />, title: 'Patient Management', text: 'Maintain patient profiles, search records quickly and review visit history in one place.' },
  { icon: <FaUserMd />, title: 'Doctor Management', text: 'Organize doctor profiles, qualifications, departments and availability information.' },
  { icon: <FaCalendarAlt />, title: 'Appointment Booking', text: 'Book and track appointments with conflict-safe slots and clear status updates.' },
  { icon: <FaHospital />, title: 'Department Management', text: 'Keep specialties and department information structured and easy to explore.' },
  { icon: <FaShieldAlt />, title: 'Hospital Administration', text: 'Use a protected admin workspace for day-to-day hospital information tasks.' },
  { icon: <FaComments />, title: 'AI Patient Enquiry Assistant', text: 'Answer general questions from a document-backed knowledge base with source references.' },
];

const features = [
  ['Centralized management', 'Patients, doctors, departments and appointments live in one connected workspace.'],
  ['Easy appointment tracking', 'Filter by date and status, update bookings and keep scheduling clear.'],
  ['Organized information', 'A consistent structure makes everyday administrative work simpler.'],
  ['Secure administrator access', 'JWT-protected routes keep private hospital operations out of public view.'],
  ['AI-powered hospital enquiries', 'General questions are answered from verified knowledge documents, with sources.'],
  ['Responsive user interface', 'A calm, modern experience that adapts to desktop, tablet and mobile.'],
];

export function ServiceCards() {
  return (
    <div className="lp-cards">
      {services.map((service) => (
        <article className="lp-service-card" key={service.title}>
          <div className="lp-service-icon">{service.icon}</div>
          <h3>{service.title}</h3>
          <p>{service.text}</p>
        </article>
      ))}
    </div>
  );
}

export function FeatureList() {
  return (
    <div className="lp-why-list">
      {features.map(([title, text]) => (
        <div className="lp-why-item" key={title}>
          <div className="ic"><FaCheckDouble /></div>
          <div><h4>{title}</h4><p>{text}</p></div>
        </div>
      ))}
    </div>
  );
}
