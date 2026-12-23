import { useEffect } from 'react';
import { FaArrowRight, FaCheckCircle, FaTimes } from 'react-icons/fa';

export default function FeatureModal({ feature, onClose, onGoToPortals }) {
  useEffect(() => {
    if (!feature) return undefined;
    const handleKey = (event) => {
      if (event.key === 'Escape') onClose();
    };
    document.addEventListener('keydown', handleKey);
    document.body.style.overflow = 'hidden';
    return () => {
      document.removeEventListener('keydown', handleKey);
      document.body.style.overflow = '';
    };
  }, [feature, onClose]);

  if (!feature) return null;

  return (
    <div className="ef-modal-backdrop" onMouseDown={onClose}>
      <div
        className="ef-modal"
        role="dialog"
        aria-modal="true"
        aria-labelledby="ef-modal-title"
        onMouseDown={(event) => event.stopPropagation()}
      >
        <button type="button" className="ef-modal-close" onClick={onClose} aria-label="Close feature details">
          <FaTimes />
        </button>
        <div className="ef-modal-icon">{feature.icon}</div>
        <span className="ef-modal-kicker">MediFlow capability</span>
        <h2 id="ef-modal-title">{feature.title}</h2>
        <p>{feature.description}</p>
        <ul className="ef-modal-list">
          {feature.details.map((detail) => (
            <li key={detail}><FaCheckCircle /> <span>{detail}</span></li>
          ))}
        </ul>
        <div className="ef-modal-actions">
          <button type="button" className="lp-btn lp-btn-primary" onClick={onGoToPortals}>
            Choose your portal <FaArrowRight />
          </button>
          <button type="button" className="lp-btn lp-btn-outline" onClick={onClose}>Close</button>
        </div>
      </div>
    </div>
  );
}
