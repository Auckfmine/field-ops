import { useEffect, useState } from 'react';
import { motion } from 'framer-motion';
import { Plus, Gauge, Calendar, Factory } from 'lucide-react';
import { useAuth } from '../context/AuthContext';

export default function Equipment() {
  const { api } = useAuth();
  const [equipment, setEquipment] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchEquipment();
  }, []);

  const fetchEquipment = async () => {
    try {
      const res = await api.get('/equipment');
      setEquipment(res.data);
    } catch (err) {
      console.error('Failed to fetch equipment:', err);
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
          <h1>Equipment</h1>
          <p>Operational health across heavy assets and shared fleet.</p>
        </div>
        <div className="header-actions">
          <button className="btn btn-primary">
            <Plus size={18} />
            Log Equipment
          </button>
        </div>
      </div>

      <div className="page-container">
        <motion.div
          initial={{ opacity: 0, y: 10 }}
          animate={{ opacity: 1, y: 0 }}
          className="card"
        >
          <div className="table">
            <div className="table-row table-header">
              <span>Asset</span>
              <span>Site</span>
              <span>Status</span>
              <span>Utilization</span>
              <span>Service</span>
            </div>
            {equipment.map((item) => (
              <div key={item.id} className="table-row">
                <div className="table-cell">
                  <div className="table-title">{item.name}</div>
                  <div className="table-sub">{item.category}</div>
                </div>
                <div className="table-cell">
                  <div className="table-sub"><Factory size={14} /> {item.site_name || '—'}</div>
                </div>
                <div className="table-cell">
                  <span className={`pill pill-${item.status}`}>{item.status}</span>
                </div>
                <div className="table-cell">
                  <div className="utilization">
                    <Gauge size={14} />
                    <span>{item.utilization}%</span>
                  </div>
                  <div className="utilization-bar">
                    <span style={{ width: `${item.utilization}%` }} />
                  </div>
                </div>
                <div className="table-cell">
                  <div className="table-sub"><Calendar size={14} /> Next {item.next_service ? new Date(item.next_service).toLocaleDateString() : 'TBD'}</div>
                </div>
              </div>
            ))}
          </div>
        </motion.div>
      </div>
    </div>
  );
}
