import { useState } from 'react'
import { ChevronDown } from 'lucide-react'
import { engineName } from '../utils/format'
import '../styles/writing.css'

const SECTIONS = [
  ['title_block', 'Title and parties', 'शीर्षक एवं पक्षकार'],
  ['complaint_body', 'Facts of the case', 'प्रकरण के तथ्य'],
  ['prayer', 'Prayer', 'प्रार्थना'],
  ['list_of_witnesses', 'List of witnesses', 'साक्षियों की सूची'],
  ['list_of_documents', 'List of documents', 'दस्तावेजों की सूची'],
  ['affidavit', 'Affidavit', 'शपथ-पत्र'],
  ['evidence_affidavit', 'Evidence by affidavit', 'शपथ-पत्र द्वारा साक्ष्य'],
]

const MARKER = /\[TO BE CONFIRMED: ([^\]]+)\]/g

/** The section's text with every open fact highlighted. */
function withMarkers(text) {
  const parts = []
  let last = 0
  for (const match of text.matchAll(MARKER)) {
    parts.push(text.slice(last, match.index))
    parts.push(<mark key={match.index} className="missing-mark" title="Fill this in before filing">{match[1]}</mark>)
    last = match.index + match[0].length
  }
  parts.push(text.slice(last))
  return parts
}

function DraftPart({ id, title, text, source, language, onRegenerate }) {
  const [editing, setEditing] = useState(false)
  const [note, setNote] = useState('')
  const [busy, setBusy] = useState(false)

  const submit = async (event) => {
    event.preventDefault()
    setBusy(true)
    const applied = await onRegenerate(id, note.trim())
    setBusy(false)
    if (applied) {
      setEditing(false)
      setNote('')
    }
  }

  return (
    <details className="draft-part" open>
      <summary>
        <h3>{title}</h3>
        {source && source !== 'template' && <small>{engineName(source)}</small>}
        <ChevronDown size={16} aria-hidden="true" />
      </summary>
      <pre lang={language}>{text ? withMarkers(text) : 'This section is empty.'}</pre>
      {editing ? (
        <form className="draft-edit" onSubmit={submit}>
          <input
            autoFocus
            className="field-input"
            aria-label={`What to change in ${title}`}
            placeholder="What should change? For example: add interim relief"
            value={note}
            onChange={(e) => setNote(e.target.value)}
          />
          <button className="btn-solid" disabled={busy || !note.trim()}>{busy ? 'Changing…' : 'Change section'}</button>
          <button type="button" className="btn-plain" onClick={() => setEditing(false)}>Cancel</button>
        </form>
      ) : (
        <div className="draft-edit">
          <button type="button" className="btn-plain" onClick={() => setEditing(true)}>Change this section</button>
        </div>
      )}
    </details>
  )
}

export default function DraftViewer({ draft, language = 'en', onRegenerate }) {
  if (!draft) return <p className="origin">There is no draft yet.</p>
  const sources = draft.sections?._section_sources || {}
  return (
    <div className="draft-sections">
      {SECTIONS.map(([id, english, hindi]) => (
        <DraftPart
          key={id}
          id={id}
          title={language === 'hi' ? hindi : english}
          text={draft.sections?.[id]}
          source={sources[id]}
          language={language}
          onRegenerate={onRegenerate}
        />
      ))}
    </div>
  )
}
