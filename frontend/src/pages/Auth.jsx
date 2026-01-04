import { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { useNavigate } from 'react-router-dom';
import { Mail, Lock, User, Building2, ArrowRight, Eye, EyeOff, HardHat } from 'lucide-react';
import { useAuth } from '../context/AuthContext';

export default function Auth() {
  const [isLogin, setIsLogin] = useState(true);
  const [showPassword, setShowPassword] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const { login, register } = useAuth();
  const navigate = useNavigate();

  const [form, setForm] = useState({
    email: '',
    password: '',
    full_name: '',
    company_name: ''
  });

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);

    try {
      if (isLogin) {
        await login(form.email, form.password);
      } else {
        await register(form);
      }
      navigate('/dashboard');
    } catch (err) {
      setError(err.response?.data?.detail || 'An error occurred. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="auth-shell">
      <div className="auth-ambient" />
      <div className="auth-grid" />

      <motion.div
        initial={{ opacity: 0, x: -60 }}
        animate={{ opacity: 1, x: 0 }}
        transition={{ duration: 0.6 }}
        className="auth-left"
      >
        <div className="auth-brand">
          <div className="auth-logo">
            <HardHat size={24} />
          </div>
          <div>
            <h1>FieldOps Command</h1>
            <span>Construction intelligence, live.</span>
          </div>
        </div>

        <h2>
          Keep every crew,
          <span>every machine</span>,
          every site aligned.
        </h2>

        <p>
          FieldOps is a real-time command center for multi-site construction teams.
          Coordinate inspections, asset readiness, and incident response without the noise.
        </p>

        <div className="auth-metrics">
          {[
            { label: 'Active Sites', value: '12' },
            { label: 'Equipment Ready', value: '96%' },
            { label: 'Open Incidents', value: '3' },
          ].map((item) => (
            <div key={item.label} className="metric-card">
              <span>{item.label}</span>
              <strong>{item.value}</strong>
            </div>
          ))}
        </div>

        <div className="auth-strap">
          <div className="stripe" />
          <div>
            <strong>Live status sync</strong>
            <span>Shift handoffs, safety audits, and asset status in one place.</span>
          </div>
        </div>
      </motion.div>

      <motion.div
        initial={{ opacity: 0, x: 60 }}
        animate={{ opacity: 1, x: 0 }}
        transition={{ duration: 0.6 }}
        className="auth-right"
      >
        <div className="auth-panel">
          <AnimatePresence mode="wait">
            <motion.div
              key={isLogin ? 'login' : 'register'}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -20 }}
              transition={{ duration: 0.3 }}
            >
              <div className="auth-header">
                <h3>{isLogin ? 'Welcome back' : 'Create your command'}</h3>
                <p>{isLogin ? 'Sign in to resume operations.' : 'Stand up your first site workspace.'}</p>
              </div>

              {error && (
                <div className="auth-error">{error}</div>
              )}

              <form onSubmit={handleSubmit} className="auth-form">
                {!isLogin && (
                  <>
                    <div className="form-field">
                      <label>Full name</label>
                      <div className="input-wrap">
                        <User size={18} />
                        <input
                          type="text"
                          placeholder="Avery Jordan"
                          value={form.full_name}
                          onChange={(e) => setForm({ ...form, full_name: e.target.value })}
                          required
                        />
                      </div>
                    </div>

                    <div className="form-field">
                      <label>Company</label>
                      <div className="input-wrap">
                        <Building2 size={18} />
                        <input
                          type="text"
                          placeholder="FieldOps Group"
                          value={form.company_name}
                          onChange={(e) => setForm({ ...form, company_name: e.target.value })}
                        />
                      </div>
                    </div>
                  </>
                )}

                <div className="form-field">
                  <label>Email</label>
                  <div className="input-wrap">
                    <Mail size={18} />
                    <input
                      type="email"
                      placeholder="you@fieldops.io"
                      value={form.email}
                      onChange={(e) => setForm({ ...form, email: e.target.value })}
                      required
                    />
                  </div>
                </div>

                <div className="form-field">
                  <label>Password</label>
                  <div className="input-wrap">
                    <Lock size={18} />
                    <input
                      type={showPassword ? 'text' : 'password'}
                      placeholder="••••••••"
                      value={form.password}
                      onChange={(e) => setForm({ ...form, password: e.target.value })}
                      required
                    />
                    <button
                      type="button"
                      className="icon-button"
                      onClick={() => setShowPassword(!showPassword)}
                    >
                      {showPassword ? <EyeOff size={16} /> : <Eye size={16} />}
                    </button>
                  </div>
                </div>

                <button type="submit" className="primary-button" disabled={loading}>
                  <span>{loading ? 'Working...' : isLogin ? 'Enter Command' : 'Create Account'}</span>
                  <ArrowRight size={18} />
                </button>
              </form>

              <div className="auth-switch">
                <span>{isLogin ? "New to FieldOps?" : 'Already have access?'}</span>
                <button type="button" onClick={() => setIsLogin(!isLogin)}>
                  {isLogin ? 'Create account' : 'Sign in'}
                </button>
              </div>
            </motion.div>
          </AnimatePresence>
        </div>
      </motion.div>
    </div>
  );
}
