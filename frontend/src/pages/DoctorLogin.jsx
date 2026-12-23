import PortalLoginLayout from '../components/PortalLoginLayout';
import { LOGIN_PORTALS } from '../config/loginPortals';

export default function DoctorLogin() {
  return <PortalLoginLayout config={LOGIN_PORTALS.doctor} />;
}
