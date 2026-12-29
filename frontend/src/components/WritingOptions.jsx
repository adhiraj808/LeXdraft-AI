import { Mic } from 'lucide-react'
import '../styles/writing.css'

/** Who writes the text. Lists only engines that are set up on this server. */
export function EngineSelect({ engines, value, onChange, id = 'engine' }) {
  if (!engines.length) return null
  const fallback = engines.find((e) => e.default)
  return (
    <label className="option" htmlFor={id}>
      <span>Written by</span>
      <select id={id} value={value} onChange={(e) => onChange(e.target.value)}>
        <option value="">{fallback ? `${fallback.label} (default)` : 'Default'}</option>
        {engines.filter((e) => !e.default).map((e) => (
          <option key={e.id} value={e.id}>{e.label}</option>
        ))}
      </select>
    </label>
  )
}

export function LanguageSelect({ value, onChange, options, label = 'Draft in', id = 'draft-language' }) {
  const choices = options || [['en', 'English'], ['hi', 'हिन्दी']]
  return (
    <label className="option" htmlFor={id}>
      <span>{label}</span>
      <select id={id} value={value} onChange={(e) => onChange(e.target.value)}>
        {choices.map(([key, name]) => <option key={key} value={key}>{name}</option>)}
      </select>
    </label>
  )
}

export function VoiceButton({ voice, disabled }) {
  return (
    <span className="voice">
      <button
        type="button"
        className={`voice-button${voice.listening ? ' is-listening' : ''}`}
        onClick={voice.toggle}
        disabled={disabled}
        aria-pressed={voice.listening}
      >
        <Mic size={16} aria-hidden="true" />
        {voice.listening ? 'Stop' : 'Speak'}
      </button>
      <select
        aria-label="Language you speak"
        value={voice.language}
        onChange={(e) => voice.setLanguage(e.target.value)}
        disabled={disabled || voice.listening}
      >
        <option value="hi-IN">हिन्दी</option>
        <option value="en-IN">English</option>
      </select>
    </span>
  )
}

/** '3 of 25 drafts used this hour' */
export function Allowance({ allowance, noun }) {
  if (!allowance || !allowance.used) return null
  const left = allowance.limit - allowance.used
  const minutes = Math.max(1, Math.ceil(allowance.resets_in_seconds / 60))
  return (
    <span className={`allowance${left <= 0 ? ' is-empty' : ''}`}>
      {left > 0
        ? `${left} of ${allowance.limit} ${noun} left, resets in ${minutes} min`
        : `No ${noun} left. Try again in ${minutes} min.`}
    </span>
  )
}
