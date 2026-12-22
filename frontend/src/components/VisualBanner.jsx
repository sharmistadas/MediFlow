import { useLocation } from 'react-router-dom';

const scenes = [
  { match: '/patients', title: 'Patient care, thoughtfully organized', image: 'photo-1576091160399-112ba8d25d1d' },
  { match: '/doctors', title: 'Care teams at a glance', image: 'photo-1559839734-2b71ea197ec2' },
  { match: '/departments', title: 'Explore connected specialties', image: 'photo-1519494026892-80bbd2d6fd0d' },
  { match: '/appointments', title: 'Appointments made easier to manage', image: 'photo-1551601651-2a8555f1a136' },
  { match: '/chatbot', title: 'A helpful guide to hospital information', image: 'photo-1584982751601-97dcc096659c' },
  { match: '/documents', title: 'Trusted knowledge for better enquiries', image: 'photo-1576091160550-2173dba999ef' },
  { match: '/profile', title: 'Your workspace and account', image: 'photo-1576091160399-112ba8d25d1d' },
];

export default function VisualBanner() {
  const { pathname } = useLocation();
  const scene = scenes.find(({ match }) => pathname.startsWith(match)) || {
    title: 'A clear view of hospital operations', image: 'photo-1519494026892-80bbd2d6fd0d',
  };
  return (
    <div className="mf-visual-banner" style={{ '--banner-image': `url(https://images.unsplash.com/${scene.image}?auto=format&fit=crop&w=1600&q=78)` }}>
      <span>{scene.title}</span>
    </div>
  );
}
