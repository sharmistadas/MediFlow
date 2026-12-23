import PortalLoginLayout from '../components/PortalLoginLayout';
import { LOGIN_PORTALS } from '../config/loginPortals';

export default function EmployeeLogin() {
  return <PortalLoginLayout config={LOGIN_PORTALS.employee} />;
}
