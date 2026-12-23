import { FaArrowRight } from 'react-icons/fa';

export default function FeatureCard({ feature, onLearnMore }) {
  return (
    <article className="ef-feature-card">
      <div className="ef-feature-icon">{feature.icon}</div>
      <h3>{feature.title}</h3>
      <p>{feature.description}</p>
      <button type="button" className="ef-learn-more" onClick={() => onLearnMore(feature)}>
        Learn More <FaArrowRight />
      </button>
    </article>
  );
}
