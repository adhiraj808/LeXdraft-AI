import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { useAuth } from '../hooks/useAuth'
import { useTheme } from '../hooks/useTheme'
import toast from 'react-hot-toast'
import { getErrorMessage } from '../services/api'
import { Sun, Moon, Scale, Mail, Lock, User, UserPlus, ArrowRight, CheckCircle2 } from 'lucide-react'
import GoogleSignInButton from '../components/GoogleSignInButton'

export default function RegisterPage() {
  const { register } = useAuth()
  const { isDark, toggleTheme } = useTheme()
  const navigate = useNavigate()
  const [form, setForm] = useState({ email: '', username: '', password: '', full_name: '' })
  const [loading, setLoading] = useState(false)

  const handleSubmit = async (e) => {
    e.preventDefault()
    setLoading(true)
    const loadToast = toast.loading('Creating your account...')
    try {
      await register(form)
      toast.success('Account created. Sign in to continue.', { id: loadToast })
      navigate('/login')
    } catch (err) {
      toast.error(getErrorMessage(err, 'Could not create the account'), { id: loadToast })
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="auth-page">
      <div className="auth-bg-blob auth-bg-blob--a" />

      <div className="auth-container auth-container--register">
        <div className="auth-card">

          <div className="auth-panel-form" style={{ order: 2 }}>
            <button onClick={toggleTheme} className="theme-toggle-floating" style={{ top: '2rem', right: '2rem' }} aria-label="Toggle theme">
              {isDark ? <Sun size={20} /> : <Moon size={20} />}
            </button>

            <div className="auth-form-wrap">
              <div style={{ marginBottom: '2.5rem' }}>
                <h2 className="auth-form-title" style={{ fontSize: '2.25rem' }}>Create an account</h2>
                <p className="auth-form-subtitle">For drafting court papers and asking legal questions.</p>
              </div>

              <form onSubmit={handleSubmit} className="auth-form auth-form--compact">
                <div className="auth-form-grid">
                  <div>
                    <label className="auth-label" htmlFor="reg-name">Full name</label>
                    <div className="auth-input-wrap">
                      <User className="auth-input-icon" size={18} />
                      <input id="reg-name" type="text" autoComplete="name" value={form.full_name} onChange={e => setForm({ ...form, full_name: e.target.value })} className="auth-input auth-input--compact" />
                    </div>
                  </div>

                  <div>
                    <label className="auth-label" htmlFor="reg-email">Email</label>
                    <div className="auth-input-wrap">
                      <Mail className="auth-input-icon" size={18} />
                      <input id="reg-email" type="email" autoComplete="email" value={form.email} onChange={e => setForm({ ...form, email: e.target.value })} className="auth-input auth-input--compact" required />
                    </div>
                  </div>

                  <div>
                    <label className="auth-label" htmlFor="reg-username">Username</label>
                    <div className="auth-input-wrap">
                      <UserPlus className="auth-input-icon" size={18} />
                      <input id="reg-username" type="text" autoComplete="username" value={form.username} onChange={e => setForm({ ...form, username: e.target.value })} className="auth-input auth-input--compact" required />
                    </div>
                  </div>

                  <div>
                    <label className="auth-label" htmlFor="reg-password">Password (at least 8 characters)</label>
                    <div className="auth-input-wrap">
                      <Lock className="auth-input-icon" size={18} />
                      <input id="reg-password" type="password" autoComplete="new-password" minLength={8} value={form.password} onChange={e => setForm({ ...form, password: e.target.value })} className="auth-input auth-input--compact" required />
                    </div>
                  </div>
                </div>

                <div style={{ paddingTop: '1rem' }}>
                  <button type="submit" disabled={loading} className="auth-submit">
                    {loading ? (
                      <div className="spinner" />
                    ) : (
                      <>Create Account <ArrowRight size={22} /></>
                    )}
                  </button>
                </div>
              </form>

              <GoogleSignInButton />

              <div className="auth-footer">
                <p>
                  Already have an account?{' '}
                  <Link to="/login">
                    Sign in
                  </Link>
                </p>
              </div>
            </div>
          </div>

          <div className="auth-panel-brand auth-panel-brand--center" style={{ order: 1 }}>
            <div className="auth-panel-pattern auth-panel-pattern--lines" />

            <div style={{ position: 'relative', zIndex: 10 }}>
              <div className="auth-brand-row">
                <div className="auth-brand-badge" style={{ width: '4rem', height: '4rem', borderRadius: '1rem' }}>
                  <Scale size={32} />
                </div>
                <span className="auth-brand-name">Lex<span className="brand-accent">Draft</span> AI</span>
              </div>

              <h1 className="auth-headline">
                Unlock the <span className="auth-headline-accent">Standard</span> in Legal Automation.
              </h1>

              <div className="auth-feature-list">
                {[
                  "Court drafts from facts told in your own words",
                  "Legal advice in English, Hindi and Hinglish",
                  "Your cases visible only to you and the administrator",
                  "Missing facts are marked, not guessed"
                ].map((text, i) => (
                  <div key={i} className="auth-feature-card">
                    <CheckCircle2 size={24} className="auth-headline-accent" />
                    <span className="auth-feature-card-text">{text}</span>
                  </div>
                ))}
              </div>
            </div>

            <div className="auth-brand-footer" style={{ marginTop: '2rem' }}>
              &copy; {new Date().getFullYear()} LexDraft Enterprise Legal Systems
            </div>
          </div>

        </div>
      </div>
    </div>
  )
}
