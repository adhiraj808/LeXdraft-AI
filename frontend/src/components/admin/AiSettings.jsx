import { useCallback, useEffect, useState } from 'react'
import toast from 'react-hot-toast'
import { adminAPI, getErrorMessage } from '../../services/api'
import ConfirmDialog from '../ConfirmDialog'

const ABOUT = {
  auto: 'Internet first, then the local model, then the template. Best for most servers.',
  groq: 'Groq first. If it fails, the others take over.',
  hf: 'Hugging Face first. If it fails, the others take over.',
  openai: 'Your own OpenAI-compatible server first. If it fails, the others take over.',
  local: 'Case details never leave this computer. Slower, and the wording is simpler.',
  template: 'No AI at all. Drafts quote the client, advice shows the checked notes.',
}
const PROVIDERS = { groq: 'Groq', hf: 'Hugging Face', openai: 'Custom API' }
const EMPTY = { id: '', label: '', provider: 'groq' }

export default function AiSettings() {
  const [state, setState] = useState(null)
  const [error, setError] = useState('')
  const [saving, setSaving] = useState(false)
  const [tests, setTests] = useState({})
  const [model, setModel] = useState(EMPTY)
  const [ask, setAsk] = useState(null)

  const load = useCallback(async () => {
    try {
      setState((await adminAPI.ai()).data)
      setError('')
    } catch (err) {
      setError(getErrorMessage(err, 'The settings could not be loaded.'))
    }
  }, [])
  useEffect(() => { load() }, [load])

  const save = async (request, done) => {
    setSaving(true)
    try {
      setState((await request()).data)
      toast.success(done)
      return true
    } catch (err) {
      toast.error(getErrorMessage(err))
      return false
    } finally {
      setSaving(false)
    }
  }

  const test = async (id) => {
    setTests((t) => ({ ...t, [id]: { message: 'Testing…' } }))
    try {
      const { data } = await adminAPI.testEngine(id)
      const time = data.ok && data.latency_ms ? ` (${(data.latency_ms / 1000).toFixed(1)} s)` : ''
      setTests((t) => ({ ...t, [id]: { ok: data.ok, message: data.message + time } }))
    } catch (err) {
      setTests((t) => ({ ...t, [id]: { ok: false, message: getErrorMessage(err) } }))
    }
  }

  const addModel = async (event) => {
    event.preventDefault()
    const added = await save(() => adminAPI.addModel({ ...model, id: model.id.trim(), label: model.label.trim() }), 'Model added')
    if (added) setModel(EMPTY)
  }

  if (error) return <p className="admin-message">{error} <button type="button" className="btn-link" onClick={load}>Try again</button></p>
  if (!state) return <p className="admin-message">Loading…</p>
  return (
    <div className="settings">
      <label className="switch">
        <input
          type="checkbox"
          role="switch"
          checked={state.enabled}
          disabled={saving}
          onChange={(e) => save(() => adminAPI.updateAi({ enabled: e.target.checked }), e.target.checked ? 'AI is on' : 'AI is off')}
        />
        <span><b>Use AI</b>Off means every draft and answer comes from the template and the checked notes.</span>
      </label>

      <fieldset disabled={!state.enabled || saving}>
        <legend>Who writes by default</legend>
        <p className="quiet">Applies from the next draft or question. People can pick another engine for a single draft.</p>
        {state.engines.map((e) => {
          const result = tests[e.id]
          return (
            <div className="choice" key={e.id}>
              <label>
                <input type="radio" name="engine" checked={state.engine === e.id} onChange={() => save(() => adminAPI.updateAi({ engine: e.id }), `Default: ${e.label}`)} />
                <span><b>{e.label}</b>{ABOUT[e.id] || `${e.id} at ${PROVIDERS[e.provider]}. If it fails, the others take over.`}</span>
              </label>
              <div className="choice-actions">
                {!['auto', 'template'].includes(e.id) && <button type="button" className="btn-plain" onClick={() => test(e.id)}>Test</button>}
                {!e.built_in && (
                  <button type="button" className="btn-plain" onClick={() => setAsk({
                    title: `Remove ${e.label}?`, body: 'Drafts that used it are kept. If it is the default, Automatic becomes the default.',
                    action: 'Remove', danger: true, run: () => save(() => adminAPI.deleteModel(e.id), 'Model removed'),
                  })}>Remove</button>
                )}
              </div>
              {result && <p className={`test-result${result.ok === false ? ' is-bad' : ''}`} role="status">{result.message}</p>}
            </div>
          )
        })}
      </fieldset>

      <form onSubmit={addModel} className="add-model">
        <h2>Add a cloud model</h2>
        <p className="quiet">For a provider whose API key is already in the server&apos;s .env file.</p>
        <label>Provider
          <select className="field-input" value={model.provider} onChange={(e) => setModel({ ...model, provider: e.target.value })}>
            {Object.entries(PROVIDERS).map(([key, name]) => <option key={key} value={key}>{name}</option>)}
          </select>
        </label>
        <label>Model name at the provider
          <input className="field-input" required maxLength={100} placeholder="openai/gpt-oss-20b" value={model.id} onChange={(e) => setModel({ ...model, id: e.target.value })} />
        </label>
        <label>Name to show
          <input className="field-input" required maxLength={60} placeholder="GPT-OSS 20B" value={model.label} onChange={(e) => setModel({ ...model, label: e.target.value })} />
        </label>
        <button className="btn-solid" disabled={saving}>Add model</button>
      </form>
      <ConfirmDialog ask={ask} onClose={() => setAsk(null)} />
    </div>
  )
}
