import { Link } from 'react-router-dom';
import {
  FaArrowRight, FaCalendarAlt, FaClipboardCheck, FaHospital,
  FaLeaf, FaMapMarkerAlt, FaRobot, FaShieldAlt, FaUserMd, FaUsers,
} from 'react-icons/fa';
import LandingNavbar from '../components/LandingNavbar';
import LandingFooter from '../components/LandingFooter';
import HeroSection from '../components/HeroSection';
import { FeatureList, ServiceCards } from '../components/ServiceCards';

const aboutPoints = [
  ['Centralized patient management', 'Keep patient information together and searchable.'],
  ['Doctor & department management', 'Maintain specialties and care-team information cleanly.'],
  ['Appointment management', 'Plan, filter and update appointments with less effort.'],
  ['Intelligent enquiries', 'Answer general hospital questions with AI assistance.'],
];

const steps = [
  ['Access the platform', 'Open MediFlow and sign in to the protected admin workspace.'],
  ['Manage hospital information', 'Keep patients, doctors and departments organized.'],
  ['Organize appointments', 'Book visits, review schedules and update statuses.'],
  ['Get AI assistance', 'Use the enquiry assistant for general hospital information.'],
];

export default function Landing() {
  return (
    <div className="landing">
      <LandingNavbar />
      <main>
        <HeroSection />

        <section className="lp-section alt" id="about">
          <div className="lp-container lp-about-grid">
            <div>
              <span className="lp-tag">About MediFlow</span>
              <div className="lp-section-head">
                <h2>One Platform. Better Hospital Management.</h2>
                <p>MediFlow brings everyday hospital operations into a single, calm digital workspace. It helps administrators keep information connected, appointments clear and general enquiries easy to answer — without adding unnecessary complexity.</p>
              </div>
              <div className="lp-about-points">
                {aboutPoints.map(([title, text]) => (
                  <div className="lp-point" key={title}>
                    <div className="lp-point-icon"><FaLeaf /></div>
                    <div><h4>{title}</h4><p>{text}</p></div>
                  </div>
                ))}
              </div>
            </div>
            <div className="lp-about-visual">
              <div className="lp-visual-top"><h3>Connected workspace</h3><span>One view</span></div>
              {[
                [<FaUsers />, 'Patient records', 'Searchable and organized'],
                [<FaUserMd />, 'Care teams', 'Linked to specialties'],
                [<FaCalendarAlt />, 'Appointments', 'Track by date and status'],
                [<FaHospital />, 'Departments', '14 organized specialties'],
              ].map(([icon, title, text]) => (
                <div className="row-item" key={title}>
                  <div className="lp-row-left"><div className="ic">{icon}</div><div><strong>{title}</strong><span>{text}</span></div></div>
                  <FaArrowRight />
                </div>
              ))}
            </div>
          </div>
        </section>

        <section className="lp-section" id="services">
          <div className="lp-container">
            <div className="lp-section-head center">
              <span className="lp-tag">Our services</span>
              <h2>Everything your hospital workspace needs</h2>
              <p>Thoughtful tools for the information and workflows that matter most — designed to feel simple from the first screen.</p>
            </div>
            <ServiceCards />
          </div>
        </section>

        <section className="lp-section alt lp-departments" id="departments">
          <div className="lp-container">
            <div className="lp-section-head center"><span className="lp-tag">Departments</span><h2>Care areas, clearly connected</h2><p>Explore specialty information in the MediFlow directory. Listed teams are synthetic demonstration records.</p></div>
            <div className="lp-department-grid">
              {[
                ['Cardiology', 'photo-1579684385127-1ef15d508118'], ['Neurology', 'photo-1559757175-0eb30cd8c063'],
                ['Orthopedics', 'photo-1584515933487-779824d29309'], ['Pediatrics', 'photo-1516627145497-ae6968895b74'],
                ['Emergency care', 'photo-1519494026892-80bbd2d6fd0d'], ['Care teams', 'photo-1559839734-2b71ea197ec2'],
              ].map(([name, photo]) => <article key={name} className="lp-department-card">
                <img loading="lazy" src={`https://images.unsplash.com/${photo}?auto=format&fit=crop&w=700&q=75`} alt={`${name} healthcare`} />
                <h3>{name}</h3>
              </article>)}
            </div>
          </div>
        </section>

        <section className="lp-section cream" id="features">
          <div className="lp-container lp-why-grid">
            <div>
              <span className="lp-tag">Why MediFlow?</span>
              <div className="lp-section-head">
                <h2>Built for clarity, consistency and care</h2>
                <p>A focused healthcare platform that keeps administrative work organized while leaving patient information and private functions protected.</p>
              </div>
              <FeatureList />
            </div>
            <div className="lp-why-panel">
              <h3>A better way to coordinate hospital information.</h3>
              <p>From registrations to appointment status and general enquiries, MediFlow gives administrators a dependable place to work — with a modern interface that stays comfortable to use every day.</p>
              <div className="lp-metric"><strong>30</strong><span>synthetic patient records for realistic testing</span></div>
              <div className="lp-metric"><strong>50</strong><span>fictional appointment scenarios</span></div>
              <div className="lp-metric"><strong>14</strong><span>hospital departments in one directory</span></div>
            </div>
          </div>
        </section>

        <section className="lp-section" id="ai-assistant">
          <div className="lp-container lp-ai-grid">
            <div>
              <span className="lp-tag">AI enquiry assistant</span>
              <div className="lp-section-head">
                <h2>Meet Your Intelligent Healthcare Assistant.</h2>
                <p>Patients and visitors can ask general hospital-related questions about departments, services, appointment procedures and hospital information. Answers come from the knowledge base and include source references.</p>
              </div>
              <p className="mf-subtitle">The assistant never accesses private patient records and does not diagnose, prescribe or recommend treatment. Administrative functions remain available only to authenticated administrators.</p>
              <Link className="lp-btn lp-btn-primary mt-3" to="/login">Explore AI Assistant <FaArrowRight /></Link>
            </div>
            <div className="lp-chat-preview">
              <div className="lp-chat-preview-head">
                <div className="lp-chat-dot"><FaRobot /></div>
                <div><strong>MediFlow Assistant</strong><span>General hospital enquiries · source-backed</span></div>
              </div>
              <div className="lp-msg bot">Hello! Ask me about departments, visiting information or how appointments work.</div>
              <div className="lp-msg user">Which departments are available?</div>
              <div className="lp-msg bot">The directory includes Cardiology, Oncology, Neurology, Nephrology, Pediatrics, Emergency Medicine and more.</div>
              <div className="lp-chat-chips"><span>Location?</span><span>Appointment procedure?</span><span>Facilities?</span></div>
            </div>
          </div>
        </section>

        <section className="lp-section alt" id="how-it-works">
          <div className="lp-container">
            <div className="lp-section-head center">
              <span className="lp-tag">How it works</span>
              <h2>A simple flow from access to assistance</h2>
              <p>Four clear steps keep hospital information moving without unnecessary complexity.</p>
            </div>
            <div className="lp-steps">
              {steps.map(([title, text], index) => (
                <div className="lp-step" key={title}>
                  <div className="lp-step-num">0{index + 1}</div>
                  <h3>{title}</h3>
                  <p>{text}</p>
                </div>
              ))}
            </div>
          </div>
        </section>

        <section className="lp-section" id="contact">
          <div className="lp-container">
            <div className="lp-section-head center">
              <span className="lp-tag">Contact &amp; reference</span>
              <h2>Hospital information you can verify</h2>
              <p>Public reference details only. No phone numbers, email addresses, schedules or fees are invented by this educational project.</p>
            </div>
            <div className="lp-contact-grid">
              <div className="lp-contact-card">
                <div className="lp-contact-item">
                  <div className="ic"><FaHospital /></div>
                  <div><h4>Hospital reference</h4><p>Apollo Hospitals Bhubaneswar</p></div>
                </div>
                <div className="lp-contact-item">
                  <div className="ic"><FaMapMarkerAlt /></div>
                  <div><h4>Location</h4><p>Plot No. 251, Sainik School Road, Unit 15, Gajapati Nagar, Bhubaneswar, Odisha 751005</p></div>
                </div>
                <div className="lp-contact-item">
                  <div className="ic"><FaClipboardCheck /></div>
                  <div><h4>General enquiries</h4><p>Please use the official hospital website for current contact details, availability and visitor requirements.</p></div>
                </div>
                <div className="lp-contact-item">
                  <div className="ic"><FaShieldAlt /></div>
                  <div><h4>Website</h4><a href="https://www.apollohospitals.com/hospitals/apollo-hospitals-bhubaneswar" target="_blank" rel="noreferrer">apollohospitals.com/hospitals/apollo-hospitals-bhubaneswar</a></div>
                </div>
              </div>
              <div className="lp-contact-card">
                <h4 className="mb-3">Platform note</h4>
                <p className="mf-subtitle">MediFlow is an independent educational healthcare-management demonstration. It is not affiliated with Apollo Hospitals. All patients, doctors and appointments in the application are synthetic fictional records created for testing and learning.</p>
                <div className="lp-notice mt-4">For medical advice, emergencies or real appointments, contact the hospital or a qualified clinician directly through verified channels.</div>
                <Link className="lp-btn lp-btn-soft mt-4" to="/login">Go to Admin Login</Link>
              </div>
            </div>
          </div>
        </section>
      </main>
      <LandingFooter />
    </div>
  );
}
