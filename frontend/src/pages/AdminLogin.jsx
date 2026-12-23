import PortalLoginLayout from '../components/PortalLoginLayout';
import { LOGIN_PORTALS } from '../config/loginPortals';

export default function AdminLogin() {
  return <PortalLoginLayout config={LOGIN_PORTALS.admin} />;
}
