import { engineName } from '../utils/format'
import '../styles/writing.css'

const REASONS = {
  chosen: '',
  not_configured: 'No cloud AI is set up on this server.',
  offline: 'The internet was not available.',
  rate_limited: 'The cloud AI had reached its usage limit.',
  error: 'The cloud AI did not answer.',
  rejected: 'The cloud AI kept adding things you never wrote, so its text was not used.',
}

/** Who worded the draft and why, and what the user still has to fill in. */
export default function DraftOrigin({ draft }) {
  const notes = draft?.review_notes || {}
  const source = notes.written_by || draft?.model_used
  if (!source) return null
  const missing = draft.to_complete || []
  const spelling = notes.check_spelling || []
  const [petitioner, respondent] = notes.check_sides || []
  const byTemplate = source === 'template'
  return (
    <section className="origin" aria-label="About this draft">
      <p>
        <strong>
          {byTemplate ? 'Written from the template.' : `Facts and prayer worded by ${engineName(source)}.`}
        </strong>{' '}
        {REASONS[notes.fallback_reason] || ''}{' '}
        {byTemplate
          ? 'Your facts are quoted in your own words.'
          : 'The other sections follow a fixed legal format.'}
        {notes.facts_in_own_words ? ' Reword that paragraph before filing.' : ''}
      </p>
      {(petitioner || respondent) && (
        <p>
          <strong>Check who is on which side.</strong> We took{' '}
          {[petitioner && `${petitioner} as the person filing`, respondent && `${respondent} as the other side`].filter(Boolean).join(' and ')}.
        </p>
      )}
      {spelling.length > 0 && <p>Check the English spelling of: {spelling.join(', ')}.</p>}
      {missing.length > 0 && (
        <>
          <p>Not in your facts, so left open in the draft:</p>
          <ul className="origin-missing">
            {missing.map((item) => <li key={item}>{item}</li>)}
          </ul>
        </>
      )}
    </section>
  )
}
