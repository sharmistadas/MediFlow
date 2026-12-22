import { Link } from 'react-router-dom';
import { FaCalendarCheck, FaCheckCircle, FaShieldAlt, FaStethoscope } from 'react-icons/fa';

export default function HeroSection() {
  return (
    <section className="lp-hero" id="home">
      <div className="lp-container lp-hero-grid">
        <div>
          <span className="lp-eyebrow">Healthcare operations, thoughtfully connected</span>
          <h1>Smarter Healthcare Management, Simplified.</h1>
          <p className="lead">
            Manage hospital operations, appointments and patient information through one intelligent healthcare management platform.
          </p>
          <div className="lp-hero-actions">
            <a className="lp-btn lp-btn-primary" href="#features">Explore Features</a>
            <Link className="lp-btn lp-btn-outline" to="/login">Admin Login</Link>
          </div>
          <div className="lp-trust">
            <span><FaCheckCircle /> Centralized records</span>
            <span><FaShieldAlt /> Protected admin area</span>
            <span><FaStethoscope /> AI-assisted enquiries</span>
          </div>
        </div>
        <div className="lp-hero-visual">
          <div className="lp-hero-photo" role="img" aria-label="Modern hospital care team in a bright clinical setting" />
          <div className="lp-visual-card">
            <div className="lp-visual-top">
              <h3>Operations overview</h3>
              <span>Today</span>
            </div>
            <div className="lp-mock-stats">
              <div className="lp-mock-stat"><div className="label">Appointments</div><div className="value">Track</div></div>
              <div className="lp-mock-stat"><div className="label">Care teams</div><div className="value">Organize</div></div>
              <div className="lp-mock-stat"><div className="label">Patient records</div><div className="value">Manage</div></div>
              <div className="lp-mock-stat"><div className="label">Departments</div><div className="value">Connect</div></div>
            </div>
            <div className="lp-mock-chart">
              <div className="lp-visual-top"><h3>Appointment flow</h3><span>Weekly</span></div>
              <div className="lp-bars"><div className="lp-bar" /><div className="lp-bar" /><div className="lp-bar" /><div className="lp-bar" /><div className="lp-bar" /></div>
            </div>
          </div>
          <div className="lp-float one"><div className="ic"><FaCalendarCheck /></div><div><strong>Slot management</strong><span>Conflict-safe scheduling</span></div></div>
          <div className="lp-float two"><div className="ic"><FaStethoscope /></div><div><strong>14 specialties</strong><span>Organized departments</span></div></div>
        </div>
      </div>
    </section>
  );
}
