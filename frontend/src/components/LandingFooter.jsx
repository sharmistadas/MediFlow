import { Link } from 'react-router-dom';
import BrandLogo from './BrandLogo';

export default function LandingFooter() {
  return (
    <footer className="lp-footer">
      <div className="lp-container">
        <div className="lp-footer-grid">
          <div>
            <BrandLogo />
            <p>A premium healthcare management platform for hospital information, appointments and AI-assisted general enquiries.</p>
          </div>
          <div>
            <h4>Navigation</h4>
            <ul>
              <li><Link to="/#home">Home</Link></li>
              <li><Link to="/#about">About Us</Link></li>
              <li><Link to="/#services">Our Services</Link></li>
              <li><Link to="/explore-features">Explore Features</Link></li>
              <li><Link to="/#contact">Contact Us</Link></li>
            </ul>
          </div>
          <div>
            <h4>Portals</h4>
            <ul>
              <li><Link to="/login/admin">Admin Portal</Link></li>
              <li><Link to="/login/doctor">Doctor Portal</Link></li>
              <li><Link to="/login/employee">Employee Portal</Link></li>
              <li><Link to="/login">Patient Portal</Link></li>
            </ul>
          </div>
          <div>
            <h4>Contact</h4>
            <ul>
              <li><Link to="/#contact">Hospital reference</Link></li>
              <li><a href="https://www.apollohospitals.com/hospitals/apollo-hospitals-bhubaneswar" target="_blank" rel="noreferrer">Official website</a></li>
              <li><Link to="/explore-features#login-portals">Choose a login portal</Link></li>
            </ul>
          </div>
        </div>
        <div className="lp-footer-bottom">
          <span>© {new Date().getFullYear()} MediFlow. All rights reserved.</span>
          <span>Healthcare management, made clear.</span>
        </div>
      </div>
    </footer>
  );
}
