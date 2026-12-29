import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import ConfirmDialog from '../components/ConfirmDialog'
import Layout from '../components/Layout'
import StatusBadge from '../components/StatusBadge'
import CaseTypeBadge from '../components/CaseTypeBadge'
import { useCaseList } from '../hooks/useCase'
import { casesAPI } from '../services/api'
import { Plus, Trash2, Search, FileText } from 'lucide-react'
import toast from 'react-hot-toast'

export default function CaseListPage() {
  const { cases, loading, refetch } = useCaseList()
  const [deleting, setDeleting] = useState(null)
  const [search, setSearch] = useState('')
  const [type, setType] = useState('')
  const [ask, setAsk] = useState(null)
  const navigate = useNavigate()

  const remove = async (id) => {
    setDeleting(id)
    try {
      await casesAPI.delete(id)
      toast.success('Case deleted')
      refetch()
    } catch {
      toast.error('Delete failed')
    } finally {
      setDeleting(null)
    }
  }

  const askToRemove = (c, e) => {
    e.stopPropagation()
    setAsk({
      title: 'Delete this case?',
      body: `"${c.title}" and its draft will be deleted. This cannot be undone.`,
      action: 'Delete case',
      danger: true,
      run: () => remove(c.id),
    })
  }

  const types = [...new Set(cases.map(c => c.case_type).filter(Boolean))].sort()
  const words = search.trim().toLowerCase()
  const filteredCases = cases.filter(c =>
    (!type || c.case_type === type) &&
    (c.title.toLowerCase().includes(words) || c.case_type?.toLowerCase().includes(words))
  )

  return (
    <Layout>
      <header className="list-page-header animate-fade-up">
        <div>
          <h1>My cases</h1>
          <p className="list-page-count">
            {cases.length} {cases.length === 1 ? 'draft' : 'drafts'}
          </p>
        </div>
        <Link to="/cases/new" className="btn btn-accent">
          <Plus size={18} /> New draft
        </Link>
      </header>

      <div className="toolbar animate-fade-up stagger-1">
        <div className="search-box">
          <Search className="field-icon" size={18} />
          <input
            type="search"
            aria-label="Search by title or case type"
            placeholder="Search by title or case type"
            className="text-input"
            value={search}
            onChange={e => setSearch(e.target.value)}
          />
        </div>
        <select className="toolbar-btn" aria-label="Case type" value={type} onChange={e => setType(e.target.value)}>
          <option value="">All case types</option>
          {types.map(name => <option key={name} value={name}>{name}</option>)}
        </select>
      </div>

      {loading ? (
        <div className="skeleton-list">
          {[...Array(5)].map((_, i) => (
            <div key={i} className="skeleton-row animate-pulse" style={{ padding: '1.5rem' }}>
              <div className="flex items-center" style={{ gap: '1rem' }}>
                <div style={{ width: '2.5rem', height: '2.5rem', background: 'var(--navy-accent)', borderRadius: '0.5rem' }} />
                <div className="flex-1" style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
                  <div style={{ height: '1rem', background: 'var(--navy-accent)', borderRadius: '0.25rem', width: '33%' }} />
                  <div style={{ height: '0.75rem', background: 'var(--navy-accent)', borderRadius: '0.25rem', width: '25%' }} />
                </div>
              </div>
            </div>
          ))}
        </div>
      ) : filteredCases.length === 0 ? (
        <div className="empty-state empty-state--rounder animate-fade-up">
          <div className="empty-icon-wrap">
            <FileText size={32} className="empty-icon" style={{ margin: 0 }} />
          </div>
          <h2 className="empty-title">{cases.length ? 'No matching drafts' : 'No drafts yet'}</h2>
          <p className="empty-body">
            {cases.length ? 'Nothing matches this search and case type.' : 'Your drafts will be listed here.'}
          </p>
          {cases.length === 0 && (
            <Link to="/cases/new" className="empty-link">
              <Plus size={16} /> Write your first draft
            </Link>
          )}
        </div>
      ) : (
        <div className="case-list animate-fade-up stagger-2">
          {filteredCases.map((c, idx) => (
            <div
              key={c.id}
              onClick={() => navigate(`/cases/${c.id}`)}
              className="case-row animate-fade-up"
              style={{ animationDelay: `${idx * 0.05}s` }}
            >
              <div className="case-row-icon">
                <FileText size={20} />
              </div>

              <div className="case-row-info">
                <h3 className="case-row-title truncate">
                  <Link to={`/cases/${c.id}`} onClick={e => e.stopPropagation()}>{c.title}</Link>
                </h3>
                <div className="case-row-meta">
                  <span>ID: {c.id.slice(0, 8)}</span>
                  <span className="case-row-dot" />
                  <span>{new Date(c.created_at).toLocaleDateString('en-IN', { day: 'numeric', month: 'short', year: 'numeric' })}</span>
                </div>
              </div>

              <div className="case-row-badges">
                {c.case_type && <CaseTypeBadge type={c.case_type} />}
                <StatusBadge status={c.status} />
              </div>

              <div className="case-row-actions">
                <button
                  onClick={(e) => askToRemove(c, e)}
                  disabled={deleting === c.id}
                  className="btn-icon"
                  aria-label={`Delete ${c.title}`}
                  title="Delete case"
                >
                  <Trash2 size={16} />
                </button>
              </div>
            </div>
          ))}
        </div>
      )}
      <ConfirmDialog ask={ask} onClose={() => setAsk(null)} />
    </Layout>
  )
}
