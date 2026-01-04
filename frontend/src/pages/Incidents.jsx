import { useEffect, useState } from 'react';
import { motion } from 'framer-motion';
import { Plus, AlertTriangle, Shield, MapPin } from 'lucide-react';
import { useAuth } from '../context/AuthContext';

export default function Incidents() {
  const { api } = useAuth();
  const [incidents, setIncidents] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchIncidents();
  }, []);

  const fetchIncidents = async () => {
    try {
      const res = await api.get('/incidents');
      setIncidents(res.data);
    } catch (err) {
      console.error('Failed to fetch incidents:', err);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="loader" style={{ height: '60vh' }}>
        <div className="spinner" />
      </div>
    );
  }

  return (
    <div>
      <div className="header">
        <div className="header-title">
          <h1>Incidents</h1>
          <p>Resolve escalations fast and keep risk visible.</p>
        </div>
        <div className="header-actions">
          <button className="btn btn-primary">
            <Plus size={18} />
            Log Incident
          </button>
        </div>
      </div>

      <div className="page-container">
        <div className="incident-stack">
          {incidents.map((incident, index) => (
            <motion.div
              key={incident.id}
              initial={{ opacity: 0, y: 16 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: index * 0.04 }}
              className="card incident-card"
            >
              <div className="incident-header">
                <div className="incident-title">
                  <AlertTriangle size={18} />
                  <div>
                    <h3>{incident.title}</h3>
                    <span><MapPin size={14} /> {incident.site_name || '—'}</span>
                  </div>
                </div>
                <div className="incident-tags">
                  <span className={`pill pill-${incident.severity}`}>{incident.severity}</span>
                  <span className={`pill pill-${incident.status}`}>{incident.status.replace('_', ' ')}</span>
                </div>
              </div>
              <p>{incident.summary || 'No summary provided.'}</p>
              <div className="incident-footer">
                <div>
                  <Shield size={14} />
                  Reported {new Date(incident.reported_at).toLocaleDateString()}
                </div>
                <span>{incident.resolved_at ? `Resolved ${new Date(incident.resolved_at).toLocaleDateString()}` : 'Open'}</span>
              </div>
            </motion.div>
          ))}
        </div>
      </div>
    </div>
  );
}
