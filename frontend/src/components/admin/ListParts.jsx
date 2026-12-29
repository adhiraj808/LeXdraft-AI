import { PAGE_SIZE } from './usePagedList'

export function SearchBox({ list, label }) {
  return (
    <input
      type="search"
      className="field-input search"
      aria-label={label}
      placeholder={label}
      value={list.query}
      onChange={(e) => list.setQuery(e.target.value)}
    />
  )
}

export function Pager({ list, noun }) {
  const { page, setPage, total, items } = list
  if (!total) return null
  const first = page * PAGE_SIZE + 1
  return (
    <div className="pager">
      <span>{first} to {first + items.length - 1} of {total} {noun}</span>
      <button type="button" className="btn-plain" disabled={page === 0} onClick={() => setPage(page - 1)}>Previous</button>
      <button type="button" className="btn-plain" disabled={first + items.length > total} onClick={() => setPage(page + 1)}>Next</button>
    </div>
  )
}

export function ListMessage({ list, empty }) {
  if (list.error) return <p className="admin-message">{list.error} <button type="button" className="btn-link" onClick={list.reload}>Try again</button></p>
  if (list.loading && !list.items.length) return <p className="admin-message">Loading…</p>
  if (!list.items.length) return <p className="admin-message">{list.query ? `Nothing matches “${list.query}”.` : empty}</p>
  return null
}
