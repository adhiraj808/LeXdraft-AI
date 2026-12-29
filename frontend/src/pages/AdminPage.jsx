import { Link, useSearchParams } from 'react-router-dom'
import Layout from '../components/Layout'
import AiSettings from '../components/admin/AiSettings'
import Cases from '../components/admin/Cases'
import Overview from '../components/admin/Overview'
import People from '../components/admin/People'
import '../styles/writing.css'
import '../styles/admin.css'

const VIEWS = {
  overview: ['Overview', Overview],
  users: ['Users', People],
  cases: ['Cases', Cases],
  ai: ['AI settings', AiSettings],
}

export default function AdminPage() {
  const [params] = useSearchParams()
  const current = VIEWS[params.get('view')] ? params.get('view') : 'overview'
  const View = VIEWS[current][1]
  return (
    <Layout>
      <div className="admin">
        <h1>Admin</h1>
        <nav className="admin-nav" aria-label="Admin pages">
          {Object.entries(VIEWS).map(([key, [name]]) => (
            <Link key={key} to={key === 'overview' ? '/admin' : `/admin?view=${key}`} aria-current={key === current ? 'page' : undefined}>{name}</Link>
          ))}
        </nav>
        <View key={current} />
      </div>
    </Layout>
  )
}
