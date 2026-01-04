import { NavLink, useLocation } from 'react-router-dom';
import { motion } from 'framer-motion';
import {
  LayoutDashboard,
  Building2,
  Wrench,
  ClipboardCheck,
  AlertTriangle,
  LogOut,
  Moon,
  Sun,
  Layers
} from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import { useTheme } from '../context/ThemeContext';

const navItems = [
  { path: '/dashboard', icon: LayoutDashboard, label: 'Command' },
  { path: '/sites', icon: Building2, label: 'Sites' },
  { path: '/equipment', icon: Wrench, label: 'Equipment' },
  { path: '/inspections', icon: ClipboardCheck, label: 'Inspections' },
  { path: '/incidents', icon: AlertTriangle, label: 'Incidents' },
];

export default function Sidebar() {
  const { user, logout } = useAuth();
  const { theme, toggleTheme } = useTheme();
  const location = useLocation();

  return (
    <aside className="sidebar">
      <div className="sidebar-brand">
        <motion.div
          initial={{ opacity: 0, y: -20 }}
          animate={{ opacity: 1, y: 0 }}
          style={{ display: 'flex', alignItems: 'center', gap: '0.85rem' }}
        >
          <div className="brand-mark">
            <Layers size={22} />
          </div>
          <div>
            <h2 className="brand-title">FieldOps</h2>
            <span className="brand-subtitle">Site Command</span>
          </div>
        </motion.div>
      </div>

      <nav className="sidebar-nav">
        <div className="sidebar-label">Operations</div>
        <div className="nav-stack">
          {navItems.map((item, index) => {
            const isActive = location.pathname === item.path;
            const Icon = item.icon;

            return (
              <motion.div
                key={item.path}
                initial={{ opacity: 0, x: -20 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ delay: index * 0.05 }}
              >
                <NavLink
                  to={item.path}
                  className={isActive ? 'nav-link active' : 'nav-link'}
                >
                  <Icon size={19} />
                  <span>{item.label}</span>
                </NavLink>
              </motion.div>
            );
          })}
        </div>
      </nav>

      <div className="sidebar-controls">
        <button className="ghost-button" onClick={toggleTheme}>
          {theme === 'dark' ? <Sun size={18} /> : <Moon size={18} />}
          <span>{theme === 'dark' ? 'Light Shift' : 'Night Shift'}</span>
        </button>
      </div>

      <div className="user-panel">
        <div className="user-meta">
          <div className="user-avatar">
            {user?.full_name?.charAt(0) || 'U'}
          </div>
          <div className="user-info">
            <div className="user-name">{user?.full_name || 'User'}</div>
            <div className="user-email">{user?.email}</div>
          </div>
        </div>
        <button className="logout-button" onClick={logout}>
          <LogOut size={16} />
          <span>Sign out</span>
        </button>
      </div>
    </aside>
  );
}
