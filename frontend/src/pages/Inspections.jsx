import { useEffect, useState } from 'react';
import { motion } from 'framer-motion';
import { Plus, ClipboardCheck, CalendarClock, User } from 'lucide-react';
import { useAuth } from '../context/AuthContext';

export default function Inspections() {
  const { api } = useAuth();
  const [inspections, setInspections] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchInspections();
  }, []);

  const fetchInspections = async () => {
    try {
      const res = await api.get('/inspections');
      setInspections(res.data);
    } catch (err) {
      console.error('Failed to fetch inspections:', err);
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
          <h1>Inspections</h1>
          <p>Keep audits on schedule and close out compliance faster.</p>
        </div>
        <div className="header-actions">
          <button className="btn btn-primary">
            <Plus size={18} />
            Schedule Inspection
          </button>
        </div>
      </div>

      <div className="page-container">
        <div className="grid-2">
          {inspections.map((inspection, index) => (
            <motion.div
              key={inspection.id}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: index * 0.05 }}
              className="card inspection-card"
            >
              <div className="inspection-header">
                <div>
                  <h3>{inspection.title}</h3>
                  <div className="inspection-sub">
                    <ClipboardCheck size={14} />
                    {inspection.site_name || '—'}
                  </div>
                </div>
                <span className={`pill pill-${inspection.status}`}>{inspection.status.replace('_', ' ')}</span>
              </div>

              <div className="inspection-meta">
                <div>
                  <span>Inspector</span>
                  <strong><User size={14} /> {inspection.inspector}</strong>
                </div>
                <div>
                  <span>Scheduled</span>
                  <strong><CalendarClock size={14} /> {inspection.scheduled_for ? new Date(inspection.scheduled_for).toLocaleDateString() : 'TBD'}</strong>
                </div>
              </div>

              <p className="inspection-notes">{inspection.notes || 'No notes yet.'}</p>
            </motion.div>
          ))}
        </div>
      </div>
    </div>
  );
}
