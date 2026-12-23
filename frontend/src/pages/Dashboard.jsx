import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  FaCalendarAlt, FaCalendarCheck, FaCheckCircle, FaClock, FaHospital,
  FaPlus, FaStethoscope, FaTimesCircle, FaUsers,
} from 'react-icons/fa';
import Alert from '../components/Alert';
import Badge from '../components/Badge';
import DataTable from '../components/DataTable';
import Loader from '../components/Loader';
import { errorMessage } from '../services/api';
import { getDashboardStats } from '../services/dashboardService';
import { formatDate } from '../utils/format';

function StatCard({ label, value, icon, tone }) {
  return (
    <div className="col-12 col-sm-6 col-xl-3">
      <div className={`mf-card mf-stat tone-${tone}`}>
        <div>
          <div className="mf-subtitle">{label}</div>
          <div className="mf-stat-value">{value ?? 0}</div>
        </div>
        <div className="mf-stat-icon">{icon}</div>
      </div>
    </div>
  );
}

export default function Dashboard() {
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    getDashboardStats()
      .then(setStats)
      .catch((err) => setError(errorMessage(err)))
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <Loader label="Loading dashboard statistics..." />;

  const cards = [
    ['Total patients', stats?.total_patients, <FaUsers />, 'sage'],
    ['Total doctors', stats?.total_doctors, <FaStethoscope />, 'teal'],
    ['Departments', stats?.total_departments, <FaHospital />, 'forest'],
    ['Appointments', stats?.total_appointments, <FaCalendarAlt />, 'cream'],
    ["Today's appointments", stats?.today_appointments, <FaCalendarAlt />, 'teal'],
    ['Pending', stats?.pending_appointments, <FaClock />, 'cream'],
    ['Confirmed', stats?.confirmed_appointments, <FaCalendarCheck />, 'teal'],
    ['Completed', stats?.completed_appointments, <FaCheckCircle />, 'sage'],
    ['Cancelled', stats?.cancelled_appointments, <FaTimesCircle />, 'forest'],
  ];
  const maxStatus = Math.max(1, ...(stats?.status_breakdown || []).map((row) => row.total));
  const maxDept = Math.max(1, ...(stats?.department_stats || []).map((row) => row.appointments));

  return (
    <>
      <div className="d-flex flex-wrap justify-content-between align-items-center gap-3 mb-4">
        <div>
          <h2 className="mf-page-title">Hospital overview</h2>
          <p className="mf-subtitle mb-0">Statistics calculated directly from SQL queries</p>
        </div>
        <Link to="/appointments/new" className="btn btn-primary"><FaPlus className="me-2" />Book appointment</Link>
      </div>
      <Alert message={error} onClose={() => setError('')} />
      <div className="row g-3 mb-4">
        {cards.map(([label, value, icon, tone]) => (
          <StatCard key={label} label={label} value={value} icon={icon} tone={tone} />
        ))}
      </div>

      <div className="row g-3 mb-3">
        <div className="col-lg-6">
          <div className="mf-card">
            <div className="mf-card-header"><h5 className="fw-bold mb-0">Recent patient registrations</h5><Link to="/patients" className="small">View all</Link></div>
            <DataTable
              keyField="patient_id"
              columns={[
                { key: 'full_name', label: 'Patient' },
                { key: 'city', label: 'City' },
                { key: 'registration_date', label: 'Registered', render: (r) => formatDate(r.registration_date) },
              ]}
              rows={stats?.recent_registrations}
            />
          </div>
        </div>
        <div className="col-lg-6">
          <div className="mf-card">
            <div className="mf-card-header"><h5 className="fw-bold mb-0">Recent appointments</h5><Link to="/appointments" className="small">View all</Link></div>
            <DataTable
              keyField="appointment_id"
              columns={[
                { key: 'patient_name', label: 'Patient' },
                { key: 'appointment_date', label: 'Date', render: (r) => formatDate(r.appointment_date) },
                { key: 'status', label: 'Status', render: (r) => <Badge value={r.status} /> },
              ]}
              rows={stats?.recent_appointments}
            />
          </div>
        </div>
      </div>

      <div className="row g-3">
        <div className="col-lg-5">
          <div className="mf-card">
            <h5 className="fw-bold mb-3">Appointment status chart</h5>
            <div className="d-grid gap-3">
              {(stats?.status_breakdown || []).map((row) => (
                <div key={row.status}>
                  <div className="d-flex justify-content-between small mb-1"><span><Badge value={row.status} /></span><strong>{row.total}</strong></div>
                  <div className="lp-bar-track"><div className="lp-bar-fill" style={{ width: `${(row.total / maxStatus) * 100}%` }} /></div>
                </div>
              ))}
            </div>
          </div>
        </div>
        <div className="col-lg-7">
          <div className="mf-card">
            <div className="mf-card-header"><h5 className="fw-bold mb-0">Department-wise statistics</h5><Link to="/departments" className="small">Manage departments</Link></div>
            <div className="d-grid gap-2">
              {(stats?.department_stats || []).slice(0, 8).map((row) => (
                <div className="d-flex align-items-center gap-3" key={row.department_name}>
                  <span style={{ width: 150, fontSize: '.85rem', color: 'var(--muted)' }}>{row.department_name}</span>
                  <div className="lp-bar-track flex-grow-1"><div className="lp-bar-fill" style={{ width: `${(row.appointments / maxDept) * 100}%` }} /></div>
                  <span className="small fw-semibold" style={{ minWidth: 110, textAlign: 'right' }}>{row.doctors} doctors · {row.appointments} appts</span>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </>
  );
}
