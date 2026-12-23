import { useCallback, useEffect, useState } from 'react';
import { useLocation } from 'react-router-dom';
import { FaArrowRight, FaHospital, FaShieldAlt } from 'react-icons/fa';
import LandingNavbar from '../components/LandingNavbar';
import LandingFooter from '../components/LandingFooter';
import FeatureCard from '../components/FeatureCard';
import FeatureModal from '../components/FeatureModal';
import PortalCard from '../components/PortalCard';
import { HOSPITAL_FEATURES } from '../data/features';
import { PORTAL_CARDS } from '../config/loginPortals';

const heroPhoto = 'photo-1551076805-e1869033e561';
const photoUrl = (width) =>
  `https://images.unsplash.com/${heroPhoto}?auto=format&fit=crop&w=${width}&q=85`;

export default function ExploreFeatures() {
  const { hash } = useLocation();
  const [selectedFeature, setSelectedFeature] = useState(null);

  useEffect(() => {
    if (hash) {
      document.getElementById(hash.replace('#', ''))?.scrollIntoView({ behavior: 'smooth' });
    }
  }, [hash]);

  const closeModal = useCallback(() => setSelectedFeature(null), []);

  const goToPortals = useCallback(() => {
    setSelectedFeature(null);
    document.getElementById('login-portals')?.scrollIntoView({ behavior: 'smooth' });
  }, []);

  return (
    <div className="landing ef-page">
      <LandingNavbar />

      <main>
        <section className="ef-hero">
          <img
            className="ef-hero-photo"
            src={photoUrl(1800)}
            srcSet={`${photoUrl(900)} 900w, ${photoUrl(1800)} 1800w, ${photoUrl(2200)} 2200w`}
            sizes="100vw"
            alt="Hospital doctors, nurses and healthcare professionals working together"
            loading="eager"
          />
          <div className="ef-hero-overlay" aria-hidden="true" />
          <div className="lp-container ef-hero-content">
            <span className="ef-hero-kicker"><FaHospital /> Explore Features</span>
            <h1>Every hospital workflow, one connected workspace.</h1>
            <p>
              Discover the tools MediFlow brings together for patients, doctors, employees
              and administrators — all protected by role-based access.
            </p>
            <div className="ef-hero-actions">
              <a className="lp-btn lp-btn-primary" href="#hospital-features">
                View features <FaArrowRight />
              </a>
              <button type="button" className="lp-btn lp-btn-glass" onClick={goToPortals}>
                Choose a portal <FaArrowRight />
              </button>
            </div>
          </div>
        </section>

        <section className="lp-section ef-features-section" id="hospital-features">
          <div className="lp-container">
            <div className="lp-section-head center">
              <span className="lp-tag">Hospital Management Features</span>
              <h2>Built around the way your hospital works</h2>
              <p>Ten connected capabilities that keep information organized and care teams coordinated.</p>
            </div>
            <div className="ef-feature-grid">
              {HOSPITAL_FEATURES.map((feature) => (
                <FeatureCard key={feature.title} feature={feature} onLearnMore={setSelectedFeature} />
              ))}
            </div>
          </div>
        </section>

        <section className="ef-portals-section" id="login-portals">
          <div className="lp-container">
            <div className="ef-portals-heading">
              <span className="lp-tag">Secure access</span>
              <h2>Welcome to MediFlow – Choose Your Login Portal</h2>
              <p>Access your personalized healthcare workspace securely.</p>
            </div>
            <div className="ef-portal-grid">
              {PORTAL_CARDS.map((portal, index) => (
                <PortalCard key={portal.role} portal={portal} index={index} />
              ))}
            </div>
            <div className="ef-portal-note">
              <FaShieldAlt />
              <span>Each portal is protected by role-based authentication. Unauthorized users cannot access another role’s dashboard.</span>
            </div>
          </div>
        </section>
      </main>

      <LandingFooter />
      <FeatureModal
        feature={selectedFeature}
        onClose={closeModal}
        onGoToPortals={goToPortals}
      />
    </div>
  );
}
