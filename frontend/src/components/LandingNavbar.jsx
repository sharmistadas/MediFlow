import { useState } from 'react';
import { Link } from 'react-router-dom';
import { FaBars, FaLeaf } from 'react-icons/fa';

const links = [
  ['Home', '#home'],
  ['About', '#about'],
  ['Services', '#services'],
  ['Features', '#features'],
  ['AI Assistant', '#ai-assistant'],
  ['Contact', '#contact'],
];

export default function LandingNavbar() {
  const [open, setOpen] = useState(false);
  return (
    <header className="lp-nav">
      <div className="lp-container lp-nav-inner">
        <Link className="lp-brand" to="/" onClick={() => setOpen(false)}>
          <span className="lp-brand-mark"><FaLeaf /></span>
          MediFlow
        </Link>
        <ul className={`lp-links${open ? ' open' : ''}`}>
          {links.map(([label, href]) => (
            <li key={label}><a href={href} onClick={() => setOpen(false)}>{label}</a></li>
          ))}
        </ul>
        <div className="lp-nav-actions">
          <Link className="lp-btn lp-btn-outline d-none d-md-inline-flex" to="/login">Admin Login</Link>
          <Link className="lp-btn lp-btn-primary" to="/login">Admin Login</Link>
          <button className="lp-menu" aria-label="Toggle menu" onClick={() => setOpen((v) => !v)}><FaBars /></button>
        </div>
      </div>
    </header>
  );
}
