import { useEffect, useState } from 'react';
import { motion } from 'framer-motion';
import {
  AreaChart, Area, PieChart, Pie, Cell,
  XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, BarChart, Bar
} from 'recharts';
import {
  Building2, ShieldCheck, Wrench, AlertTriangle, ArrowUpRight, Radar
} from 'lucide-react';
import { useAuth } from '../context/AuthContext';

const containerVariants = {
  hidden: { opacity: 0 },
  visible: { opacity: 1, transition: { staggerChildren: 0.08 } }
};

const itemVariants = {
  hidden: { opacity: 0, y: 16 },
  visible: { opacity: 1, y: 0 }
};

const statusColors = ['#f97316', '#eab308', '#94a3b8'];

export default function Dashboard() {
  const { api } = useAuth();
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchDashboard();
  }, []);

  const fetchDashboard = async () => {
    try {
      const res = await api.get('/dashboard');
      setStats(res.data);
    } catch (err) {
      console.error('Failed to fetch dashboard:', err);
    } finally {
      setLoading(false);
    }
  };

  const seedData = async () => {
    try {
      await api.post('/seed');
      fetchDashboard();
    } catch (err) {
      console.error('Failed to seed data:', err);
    }
  };

  if (loading) {
    return (
      <div className="loader" style={{ height: '60vh' }}>
        <div className="spinner" />
      </div>
    );
  }

  const statCards = [
    {
      icon: Building2,
      label: 'Active Sites',
      value: stats?.active_sites || 0,
      meta: `${stats?.total_sites || 0} total`,
      color: 'ember'
    },
    {
      icon: Wrench,
      label: 'Equipment Ready',
      value: stats?.equipment_operational || 0,
      meta: `${stats?.equipment_maintenance || 0} in maintenance`,
      color: 'steel'
    },
    {
      icon: ShieldCheck,
      label: 'Safety Score',
      value: `${stats?.avg_safety_score || 0}%`,
      meta: 'Rolling 30 days',
      color: 'mint'
    },
    {
      icon: AlertTriangle,
      label: 'Open Incidents',
      value: stats?.open_incidents || 0,
      meta: 'Needs review',
      color: 'hazard'
    }
  ];

  return (
    <div>
      <div className="header">
        <div className="header-title">
          <h1>Command Overview</h1>
          <p>Live pulse of crews, equipment, and safety across all sites.</p>
        </div>
        <div className="header-actions">
          {(!stats?.total_sites || stats.total_sites === 0) && (
            <button className="btn btn-secondary" onClick={seedData}>
              <Radar size={18} />
              Load Demo Data
            </button>
          )}
          <button className="btn btn-primary">
            <ArrowUpRight size={18} />
            Daily Brief
          </button>
        </div>
      </div>

      <div className="page-container">
        <motion.div variants={containerVariants} initial="hidden" animate="visible">
          <div className="stats-grid">
            {statCards.map((stat) => {
              const Icon = stat.icon;
              return (
                <motion.div key={stat.label} variants={itemVariants} className="card stat-card">
                  <div className={`stat-icon ${stat.color}`}>
                    <Icon size={22} />
                  </div>
                  <div className="stat-value">{stat.value}</div>
                  <div className="stat-label">{stat.label}</div>
                  <div className="stat-change">{stat.meta}</div>
                </motion.div>
              );
            })}
          </div>

          <div className="grid-2">
            <motion.div variants={itemVariants} className="card">
              <div className="card-header">
                <h3 className="card-title">Incident Trend</h3>
                <span className="badge badge-warning">6-month window</span>
              </div>
              <div style={{ height: 240 }}>
                <ResponsiveContainer width="100%" height="100%">
                  <AreaChart data={stats?.incident_trend || []}>
                    <defs>
                      <linearGradient id="incidentGradient" x1="0" y1="0" x2="0" y2="1">
                        <stop offset="0%" stopColor="#f97316" stopOpacity={0.35} />
                        <stop offset="100%" stopColor="#f97316" stopOpacity={0} />
                      </linearGradient>
                    </defs>
                    <CartesianGrid strokeDasharray="3 3" stroke="var(--border-subtle)" />
                    <XAxis dataKey="month" axisLine={false} tickLine={false} tick={{ fill: 'var(--text-muted)', fontSize: 12 }} />
                    <YAxis axisLine={false} tickLine={false} tick={{ fill: 'var(--text-muted)', fontSize: 12 }} />
                    <Tooltip
                      contentStyle={{
                        background: 'var(--bg-secondary)',
                        border: '1px solid var(--border-light)',
                        borderRadius: 10,
                        boxShadow: 'var(--shadow-md)'
                      }}
                      labelStyle={{ color: 'var(--text-primary)' }}
                    />
                    <Area type="monotone" dataKey="count" stroke="#f97316" strokeWidth={2} fill="url(#incidentGradient)" />
                  </AreaChart>
                </ResponsiveContainer>
              </div>
            </motion.div>

            <motion.div variants={itemVariants} className="card">
              <div className="card-header">
                <h3 className="card-title">Equipment Status</h3>
                <span className="badge badge-neutral">Fleet health</span>
              </div>
              <div className="chart-split">
                <div style={{ height: 200, width: '55%' }}>
                  <ResponsiveContainer width="100%" height="100%">
                    <PieChart>
                      <Pie
                        data={stats?.equipment_status || []}
                        dataKey="value"
                        nameKey="name"
                        innerRadius={50}
                        outerRadius={75}
                        paddingAngle={4}
                      >
                        {(stats?.equipment_status || []).map((entry, index) => (
                          <Cell key={`cell-${entry.name}`} fill={statusColors[index % statusColors.length]} />
                        ))}
                      </Pie>
                      <Tooltip
                        contentStyle={{
                          background: 'var(--bg-secondary)',
                          border: '1px solid var(--border-light)',
                          borderRadius: 10,
                          boxShadow: 'var(--shadow-md)'
                        }}
                      />
                    </PieChart>
                  </ResponsiveContainer>
                </div>
                <div className="legend">
                  {(stats?.equipment_status || []).map((item, index) => (
                    <div key={item.name} className="legend-row">
                      <span className="dot" style={{ background: statusColors[index % statusColors.length] }} />
                      <span>{item.name}</span>
                      <strong>{item.value}</strong>
                    </div>
                  ))}
                </div>
              </div>
            </motion.div>
          </div>

          <div className="grid-2">
            <motion.div variants={itemVariants} className="card">
              <div className="card-header">
                <h3 className="card-title">Site Momentum</h3>
                <span className="badge badge-success">Budget vs Spend</span>
              </div>
              <div style={{ height: 240 }}>
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={stats?.site_activity || []}>
                    <CartesianGrid strokeDasharray="3 3" stroke="var(--border-subtle)" />
                    <XAxis dataKey="name" axisLine={false} tickLine={false} tick={{ fill: 'var(--text-muted)', fontSize: 11 }} />
                    <YAxis axisLine={false} tickLine={false} tick={{ fill: 'var(--text-muted)', fontSize: 12 }} />
                    <Tooltip
                      contentStyle={{
                        background: 'var(--bg-secondary)',
                        border: '1px solid var(--border-light)',
                        borderRadius: 10,
                        boxShadow: 'var(--shadow-md)'
                      }}
                    />
                    <Bar dataKey="progress" fill="#14b8a6" radius={[8, 8, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </motion.div>

            <motion.div variants={itemVariants} className="card">
              <div className="card-header">
                <h3 className="card-title">Inspection Queue</h3>
                <span className="badge badge-warning">Next 5</span>
              </div>
              <div className="list-stack">
                {(stats?.inspections_queue || []).map((inspection) => (
                  <div key={`${inspection.title}-${inspection.site}`} className="list-item">
                    <div>
                      <div className="list-title">{inspection.title}</div>
                      <div className="list-sub">{inspection.site}</div>
                    </div>
                    <div className="list-meta">
                      <span className={`pill pill-${inspection.status}`}>
                        {inspection.status.replace('_', ' ')}
                      </span>
                    </div>
                  </div>
                ))}
              </div>
            </motion.div>
          </div>
        </motion.div>
      </div>
    </div>
  );
}
