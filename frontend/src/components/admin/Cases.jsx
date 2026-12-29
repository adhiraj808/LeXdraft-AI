import { useState } from 'react'
import toast from 'react-hot-toast'
import { adminAPI, getErrorMessage } from '../../services/api'
import { engineName, formatDateTime } from '../../utils/format'
import ConfirmDialog from '../ConfirmDialog'
import { ListMessage, Pager, SearchBox } from './ListParts'
import usePagedList from './usePagedList'

const STATUS = { completed: 'Draft ready', processing: 'Being written', pending: 'Waiting', failed: 'Failed' }

export default function Cases() {
  const [status, setStatus] = useState('')
  const list = usePagedList(adminAPI.cases, status)
  const [ask, setAsk] = useState(null)

  const run = (request, done) => async () => {
    try {
      await request()
      toast.success(done)
      list.reload()
    } catch (err) {
      toast.error(getErrorMessage(err))
    }
  }

  return (
    <section aria-label="Cases">
      <div className="filters">
        <SearchBox list={list} label="Search by title or email" />
        <label className="option" htmlFor="case-status"><span>Status</span>
          <select id="case-status" value={status} onChange={(e) => setStatus(e.target.value)}>
            <option value="">All</option>
            {Object.entries(STATUS).map(([key, name]) => <option key={key} value={key}>{name}</option>)}
          </select>
        </label>
      </div>
      <ListMessage list={list} empty="No cases yet." />
      {list.items.length > 0 && (
        <div className={`table-scroll${list.loading ? ' is-refreshing' : ''}`}>
          <table className="admin-table is-list">
            <thead><tr><th scope="col">Case</th><th scope="col">Type</th><th scope="col">Status</th><th scope="col">Written by</th><th scope="col">Created</th><th scope="col"><span className="sr-only">Actions</span></th></tr></thead>
            <tbody>
              {list.items.map((c) => {
                const busy = ['pending', 'processing'].includes(c.status)
                return (
                  <tr key={c.id}>
                    <th scope="row"><span className="primary">{c.title}</span><span className="quiet">{c.user_email}</span></th>
                    <td data-label="Type">{c.case_type || 'Not decided yet'}</td>
                    <td data-label="Status"><span className={`tag${c.status === 'failed' ? ' is-critical' : c.status === 'completed' ? ' is-good' : ''}`}>{STATUS[c.status] || c.status}</span></td>
                    <td data-label="Written by">{engineName(c.model_used) || 'No draft'}</td>
                    <td data-label="Created">{formatDateTime(c.created_at)}</td>
                    <td className="row-actions">
                      <button type="button" className="btn-plain" disabled={busy} onClick={() => setAsk({
                        title: 'Write this draft again?', body: `The current draft of “${c.title}” will be replaced, including any changes the user made to its sections.`,
                        action: 'Write again', run: run(() => adminAPI.reprocess(c.id), 'The draft is being written again'),
                      })}>Write again</button>
                      <button type="button" className="btn-plain" onClick={() => setAsk({
                        title: 'Delete this case?', body: `“${c.title}” of ${c.user_email} and its draft will be deleted. This cannot be undone.`,
                        action: 'Delete case', danger: true, run: run(() => adminAPI.deleteCase(c.id), 'Case deleted'),
                      })}>Delete</button>
                    </td>
                  </tr>
                )
              })}
            </tbody>
          </table>
        </div>
      )}
      <Pager list={list} noun="cases" />
      <ConfirmDialog ask={ask} onClose={() => setAsk(null)} />
    </section>
  )
}
