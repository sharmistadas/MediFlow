import { Link } from 'react-router-dom';
import { FaLeaf } from 'react-icons/fa';

export default function LandingFooter() {
  return (
    <footer className="lp-footer">
      <div className="lp-container">
        <div className="lp-footer-grid">
          <div>
            <Link className="lp-brand" to="/">
              <span className="lp-brand-mark"><FaLeaf /></span> MediFlow
            </Link>
            <p>A thoughtfully designed healthcare management platform for hospital information, appointments and general AI-assisted enquiries.</p>
          </div>
          <div>
            <h4>Navigation</h4>
            <ul>
              <li><a href="#home">Home</a></li>
              <li><a href="#about">About</a></li>
              <li><a href="#services">Services</a></li>
              <li><a href="#contact">Contact</a></li>
              <li><Link to="/login">Admin Login</Link></li>
            </ul>
          </div>
          <div>
            <h4>Features</h4>
            <ul>
              <li><a href="#features">Centralized management</a></li>
              <li><a href="#features">Appointment tracking</a></li>
              <li><a href="#ai-assistant">AI enquiry assistant</a></li>
              <li><a href="#how-it-works">How it works</a></li>
            </ul>
          </div>
          <div>
            <h4>Policies &amp; reference</h4>
            <ul>
              <li><a href="#privacy">Privacy policy</a></li>
              <li><a href="#terms">Terms and conditions</a></li>
              <li><a href="https://www.apollohospitals.com/hospitals/apollo-hospitals-bhubaneswar" target="_blank" rel="noreferrer">Hospital website</a></li>
            </ul>
          </div>
        </div>
        <div id="privacy" className="lp-notice mb-3">
          MediFlow is an independent educational project and is not officially affiliated with Apollo Hospitals.
          Patient, doctor and appointment records are synthetic fictional data. The platform does not provide medical diagnosis,
          prescriptions or treatment recommendations.
        </div>
        <div id="terms" className="lp-notice">
          Use of this demonstration is for educational purposes only. Hospital information shown here is public reference
          information; always verify care decisions, availability and requirements directly with the hospital.
        </div>
        <div className="lp-footer-bottom">
          <span>© {new Date().getFullYear()} MediFlow. Built for healthcare management learning.</span>
          <span>SQL-only • FastAPI • React</span>
        </div>
      </div>
    </footer>
  );
}
