import { Outlet } from 'react-router-dom';
import Sidebar from '../components/Sidebar';
import Topbar from '../components/Topbar';

export default function MainLayout() {
  return (
    <div className="mf-app">
      <Sidebar />
      <div className="mf-main">
        <Topbar />
        <main className="mf-content"><Outlet /></main>
      </div>
    </div>
  );
}
