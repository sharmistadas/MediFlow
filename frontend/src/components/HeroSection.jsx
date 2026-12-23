import { Link } from 'react-router-dom';
import { FaArrowRight, FaCalendarCheck, FaCheckCircle, FaShieldAlt, FaStethoscope } from 'react-icons/fa';

const heroPhoto = 'photo-1631217868264-e5b90bb7e133';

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
            <Link className="lp-btn lp-btn-primary" to="/explore-features">
              Explore Features <FaArrowRight />
            </Link>
            <Link className="lp-btn lp-btn-outline" to="/explore-features#login-portals">
              Choose Login Portal
            </Link>
          </div>
          <div className="lp-trust">
            <span><FaCheckCircle /> Centralized records</span>
            <span><FaShieldAlt /> Role-based access</span>
            <span><FaStethoscope /> AI-assisted enquiries</span>
          </div>
        </div>
        <div className="lp-hero-visual">
          <div className="lp-visual-card">
            <div className="lp-hero-photo">
              <img
                src={`https://images.unsplash.com/${heroPhoto}?auto=format&fit=crop&w=1200&q=85`}
                srcSet={`https://images.unsplash.com/${heroPhoto}?auto=format&fit=crop&w=700&q=80 700w, https://images.unsplash.com/${heroPhoto}?auto=format&fit=crop&w=1200&q=85 1200w`}
                sizes="(max-width: 900px) 100vw, 45vw"
                alt="Professional doctor consulting a patient in a modern hospital"
                loading="eager"
              />
            </div>
            <div className="lp-visual-top">
              <h3>Operations overview</h3>
              <span>Today</span>
            </div>
            <div className="lp-mock-stats">
              <div className="lp-mock-stat"><div className="label">Appointments</div><div className="value">48</div></div>
              <div className="lp-mock-stat"><div className="label">Active doctors</div><div className="value">15</div></div>
              <div className="lp-mock-stat"><div className="label">Patients</div><div className="value">30</div></div>
              <div className="lp-mock-stat"><div className="label">Departments</div><div className="value">14</div></div>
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
