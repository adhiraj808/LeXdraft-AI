import { Icon } from './Icons'
import { Allowance, EngineSelect, LanguageSelect, VoiceButton } from '../WritingOptions'

export function Composer({ message, setMessage, isLoading, onSubmit, voice, writing, allowance }) {
  const textLen = (message || '').trim().length
  const canSend = !isLoading && textLen >= 30

  const submit = (e) => {
    if (e) e.preventDefault()
    if (!canSend) return
    onSubmit(message)
  }

  const onKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      submit()
    }
  }

  return (
    <div className="composer-wrap">
      <form className="composer" onSubmit={submit}>
        <textarea
          aria-label="Describe your case"
          id="lexdraft-query"
          onChange={(e) => setMessage(e.target.value)}
          onKeyDown={onKeyDown}
          placeholder="Who did what, when and where? Add the court and the amount if you know them."
          rows={3}
          value={message}
          disabled={isLoading}
        />
        <div className="composer-hint">
          <span className={textLen >= 30 ? 'composer-hint--ok' : ''}>
            {textLen >= 30 ? (allowance?.used ? <Allowance allowance={allowance} noun="drafts" /> : 'Ready to send') : 'Type at least 30 characters (' + textLen + '/30)'}
          </span>
        </div>
        {voice.notice ? <span className="voice-notice" role="status">{voice.notice}</span> : null}
        <div className="composer-footer">
          <div className="composer-footer-left">
            <VoiceButton voice={voice} disabled={isLoading} />
            <LanguageSelect value={writing.language} onChange={writing.setLanguage} />
            <EngineSelect engines={writing.engines} value={writing.engine} onChange={writing.setEngine} />
          </div>
          <div className="send-group">
            <button
              className="send-button"
              disabled={!canSend}
              aria-label="Send message"
              type="submit"
            >
              <Icon name="Send" size={17} />
            </button>
          </div>
        </div>
      </form>
    </div>
  )
}