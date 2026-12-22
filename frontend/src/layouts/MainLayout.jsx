import { Outlet } from 'react-router-dom';
import Sidebar from '../components/Sidebar';
import Topbar from '../components/Topbar';
import VisualBanner from '../components/VisualBanner';

export default function MainLayout() {
  return (
    <div className="mf-app">
      <Sidebar />
      <div className="mf-main">
        <Topbar />
        <main className="mf-content"><VisualBanner /><Outlet /></main>
      </div>
    </div>
  );
}
