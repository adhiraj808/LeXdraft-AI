import { useCallback, useEffect, useState } from 'react'
import { AlertTriangle, CheckCircle2, CircleSlash, Cloud, FileText, HardDrive, RefreshCw } from 'lucide-react'
import { adminAPI, getErrorMessage } from '../../services/api'
import { formatDateTime, plural, timeAgo } from '../../utils/format'
import DailyChart from './DailyChart'

const PROVIDERS = { groq: 'Groq', hf: 'Hugging Face', openai: 'Custom API', local: 'the local model' }
const OUTCOMES = [
  ['ok', 'Worked'],
  ['rate_limited', 'Limit reached'],
  ['offline', 'No connection'],
  ['error', 'Error'],
  ['rejected', 'Text not used'],
]
const RULES = { drafts: 'Drafts', advice: 'Legal advice', auth: 'Sign-in attempts', other: 'Everything else' }
const NOW = { ok: 'Working', rate_limited: 'Limit reached', offline: 'No connection', error: 'Last call failed', rejected: 'Last text not used' }

/** Where the next draft goes, in one sentence. */
function headline({ ai, chain }) {
  if (!ai.enabled) return 'AI is switched off. Every draft comes from the template.'
  if (ai.engine === 'template') return 'Drafts come from the template. No AI is used.'
  const online = chain.cloud.filter((c) => c.ready)
  const first = online.find((c) => c.id === ai.engine) || online[0]
  if (ai.engine === 'local' || !first) {
    if (chain.local.ready) return 'The local model writes the drafts.'
    return 'No AI is available, so drafts come from the template.'
  }
  const failing = first.last_call && ['offline', 'error', 'rate_limited'].includes(first.last_call.status)
  if (failing && chain.local.ready) return `${first.name} is not answering. The local model takes over.`
  if (failing) return `${first.name} is not answering. The template takes over.`
  return `${first.name} writes the drafts.`
}

function State({ engine }) {
  if (!engine.ready) return <span className="state"><CircleSlash size={15} aria-hidden="true" />{engine.problem}</span>
  const last = engine.last_call
  if (!last) return <span className="state"><CheckCircle2 size={15} aria-hidden="true" />Ready, not used yet</span>
  const good = last.status === 'ok'
  const Icon = good ? CheckCircle2 : AlertTriangle
  return (
    <span className={`state ${good ? 'is-good' : 'is-warning'}`}>
      <Icon size={15} aria-hidden="true" />{NOW[last.status] || last.status}, {timeAgo(last.at)}
      {good && last.latency_ms ? ` (${(last.latency_ms / 1000).toFixed(1)} s)` : ''}
    </span>
  )
}

export function Meter({ used, limit, label }) {
  const share = limit ? Math.min(1, used / limit) : 0
  const level = share >= 0.9 ? 'is-critical' : share >= 0.7 ? 'is-warning' : ''
  return (
    <div className={`meter ${level}`} role="meter" aria-valuemin={0} aria-valuemax={limit} aria-valuenow={used} aria-label={label}>
      <i style={{ width: `${share * 100}%` }} />
    </div>
  )
}

function Quota({ quota }) {
  if (!quota) return null
  const row = (kind, text) => {
    const q = quota[kind]
    if (!q) return null
    const used = q.limit - q.remaining
    return (
      <div className="quota" key={kind}>
        <span>{text}</span><span>{used.toLocaleString('en-IN')} of {q.limit.toLocaleString('en-IN')} used</span>
        <Meter used={used} limit={q.limit} label={`${text} used`} />
      </div>
    )
  }
  return <>{row('requests', 'Requests')}{row('tokens', 'Tokens')}<p className="quiet">As of {timeAgo(quota.seen_at)}</p></>
}

function Chain({ chain }) {
  const ready = chain.cloud.filter((c) => c.ready)
  const unset = chain.cloud.filter((c) => !c.ready)
  return (
    <ol className="chain">
      <li className="is-cloud">
        <h3><Cloud size={18} aria-hidden="true" />Internet</h3>
        {ready.map((c) => (
          <div key={c.id} className="engine">
            <b>{c.name}</b> <span className="quiet">{c.model}</span>
            <State engine={c} />
            <Quota quota={c.quota} />
          </div>
        ))}
        {unset.length > 0 && <p className="quiet">No key set for {unset.map((c) => c.name).join(', ')}.</p>}
      </li>
      <li className="is-local">
        <h3><HardDrive size={18} aria-hidden="true" />This computer</h3>
        <div className="engine">
          <b>Local model</b> <span className="quiet">{chain.local.model}</span>
          <State engine={chain.local} />
        </div>
        <p className="quiet">Used when there is no internet or the cloud fails.</p>
      </li>
      <li className="is-template">
        <h3><FileText size={18} aria-hidden="true" />Template</h3>
        <div className="engine">
          <b>Fixed legal format</b>
          <span className="state is-good"><CheckCircle2 size={15} aria-hidden="true" />Always works</span>
        </div>
        <p className="quiet">Quotes the client&apos;s own words when no AI can write.</p>
      </li>
    </ol>
  )
}

function Limits({ limits }) {
  const text = (rule) => rule.limit.replace('/', ' per ').replace(/(\d)([a-z])/, '$1 $2')
  return (
    <section className="admin-block" aria-labelledby="limits-title">
      <div className="block-head"><h2 id="limits-title">Rate limits</h2></div>
      <div className="table-scroll">
        <table className="admin-table is-limits">
          <thead>
            <tr><th scope="col">Limit per person</th><th scope="col">Allowed</th><th scope="col">Refused</th><th scope="col">Closest to the limit now</th></tr>
          </thead>
          <tbody>
            {limits.rules.map((rule) => (
              <tr key={rule.id}>
                <th scope="row">{RULES[rule.id]}</th>
                <td>{text(rule)}</td>
                <td className="num" data-label="Refused">{rule.blocked}</td>
                <td>
                  {rule.people.length ? rule.people.map((p) => (
                    <div className="person" key={p.email}>
                      <span>{p.email}</span><span className="num">{p.used} of {p.limit}</span>
                      <Meter used={p.used} limit={p.limit} label={`${p.email}: ${RULES[rule.id]}`} />
                    </div>
                  )) : <span className="quiet">{['drafts', 'advice'].includes(rule.id) ? 'Nobody active' : 'Not tracked per person'}</span>}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      {limits.recent_blocks.length > 0 && (
        <details className="more">
          <summary>Latest refused requests</summary>
          <ul>
            {limits.recent_blocks.map((b, i) => <li key={`${b.at}-${i}`}>{RULES[b.rule]}: {b.who}, {timeAgo(b.at)}</li>)}
          </ul>
        </details>
      )}
      <p className="quiet">Counted since the server started, {formatDateTime(limits.since)}.</p>
    </section>
  )
}

function Calls({ calls }) {
  const providers = Object.keys(calls)
  if (!providers.length) return null
  return (
    <section className="admin-block" aria-labelledby="calls-title">
      <div className="block-head"><h2 id="calls-title">How AI calls ended</h2></div>
      <div className="table-scroll">
        <table className="admin-table is-numeric">
          <thead><tr><th scope="col">Engine</th>{OUTCOMES.map(([key, name]) => <th key={key} scope="col">{name}</th>)}</tr></thead>
          <tbody>
            {providers.map((p) => (
              <tr key={p}>
                <th scope="row">{p === 'local' ? 'Local model' : PROVIDERS[p] || p}</th>
                {OUTCOMES.map(([key]) => <td key={key} className={calls[p][key] ? '' : 'is-zero'}>{calls[p][key] || 0}</td>)}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <p className="quiet">“Text not used” means the AI added a fact the client never wrote, or left one out.</p>
    </section>
  )
}

export default function Overview() {
  const [days, setDays] = useState(14)
  const [data, setData] = useState(null)
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(true)

  const load = useCallback(async () => {
    setLoading(true)
    try {
      setData((await adminAPI.overview(days)).data)
      setError('')
    } catch (err) {
      setError(getErrorMessage(err, 'The overview could not be loaded.'))
    } finally {
      setLoading(false)
    }
  }, [days])

  useEffect(() => {
    load()
    const timer = setInterval(load, 30000)
    return () => clearInterval(timer)
  }, [load])

  if (error && !data) return <p className="admin-message">{error} <button type="button" className="btn-link" onClick={load}>Try again</button></p>
  if (!data) return <p className="admin-message">Loading…</p>
  const { totals } = data
  return (
    <div className={loading ? 'is-refreshing' : ''}>
      <p className="headline">{headline(data)}</p>
      <Chain chain={data.chain} />
      <div className="filters">
        <label className="option" htmlFor="days"><span>Period</span>
          <select id="days" value={days} onChange={(e) => setDays(Number(e.target.value))}>
            <option value={7}>Last 7 days</option><option value={14}>Last 14 days</option><option value={30}>Last 30 days</option>
          </select>
        </label>
        <button type="button" className="btn-plain" onClick={load} disabled={loading}><RefreshCw size={14} aria-hidden="true" />Refresh</button>
        <p className="totals">
          {plural(totals.users, 'user')}{totals.blocked_users ? ` (${totals.blocked_users} blocked)` : ''}, {plural(totals.cases, 'case')}
          {totals.failed_cases ? ` (${totals.failed_cases} failed)` : ''} and {plural(totals.questions, 'legal question')} in all.
        </p>
      </div>
      <DailyChart days={data.daily} />
      <Limits limits={data.limits} />
      <Calls calls={data.calls} />
    </div>
  )
}
