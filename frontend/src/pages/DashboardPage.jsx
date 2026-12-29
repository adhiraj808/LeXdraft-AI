import { Link } from 'react-router-dom'
import { useAuth } from '../hooks/useAuth'
import { useCaseList } from '../hooks/useCase'
import Layout from '../components/Layout'
import StatusBadge from '../components/StatusBadge'
import CaseTypeBadge from '../components/CaseTypeBadge'
import { Plus, ArrowRight, FolderOpen, CheckCircle, Clock } from 'lucide-react'

function StatCard({ label, value, sub, delay, icon: Icon }) {
  return (
    <div className="stat-card animate-fade-up" style={{ animationDelay: `${delay}s` }}>
      <div className="stat-card-icon-bg">
        <Icon size={80} strokeWidth={1} />
      </div>
      <div className="stat-card-body">
        <div className="stat-card-label">
          <Icon size={12} /> {label}
        </div>
        <div className="stat-card-value">{value}</div>
        {sub && <div className="stat-card-sub">{sub}</div>}
      </div>
    </div>
  )
}

export default function DashboardPage() {
  const { user } = useAuth()
  const { cases, loading } = useCaseList()

  const total = cases.length
  const completed = cases.filter(c => c.status === 'completed').length
  const pending = cases.filter(c => ['pending', 'processing'].includes(c.status)).length

  return (
    <Layout>
      <header className="dash-header animate-fade-up">
        <h1 className="dash-title">
          {user?.full_name || user?.username}
        </h1>
        <p className="dash-subtitle">
          Your court drafts and legal questions, in English, Hindi or Hinglish.
        </p>
      </header>

      <div className="stat-grid">
        <StatCard label="Total Drafts" value={total} sub="Cumulative cases" delay={0.1} icon={FolderOpen} />
        <StatCard label="Completed" value={completed} sub="Ready for export" delay={0.2} icon={CheckCircle} />
        <StatCard label="In Progress" value={pending} sub="Queue / Processing" delay={0.3} icon={Clock} />
      </div>

      <section className="animate-fade-up stagger-4">
        <div className="cta-banner">
          <div className="cta-text">
            <h2 className="cta-text-title">Start a draft</h2>
            <p className="cta-text-body">
              Fill in a form, or just tell the chat what happened. Only the facts you give go into the draft, and anything missing is marked.
            </p>
          </div>
          <Link to="/cases/new" className="btn btn-accent">
            <Plus size={20} /> New Draft
          </Link>
        </div>
        <div className="cta-banner" style={{ marginTop: '1rem' }}>
          <div className="cta-text">
            <h2 className="cta-text-title">Ask a legal question</h2>
            <p className="cta-text-body">
              Cheque bounced, salary not paid, deposit not returned? Ask in your own words and see the law and the next steps.
            </p>
          </div>
          <Link to="/advice" className="btn btn-outline">Legal Advice</Link>
        </div>
      </section>

      <section className="animate-fade-up stagger-4">
        <div className="section-row">
          <h2 className="section-title">Recent Case Activity</h2>
          <Link to="/cases" className="section-link">
            All cases <ArrowRight size={14} />
          </Link>
        </div>

        {loading ? (
          <div className="skeleton-list">
            {[...Array(3)].map((_, i) => (
              <div key={i} className="skeleton-row animate-shimmer" />
            ))}
          </div>
        ) : cases.length === 0 ? (
          <div className="empty-state">
            <FolderOpen size={40} className="empty-icon" />
            <h3 className="empty-title">Your archives are empty</h3>
            <Link to="/cases/new" className="empty-link">Start your first draft today</Link>
          </div>
        ) : (
          <div className="activity-list">
            {cases.slice(0, 5).map((c) => (
              <Link key={c.id} to={`/cases/${c.id}`}>
                <div className="activity-row">
                  <div className={`activity-dot ${c.status === 'completed' ? 'activity-dot--completed' :
                    c.status === 'failed' ? 'activity-dot--failed' :
                      'activity-dot--active'
                    }`} />
                  <div className="activity-info">
                    <h3 className="activity-title truncate">{c.title}</h3>
                    <time className="activity-date">
                      Created {new Date(c.created_at).toLocaleDateString('en-IN', { day: 'numeric', month: 'short', year: 'numeric' })}
                    </time>
                  </div>
                  <div className="activity-badges">
                    {c.case_type && <CaseTypeBadge type={c.case_type} />}
                    <StatusBadge status={c.status} />
                  </div>
                  <ArrowRight size={16} className="empty-icon" style={{ margin: 0 }} />
                </div>
              </Link>
            ))}
          </div>
        )}
      </section>
    </Layout>
  )
}
