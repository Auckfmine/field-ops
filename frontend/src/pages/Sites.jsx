import { useEffect, useState } from 'react';
import { motion } from 'framer-motion';
import { Plus, MapPin, Users, DollarSign } from 'lucide-react';
import { useAuth } from '../context/AuthContext';

const statusLabel = {
  active: 'Active',
  paused: 'Paused',
  closed: 'Closed'
};

export default function Sites() {
  const { api } = useAuth();
  const [sites, setSites] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchSites();
  }, []);

  const fetchSites = async () => {
    try {
      const res = await api.get('/sites');
      setSites(res.data);
    } catch (err) {
      console.error('Failed to fetch sites:', err);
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
          <h1>Sites</h1>
          <p>Track progress, crew coverage, and safety signals per location.</p>
        </div>
        <div className="header-actions">
          <button className="btn btn-primary">
            <Plus size={18} />
            New Site
          </button>
        </div>
      </div>

      <div className="page-container">
        <div className="grid-3">
          {sites.map((site, index) => {
            const progress = site.budget > 0 ? Math.min(100, Math.round((site.spent / site.budget) * 100)) : 0;
            return (
              <motion.div
                key={site.id}
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: index * 0.05 }}
                className="card site-card"
              >
                <div className="site-card-header">
                  <div>
                    <h3>{site.name}</h3>
                    <div className="site-location">
                      <MapPin size={14} />
                      {site.location}
                    </div>
                  </div>
                  <span className={`status-pill status-${site.status}`}>
                    {statusLabel[site.status]}
                  </span>
                </div>

                <div className="site-meta">
                  <div>
                    <span>Supervisor</span>
                    <strong>{site.supervisor}</strong>
                  </div>
                  <div>
                    <span>Safety</span>
                    <strong>{site.safety_score}%</strong>
                  </div>
                </div>

                <div className="site-progress">
                  <div className="progress-label">
                    <span>Budget used</span>
                    <strong>{progress}%</strong>
                  </div>
                  <div className="progress-bar">
                    <span style={{ width: `${progress}%` }} />
                  </div>
                  <div className="progress-meta">
                    <span><DollarSign size={14} /> ${site.spent.toLocaleString()} spent</span>
                    <span><Users size={14} /> {site.crew_size} crew</span>
                  </div>
                </div>

                <div className="site-footer">
                  <div>
                    <span>Equipment</span>
                    <strong>{site.equipment_count}</strong>
                  </div>
                  <div>
                    <span>Open Incidents</span>
                    <strong>{site.open_incidents}</strong>
                  </div>
                </div>
              </motion.div>
            );
          })}
        </div>
      </div>
    </div>
  );
}
