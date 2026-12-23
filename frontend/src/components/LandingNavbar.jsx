import { useEffect, useState } from 'react';
import { Link, useLocation } from 'react-router-dom';
import { FaArrowRight, FaBars, FaTimes } from 'react-icons/fa';
import BrandLogo from './BrandLogo';

const links = [
  { label: 'Home', to: '/#home' },
  { label: 'About Us', to: '/#about' },
  { label: 'Our Services', to: '/#services' },
  { label: 'Explore Features', to: '/explore-features' },
  { label: 'Contact Us', to: '/#contact' },
];

export default function LandingNavbar() {
  const [open, setOpen] = useState(false);
  const location = useLocation();

  useEffect(() => {
    setOpen(false);
  }, [location.pathname, location.hash]);

  return (
    <header className="lp-nav lp-nav-premium">
      <div className="lp-container lp-nav-inner">
        <BrandLogo onClick={() => setOpen(false)} />

        <ul className={`lp-links${open ? ' open' : ''}`}>
          {links.map((link) => (
            <li key={link.label}>
              <Link
                className={location.pathname === '/explore-features' && link.to === '/explore-features' ? 'active' : ''}
                to={link.to}
                onClick={() => setOpen(false)}
              >
                {link.label}
              </Link>
            </li>
          ))}
        </ul>

        <div className="lp-nav-actions">
          <Link className="lp-btn lp-btn-feature" to="/explore-features" onClick={() => setOpen(false)}>
            Explore Features <FaArrowRight />
          </Link>
          <button
            className="lp-menu"
            aria-label={open ? 'Close menu' : 'Open menu'}
            aria-expanded={open}
            onClick={() => setOpen((value) => !value)}
          >
            {open ? <FaTimes /> : <FaBars />}
          </button>
        </div>
      </div>
    </header>
  );
}
