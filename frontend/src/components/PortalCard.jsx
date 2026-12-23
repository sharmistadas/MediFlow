import { Link } from 'react-router-dom';
import { FaArrowRight } from 'react-icons/fa';

export default function PortalCard({ portal, index }) {
  return (
    <article className={`ef-portal-card ef-portal-${portal.role}`}>
      <div className="ef-portal-card-top">
        <span className="ef-portal-icon">{portal.icon}</span>
        <span className="ef-portal-number">0{index + 1}</span>
      </div>
      <h3>{portal.title}</h3>
      <p>{portal.description}</p>
      <Link className="lp-btn lp-btn-primary ef-portal-button" to={portal.path}>
        {portal.buttonLabel} <FaArrowRight />
      </Link>
    </article>
  );
}
