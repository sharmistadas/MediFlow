import { FaHospital } from 'react-icons/fa';

export default function Logo({ inverse = false, compact = false }) {
  return (
    <span className={`mf-logo${inverse ? ' inverse' : ''}${compact ? ' compact' : ''}`}>
      <span className="mf-logo-mark" aria-hidden="true"><FaHospital /></span>
      <span className="mf-logo-copy"><strong>MediFlow</strong>{!compact && <small>Intelligent Healthcare Management</small>}</span>
    </span>
  );
}
