import { useState } from 'react';
import { Link } from 'react-router-dom';
import { FaArrowUp, FaCalendarAlt, FaComments, FaHospital, FaUserMd, FaUsers } from 'react-icons/fa';
import Logo from './Logo';

export default function LandingFooter() {
  const [policy, setPolicy] = useState('');
  return (
    <footer className="lp-footer">
      <div className="lp-container">
        <div className="lp-footer-grid">
          <div><Link className="lp-brand" to="/"><Logo /></Link><p>Bringing hospital management, patient services and intelligent healthcare assistance together in one platform.</p></div>
          <div><h4>Quick links</h4><ul>
            <li><a href="#home">Home</a></li><li><a href="#about">About Us</a></li><li><a href="#services">Services</a></li>
            <li><a href="#departments">Departments</a></li><li><a href="#features">Features</a></li><li><a href="#contact">Contact</a></li>
          </ul></div>
          <div><h4>Our services</h4><ul>
            <li><a href="#services"><FaUsers /> Patient Management</a></li><li><a href="#services"><FaUserMd /> Doctor Management</a></li>
            <li><a href="#services"><FaCalendarAlt /> Appointment Management</a></li><li><a href="#services"><FaHospital /> Hospital Administration</a></li>
            <li><a href="#ai-assistant"><FaComments /> AI Assistant</a></li>
          </ul></div>
          <div><h4>Contact &amp; reference</h4><p>Apollo Hospitals Bhubaneswar<br />Plot No. 251, Sainik School Road, Unit 15, Gajapati Nagar, Bhubaneswar, Odisha 751005</p>
            <a href="https://www.apollohospitals.com/hospitals/apollo-hospitals-bhubaneswar" target="_blank" rel="noreferrer">Official hospital website</a>
          </div>
        </div>
        <div className="lp-footer-bottom"><span>© {new Date().getFullYear()} MediFlow. All Rights Reserved.</span>
          <span><button type="button" onClick={() => setPolicy('privacy')}>Privacy Policy</button><button type="button" onClick={() => setPolicy('terms')}>Terms &amp; Conditions</button><a className="back-top" href="#home" aria-label="Back to top"><FaArrowUp /></a></span>
        </div>
      </div>
      {policy && <div className="mf-policy-backdrop" role="presentation" onMouseDown={(event) => { if (event.target === event.currentTarget) setPolicy(''); }}>
        <section className="mf-policy-dialog" role="dialog" aria-modal="true" aria-labelledby="policy-title">
          <button type="button" className="mf-policy-close" onClick={() => setPolicy('')} aria-label="Close">×</button>
          <h2 id="policy-title">{policy === 'privacy' ? 'Privacy Policy' : 'Terms & Conditions'}</h2>
          {policy === 'privacy'
            ? <p>MediFlow stores administrator and synthetic demonstration records in its configured SQLite database. Public enquiry conversations may be stored to provide chat history. Chat responses use the hospital knowledge documents; private patient records are not included in public chatbot retrieval.</p>
            : <p>MediFlow is an educational demonstration for hospital information management. Public reference information and synthetic records are provided for demonstration. Confirm real hospital requirements through official channels. Do not use this demonstration for clinical decisions or emergency care.</p>}
        </section>
      </div>}
    </footer>
  );
}
