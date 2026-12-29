import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { useAuth } from '../hooks/useAuth'
import { useTheme } from '../hooks/useTheme'
import toast from 'react-hot-toast'
import { getErrorMessage } from '../services/api'
import { Sun, Moon, Scale, User, Lock, ArrowRight, Shield, Award, Zap } from 'lucide-react'
import GoogleSignInButton from '../components/GoogleSignInButton'

export default function LoginPage() {
  const { login } = useAuth()
  const { isDark, toggleTheme } = useTheme()
  const navigate = useNavigate()
  const [form, setForm] = useState({ username: '', password: '' })
  const [loading, setLoading] = useState(false)

  const handleSubmit = async (e) => {
    e.preventDefault()
    setLoading(true)
    const loadToast = toast.loading('Signing in...')
    try {
      await login(form.username, form.password)
      toast.success('Signed in', { id: loadToast })
      navigate('/dashboard')
    } catch (err) {
      toast.error(getErrorMessage(err, 'Could not sign in'), { id: loadToast })
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="auth-page">
      <div className="auth-bg-blob auth-bg-blob--a animate-pulse" />
      <div className="auth-bg-blob auth-bg-blob--b animate-pulse" />

      <div className="auth-container">
        <div className="auth-card">

          <div className="auth-panel-brand">
            <div className="auth-panel-pattern auth-panel-pattern--dots" />
            <div className="auth-panel-glow" />

            <div style={{ position: 'relative', zIndex: 10 }}>
              <div className="auth-brand-row animate-fade-up">
                <div className="auth-brand-badge">
                  <Scale size={28} />
                </div>
                <span className="auth-brand-name">Lex<span className="brand-accent">Draft</span> AI</span>
              </div>

              <h2 className="auth-headline animate-fade-up stagger-1">
                Precision Drafting <br />
                <span className="auth-headline-accent">Simplified.</span>
              </h2>

              <div className="auth-feature-list animate-fade-up stagger-2">
                {[
                  { icon: Shield, title: "Only your facts", text: "Missing names, amounts and dates stay marked in the draft. They are not guessed." },
                  { icon: Zap, title: "Works without internet", text: "A local model or the template writes when the cloud cannot be reached." },
                  { icon: Award, title: "English, Hindi and Hinglish", text: "Type or speak the way you talk, and get a draft in English or Hindi." }
                ].map((item, i) => (
                  <div key={i} className="auth-feature">
                    <div className="auth-feature-icon">
                      <item.icon size={18} />
                    </div>
                    <div>
                      <div className="auth-feature-title">{item.title}</div>
                      <span className="auth-feature-text">{item.text}</span>
                    </div>
                  </div>
                ))}
              </div>
            </div>

            <div className="auth-brand-footer animate-fade-up stagger-3">
              &copy; {new Date().getFullYear()} LexDraft Enterprise Legal Systems
            </div>
          </div>

          <div className="auth-panel-form">
            <button onClick={toggleTheme} className="theme-toggle-floating" aria-label="Toggle theme">
              {isDark ? <Sun size={20} /> : <Moon size={20} />}
            </button>

            <div className="auth-form-wrap">
              <div style={{ marginBottom: '3rem' }}>
                <h3 className="auth-form-title">Sign in</h3>
                <p className="auth-form-subtitle">Open your drafts and legal questions.</p>
              </div>

              <form onSubmit={handleSubmit} className="auth-form">
                <div className="auth-form-group">
                  <label className="auth-label" htmlFor="login-username">Username</label>
                  <div className="auth-input-wrap">
                    <User className="auth-input-icon" size={20} />
                    <input
                      id="login-username"
                      type="text"
                      autoComplete="username"
                      value={form.username}
                      onChange={e => setForm(f => ({ ...f, username: e.target.value }))}
                      className="auth-input"
                      required
                    />
                  </div>
                </div>

                <div className="auth-form-group">
                  <label className="auth-label" htmlFor="login-password">Password</label>
                  <div className="auth-input-wrap">
                    <Lock className="auth-input-icon" size={20} />
                    <input
                      id="login-password"
                      type="password"
                      autoComplete="current-password"
                      value={form.password}
                      onChange={e => setForm(f => ({ ...f, password: e.target.value }))}
                      className="auth-input"
                      required
                    />
                  </div>
                </div>

                <button type="submit" disabled={loading} className="auth-submit">
                  <span>{loading ? 'Signing in...' : 'Sign in'}</span>
                  {!loading && <ArrowRight size={22} />}
                </button>
              </form>

              <GoogleSignInButton />

              <div className="auth-footer">
                <p>
                  No account yet?{' '}
                  <Link to="/register">
                    Create an account
                  </Link>
                </p>
              </div>
            </div>
          </div>

        </div>
      </div>
    </div>
  )
}
