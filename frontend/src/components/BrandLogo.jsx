import { Link } from 'react-router-dom';
import { FaHeartbeat } from 'react-icons/fa';

export default function BrandLogo({ light = false, onClick }) {
  return (
    <Link
      className={`lp-brand${light ? ' lp-brand-light' : ''}`}
      to="/"
      onClick={onClick}
      aria-label="MediFlow home"
    >
      <span className="lp-brand-mark"><FaHeartbeat /></span>
      <span>Medi<span className="lp-brand-accent">Flow</span></span>
    </Link>
  );
}
