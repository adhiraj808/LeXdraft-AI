import { useEffect, useRef, useState } from 'react'
import { Link } from 'react-router-dom'
import toast from 'react-hot-toast'
import { Phone } from 'lucide-react'
import Layout from '../components/Layout'
import ConfirmDialog from '../components/ConfirmDialog'
import { Allowance, EngineSelect, LanguageSelect, VoiceButton } from '../components/WritingOptions'
import { useAllowance, useEngines, useSavedChoice, useVoice } from '../hooks/useWriting'
import { adviceAPI, getErrorMessage } from '../services/api'
import { engineName, formatDateTime } from '../utils/format'
import '../styles/writing.css'
import '../styles/advice.css'

const EXAMPLES = [
  ['Mera cheque bounce ho gaya, ab kya karu?', 'hi-Latn'],
  ['मकान मालिक डिपॉज़िट वापस नहीं कर रहा', 'hi'],
  ['My company has not paid my salary for three months', 'en'],
  ['Police FIR nahi likh rahi', 'hi-Latn'],
]
const ANSWER_LANGUAGES = [['', 'Same as question'], ['en', 'English'], ['hi', 'हिन्दी'], ['hinglish', 'Hinglish']]
const WORDS = {
  en: { steps: 'What to do', laws: 'Law that applies', verify: 'Check with a lawyer before relying on: Section', checked: 'From our checked notes. No AI was used.', draft: 'Make a draft of this' },
  hinglish: { steps: 'Kya karein', laws: 'Kaunsa kanoon lagta hai', verify: 'Bharosa karne se pehle vakil se poochein: Section', checked: 'Hamare jaanche hue notes se. AI use nahi hua.', draft: 'Iska draft banayein' },
  hi: { steps: 'क्या करें', laws: 'कौन सा कानून लागू होता है', verify: 'भरोसा करने से पहले वकील से पूछें: धारा', checked: 'हमारे जाँचे हुए नोट्स से। एआई का उपयोग नहीं हुआ।', draft: 'इसका ड्राफ्ट बनाएँ' },
}
const LANG_TAG = { en: 'en', hi: 'hi', hinglish: 'hi-Latn' }

function Answer({ item, open, onDelete }) {
  const words = WORDS[item.language] || WORDS.en
  return (
    <article className="answer" lang={LANG_TAG[item.language]}>
      <details open={open}>
      <summary><h2>{item.question}</h2><time dateTime={item.created_at}>{formatDateTime(item.created_at)}</time></summary>
      {item.helpline && <p className="helpline"><Phone size={16} aria-hidden="true" />{item.helpline}</p>}
      {item.answer.split(/\n{2,}/).map((text, i) => <p key={i}>{text}</p>)}
      {item.next_steps.length > 0 && (
        <>
          <h3>{words.steps}</h3>
          <ol>{item.next_steps.map((step) => <li key={step}>{step}</li>)}</ol>
        </>
      )}
      {item.applicable_laws.length > 0 && (
        <>
          <h3>{words.laws}</h3>
          <ul>{item.applicable_laws.map((law) => <li key={law}>{law}</li>)}</ul>
        </>
      )}
      {item.to_verify.length > 0 && <p className="verify">{words.verify} {item.to_verify.join(', ')}.</p>}
      <footer>
        <p>{item.disclaimer}</p>
        <p>
          {item.fallback_used ? words.checked : `${engineName(item.written_by)}.`}{' '}
          <Link to={`/cases/aichat?facts=${encodeURIComponent(item.question)}`}>{words.draft}</Link>{' '}
          <button type="button" className="btn-link" onClick={() => onDelete(item)}>Delete</button>
        </p>
      </footer>
      </details>
    </article>
  )
}

export default function AdvicePage() {
  const [question, setQuestion] = useState('')
  const [answers, setAnswers] = useState([])
  const [followUp, setFollowUp] = useState(true)
  const [message, setMessage] = useState('')
  const [asking, setAsking] = useState(false)
  const [loading, setLoading] = useState(true)
  const [ask, setAsk] = useState(null)
  const [language, setLanguage] = useSavedChoice('advice_language', '')
  const { engines, engine, setEngine } = useEngines()
  const { allowance, refresh } = useAllowance('advice')
  const voice = useVoice((words) => setQuestion((q) => (q ? `${q} ${words}` : words)))
  const top = useRef(null)
  const asked = useRef(false) // a follow-up continues a question from this visit, not last week's

  useEffect(() => {
    adviceAPI.history()
      .then(({ data }) => setAnswers(data))
      .catch((err) => toast.error(getErrorMessage(err, 'Earlier questions could not be loaded.')))
      .finally(() => setLoading(false))
  }, [])

  const canFollowUp = asked.current && answers.length > 0
  const submit = async (event) => {
    event?.preventDefault()
    const text = question.trim()
    if (text.length < 5 || asking) return
    voice.stop()
    setAsking(true)
    setMessage('')
    try {
      const { data } = await adviceAPI.ask({
        question: text,
        language: language || null,
        engine: engine || null,
        follow_up_to: canFollowUp && followUp ? answers[0].id : null,
      })
      if (data.type === 'non_legal') {
        setMessage(data.message)
      } else {
        asked.current = true
        setAnswers((list) => [data, ...list])
        setQuestion('')
        requestAnimationFrame(() => top.current?.scrollIntoView({ block: 'start', behavior: 'smooth' }))
      }
    } catch (err) {
      setMessage(getErrorMessage(err))
    } finally {
      setAsking(false)
      refresh()
    }
  }

  const remove = (item) => setAsk({
    title: 'Delete this question?', body: `“${item.question}” and its answer will be deleted.`, action: 'Delete', danger: true,
    run: async () => {
      try {
        await adviceAPI.delete(item.id)
        setAnswers((list) => list.filter((a) => a.id !== item.id))
      } catch (err) {
        toast.error(getErrorMessage(err))
      }
    },
  })
  const removeAll = () => setAsk({
    title: 'Delete all your questions?', body: 'Every question you asked here and its answer will be deleted. This cannot be undone.', action: 'Delete all', danger: true,
    run: async () => {
      try {
        await adviceAPI.clear()
        asked.current = false
        setAnswers([])
      } catch (err) {
        toast.error(getErrorMessage(err))
      }
    },
  })

  return (
    <Layout>
      <div className="advice">
        <header>
          <h1>What is the problem?</h1>
          <p>Ask in English, Hindi or Hinglish. You get the law in plain words and what to do next.</p>
        </header>

        <form className="ask" onSubmit={submit}>
          <textarea
            aria-label="Your question"
            rows={3}
            maxLength={3000}
            placeholder="Kya hua, kab hua, aur kaun shamil hai?"
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            onKeyDown={(e) => { if (e.key === 'Enter' && !e.shiftKey && !e.nativeEvent.isComposing) submit(e) }}
            disabled={asking}
          />
          <div className="ask-row">
            <VoiceButton voice={voice} disabled={asking} />
            <LanguageSelect id="answer-language" label="Answer in" value={language} onChange={setLanguage} options={ANSWER_LANGUAGES} />
            <EngineSelect engines={engines} value={engine} onChange={setEngine} />
            <button className="btn-solid" disabled={asking || question.trim().length < 5}>{asking ? 'Reading the law…' : 'Ask'}</button>
          </div>
          {canFollowUp && (
            <label className="follow">
              <input type="checkbox" checked={followUp} onChange={(e) => setFollowUp(e.target.checked)} />
              This continues my last question
            </label>
          )}
          <p className="ask-note" role="status">{voice.notice || message || <Allowance allowance={allowance} noun="questions" />}</p>
        </form>

        {!loading && answers.length === 0 && (
          <section className="examples" aria-label="Example questions">
            {EXAMPLES.map(([text, lang]) => (
              <button key={text} type="button" lang={lang} onClick={() => setQuestion(text)}>{text}</button>
            ))}
          </section>
        )}

        <div ref={top} className="answers">
          {answers.map((item, i) => <Answer key={item.id} item={item} open={i === 0} onDelete={remove} />)}
        </div>
        {answers.length > 1 && <button type="button" className="btn-link" onClick={removeAll}>Delete all my questions</button>}
      </div>
      <ConfirmDialog ask={ask} onClose={() => setAsk(null)} />
    </Layout>
  )
}
