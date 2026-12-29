import { useEffect, useRef, useState } from 'react'
import '../styles/writing.css'

/**
 * Asks before something that cannot be undone.
 * `ask` = null (closed) or { title, body, action, danger, run }.
 */
export default function ConfirmDialog({ ask, onClose }) {
  const dialog = useRef(null)
  const [busy, setBusy] = useState(false)

  useEffect(() => {
    if (ask && !dialog.current.open) dialog.current.showModal()
    if (!ask && dialog.current.open) dialog.current.close()
  }, [ask])

  const confirm = async () => {
    setBusy(true)
    try {
      await ask.run()
    } finally {
      setBusy(false)
      onClose()
    }
  }

  return (
    <dialog ref={dialog} className="confirm" onClose={onClose} aria-labelledby="confirm-title">
      {ask && (
        <>
          <h2 id="confirm-title">{ask.title}</h2>
          <p>{ask.body}</p>
          <div className="confirm-actions">
            <button type="button" className="btn-plain" onClick={onClose} disabled={busy}>Cancel</button>
            <button type="button" className={ask.danger ? 'btn-danger' : 'btn-solid'} onClick={confirm} disabled={busy}>
              {busy ? 'Working…' : ask.action}
            </button>
          </div>
        </>
      )}
    </dialog>
  )
}
