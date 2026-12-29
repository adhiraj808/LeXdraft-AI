import { useState } from 'react'
import toast from 'react-hot-toast'
import { adminAPI, getErrorMessage } from '../../services/api'
import { useAuth } from '../../hooks/useAuth'
import { formatDate, plural } from '../../utils/format'
import ConfirmDialog from '../ConfirmDialog'
import { ListMessage, Pager, SearchBox } from './ListParts'
import usePagedList from './usePagedList'

export default function People() {
  const { user: me } = useAuth()
  const list = usePagedList(adminAPI.users)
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

  const actions = (u) => {
    const name = u.full_name || u.username
    const admin = u.role === 'admin'
    return {
      role: {
        label: admin ? 'Remove admin rights' : 'Make admin',
        title: admin ? `Remove admin rights from ${name}?` : `Make ${name} an admin?`,
        body: admin ? 'They will no longer be able to open this panel.' : 'They will be able to see every user and case and change the AI settings.',
        action: admin ? 'Remove rights' : 'Make admin',
        run: run(() => adminAPI.setRole(u.id, admin ? 'user' : 'admin'), admin ? 'Admin rights removed' : `${name} is now an admin`),
      },
      block: u.is_active ? {
        label: 'Block', title: `Block ${name}?`, body: 'They cannot sign in until you unblock them. Their cases are kept.',
        action: 'Block', danger: true, run: run(() => adminAPI.blockUser(u.id), `${name} is blocked`),
      } : {
        label: 'Unblock', title: `Unblock ${name}?`, body: 'They can sign in again.',
        action: 'Unblock', run: run(() => adminAPI.unblockUser(u.id), `${name} can sign in again`),
      },
      data: {
        label: 'Delete data', title: `Delete all data of ${name}?`,
        body: `${plural(u.case_count, 'case')} with drafts, and every legal question they asked, will be deleted. The account stays. This cannot be undone.`,
        action: 'Delete data', danger: true, run: run(() => adminAPI.deleteUserData(u.id), 'Data deleted'),
      },
      remove: {
        label: 'Delete account', title: `Delete the account of ${name}?`,
        body: `The account ${u.email}, ${plural(u.case_count, 'case')} and every legal question will be deleted. This cannot be undone.`,
        action: 'Delete account', danger: true, run: run(() => adminAPI.deleteUser(u.id), 'Account deleted'),
      },
    }
  }

  return (
    <section aria-label="Users">
      <div className="filters"><SearchBox list={list} label="Search by name or email" /></div>
      <ListMessage list={list} empty="No users yet." />
      {list.items.length > 0 && (
        <div className={`table-scroll${list.loading ? ' is-refreshing' : ''}`}>
          <table className="admin-table is-list">
            <thead><tr><th scope="col">User</th><th scope="col">Role</th><th scope="col">Cases</th><th scope="col">Joined</th><th scope="col"><span className="sr-only">Actions</span></th></tr></thead>
            <tbody>
              {list.items.map((u) => {
                const choices = actions(u)
                return (
                  <tr key={u.id}>
                    <th scope="row"><span className="primary">{u.full_name || u.username}</span><span className="quiet">{u.email}</span></th>
                    <td data-label="Role">{u.role === 'admin' ? 'Admin' : 'User'}{!u.is_active && <span className="tag is-critical">Blocked</span>}</td>
                    <td data-label="Cases" className="num">{u.case_count}</td>
                    <td data-label="Joined">{formatDate(u.created_at)}</td>
                    <td className="row-actions">
                      {u.id === me?.id ? <span className="quiet">You</span> : (
                        <>
                          <button type="button" className="btn-plain" onClick={() => setAsk(choices.block)}>{choices.block.label}</button>
                          <select
                            aria-label={`More actions for ${u.email}`}
                            className="field-input"
                            value=""
                            onChange={(e) => setAsk(choices[e.target.value])}
                          >
                            <option value="" disabled>More</option>
                            {['role', 'data', 'remove'].map((key) => <option key={key} value={key}>{choices[key].label}</option>)}
                          </select>
                        </>
                      )}
                    </td>
                  </tr>
                )
              })}
            </tbody>
          </table>
        </div>
      )}
      <Pager list={list} noun="users" />
      <ConfirmDialog ask={ask} onClose={() => setAsk(null)} />
    </section>
  )
}
