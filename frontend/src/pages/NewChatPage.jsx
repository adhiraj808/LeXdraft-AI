import { useState, useRef, useEffect } from 'react'
import { useNavigate, useSearchParams } from 'react-router-dom'
import toast from 'react-hot-toast'
import { casesAPI, healthAPI } from '../services/api'
import { useAllowance, useEngines, useSavedChoice, useVoice } from '../hooks/useWriting'
import { engineName } from '../utils/format'
import { Sidebar, SidebarTrigger, SidebarOverlay } from '../components/chat/Sidebar'
import {
  UserMessage,
  AssistantMessage,
  LoadingMessage,
  DateRule,
} from '../components/chat/Conversation'
import { Composer } from '../components/chat/Composer'
import { ContextPanel, ContextToggle } from '../components/chat/ContextPanel'

function now() {
  return new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
}

const SUGGESTIONS = [
  {
    label: 'Cheque Bounce Complaint',
    text: 'Ramesh Kumar supplied building materials worth Rs. 5,00,000 to Suresh Sharma in New Delhi. Suresh issued a cheque which was dishonoured due to funds insufficient. Legal notice sent, no payment in 15 days. Need complaint under Section 138 NI Act. Saket court.',
  },
  {
    label: 'Divorce Petition',
    text: 'Priya wants divorce from Vikram on grounds of cruelty and desertion. Married 10 years, one child. Seeking custody and alimony. Bengaluru family court.',
  },
  {
    label: 'Contract Breach',
    text: 'XYZ Corp failed to deliver goods worth Rs. 50,00,000 to ABC Ltd as per contract dated January 2024 in Mumbai. Seeking damages and specific performance under Section 73 Indian Contract Act.',
  },
]

/** Who wrote it and what is still missing, in one or two sentences. */
function openPoints(draft) {
  const missing = draft.to_complete || []
  const by = draft.model_used === 'template' ? 'Written from the template. ' : 'Written by ' + engineName(draft.model_used) + '. '
  return by + (missing.length
    ? 'You did not mention: ' + missing.join(', ') + '. These are marked in the draft.'
    : 'Open the full draft for all 7 sections and the PDF.')
}

export default function NewChatPage() {
  const navigate = useNavigate()
  const [params] = useSearchParams()
  const [sidebarOpen, setSidebarOpen] = useState(false)
  const [contextOpen, setContextOpen] = useState(false)
  const [messages, setMessages] = useState([])
  const [message, setMessage] = useState(() => params.get('facts') || '') // filled in from the advice page
  const [language, setLanguage] = useSavedChoice('draft_language', 'en')
  const writing = { ...useEngines(), language, setLanguage }
  const { allowance, refresh: refreshAllowance } = useAllowance('drafts')
  const voice = useVoice((words) => setMessage((cur) => (cur ? cur + ' ' : '') + words))
  const [isLoading, setIsLoading] = useState(false)
  const [contextInfo, setContextInfo] = useState({ extracted: [], sources: [], activity: [] })
  const [backendUp, setBackendUp] = useState(null)
  const [pollRound, setPollRound] = useState(0)
  const [recents, setRecents] = useState([])
  const [sessionTitle, setSessionTitle] = useState('New chat')
  const [editingTitle, setEditingTitle] = useState(false)
  const [feedbackById, setFeedbackById] = useState({})
  const pollRef = useRef(null)
  const bottomRef = useRef(null)

  useEffect(() => {
    return () => {
      if (pollRef.current) clearInterval(pollRef.current)
    }
  }, [])

  useEffect(() => {
    if (bottomRef.current) bottomRef.current.scrollIntoView({ behavior: 'smooth' })
  }, [messages, isLoading])

  useEffect(() => {
    let cancelled = false
    healthAPI.check()
      .then(() => { if (!cancelled) setBackendUp(true) })
      .catch(() => { if (!cancelled) setBackendUp(false) })
    return () => { cancelled = true }
  }, [])

  const fetchRecents = async () => {
    try {
      const res = await casesAPI.list(0, 6)
      setRecents(res.data || [])
    } catch (e) { /* silent: sidebar simply shows empty state */ }
  }

  useEffect(() => { fetchRecents() }, [])

  const startNewChat = () => {
    if (pollRef.current) { clearInterval(pollRef.current); pollRef.current = null }
    voice.stop()
    setMessages([])
    setMessage('')
    setIsLoading(false)
    setSessionTitle('New chat')
    setEditingTitle(false)
    setFeedbackById({})
    setContextInfo({ extracted: [], sources: [], activity: [] })
    navigate('/cases/aichat')
  }

  const loadPreviousChat = async (caseId) => {
    if (!caseId || isLoading) return
    if (pollRef.current) { clearInterval(pollRef.current); pollRef.current = null }
    setIsLoading(true)
    try {
      const res = await casesAPI.get(caseId)
      const d = res.data
      const userText = d.case_description || d.title || 'Previous case'
      const assistantText = d.status === 'completed' && d.draft
        ? 'Draft ready: ' + (d.case_type || 'Unknown') + '. Preview below; open the full draft for all 7 sections + PDF.'
        : d.status === 'failed'
          ? 'Draft generation failed for this prompt. Try rephrasing with more detail (parties, dates, amounts).'
          : 'This draft is still ' + d.status + '. It will appear here when ready.'
      const preview = d.draft && d.draft.sections
        ? ((d.draft.sections.complaint_body || d.draft.sections.prayer || '').slice(0, 600) + '...')
        : null
      setMessages([
        { id: Date.now() - 1, role: 'user', content: userText, time: now() },
        {
          id: Date.now(), role: 'assistant', time: now(), caseId: d.id,
          caseType: d.case_type, model: d.draft && d.draft.model_used,
          content: assistantText, preview,
        },
      ])
      const ents = d.extracted_entities || {}
      const chips = []
      const pushChip = (label, vals) => {
        if (vals && vals.length) chips.push({ label, value: vals.slice(0, 3).join(', ') })
      }
      pushChip('PARTIES', [...(ents.persons || []), ...(ents.organizations || [])])
      pushChip('COURT', ents.courts)
      pushChip('STATUTES', ents.statutes)
      pushChip('CASE TYPE', d.case_type ? [d.case_type] : [])
      setContextInfo((cur) => ({
        ...cur, caseTitle: d.title, caseType: d.case_type,
        extracted: chips,
        sources: (ents.statutes || []).slice(0, 4).map((s) => ({ name: s, meta: 'Identified statute', tone: 'policy' })),
      }))
      setSessionTitle(d.title || 'New chat')
      setFeedbackById({})
      pushActivity('Opened previous chat')
    } catch (err) {
      toast.error(describeError(err, 'Could not open that chat.'))
    } finally {
      setIsLoading(false)
    }
    if (typeof window !== 'undefined' && window.innerWidth < 900) setSidebarOpen(false)
  }

  const describeError = (err, fallback) => {
    if (!err.response) return 'Cannot reach backend — check your connection and that the API is running.'
    const detail = err.response.data && err.response.data.detail
    if (Array.isArray(detail)) {
      const first = detail[0]
      const where = first && first.loc ? first.loc.join('.') : 'input'
      return (first && first.msg ? first.msg + ' (' + where + ')' : fallback)
    }
    if (typeof detail === 'string' && detail) return detail
    return (err.response.data && err.response.data.message) || err.message || fallback
  }

  const pushActivity = (text) => {
    setContextInfo((cur) => ({
      ...cur,
      activity: [{ text, time: now() }, ...(cur.activity || [])].slice(0, 6),
    }))
  }

  const handleSubmit = async (promptText) => {
    const text = (promptText || '').trim()
    if (!text || isLoading) return

    const tempId = Date.now()
    setMessages((cur) => [...cur, {
      id: tempId, role: 'user', content: text, time: now(),
    }])
    setMessage('')
    voice.stop()
    setIsLoading(true)
    pushActivity('Prompt submitted')

    let caseId = null
    try {
      const res = await casesAPI.prompt({ prompt: text, language, engine: writing.engine || null })
      
      // Handle non-legal response (200 OK but different structure)
      if (res.data && res.data.type === 'non_legal') {
        setIsLoading(false)
        pushActivity('Non-legal query')
        setMessages((cur) => [...cur, {
          id: Date.now(),
          role: 'assistant',
          time: now(),
          content: res.data.message,
          suggestions: res.data.suggestions,
        }])
        return
      }
      
      caseId = res.data && res.data.id
      if (!caseId) throw new Error('No case id returned')
      pushActivity('Extracting details + drafting')
    } catch (err) {
      const msg = describeError(err, 'Failed to submit prompt. Please try again.')
      toast.error(msg)
      setMessages((cur) => [...cur, {
        id: Date.now(), role: 'assistant', time: now(), content: msg,
      }])
      setIsLoading(false)
      return
    }

    if (pollRef.current) clearInterval(pollRef.current)
    setPollRound(0)
    pollRef.current = setInterval(async () => {
      let d = null
      try {
        const res = await casesAPI.get(caseId)
        d = res.data
        setPollRound((r) => r + 1)
      } catch (err) {
        clearInterval(pollRef.current)
        pollRef.current = null
        setMessages((cur) => [...cur, { id: Date.now(), role: 'assistant', time: now(), content: 'Lost connection while checking draft status. Open My Cases to see the result.' }])
        setIsLoading(false)
        return
      }
      if (d.status === 'completed' || d.status === 'failed') {
        clearInterval(pollRef.current)
        pollRef.current = null
        setIsLoading(false)
        fetchRecents()
        refreshAllowance()
        if (d.status === 'completed' && d.draft) {
          const conf = d.case_type_confidence ? Math.round(d.case_type_confidence * 100) + '% confidence' : ''
          const ents = d.extracted_entities || {}
          const chips = []
          const pushChip = (label, vals) => {
            if (vals && vals.length) chips.push({ label, value: vals.slice(0, 3).join(', ') })
          }
          pushChip('PARTIES', [...(ents.persons || []), ...(ents.organizations || [])])
          pushChip('COURT', ents.courts)
          pushChip('STATUTES', ents.statutes)
          pushChip('DATES', ents.dates)
          pushChip('CASE TYPE', d.case_type ? [d.case_type] : [])
          setContextInfo((cur) => ({
            ...cur,
            caseTitle: d.title,
            caseType: d.case_type,
            confidence: conf,
            extracted: chips,
            sources: (ents.statutes || []).slice(0, 4).map((s) => ({ name: s, meta: 'Identified statute', tone: 'policy' })),
            activity: [{ text: 'Draft written by ' + engineName(d.draft.model_used), time: now() }, ...cur.activity].slice(0, 6),
          }))
          const preview = (d.draft.sections && (d.draft.sections.complaint_body || d.draft.sections.prayer)) || 'Draft generated successfully.'
          const short = preview.length > 600 ? preview.slice(0, 600) + '...' : preview
          setMessages((cur) => [...cur, {
            id: Date.now(), role: 'assistant', time: now(), caseId: d.id,
            caseType: d.case_type, model: d.draft.model_used,
            content: 'Draft ready: ' + (d.case_type || 'Unknown') + (conf ? ' (' + conf + ')' : '') + '. ' + openPoints(d.draft),
            preview: short,
          }])
          toast.success('Draft ready')
        } else {
          setMessages((cur) => [...cur, { id: Date.now(), role: 'assistant', time: now(), content: 'Draft generation failed for this prompt. Try rephrasing with more detail (parties, dates, amounts).' }])
          pushActivity('Draft failed')
        }
      }
    }, 4000)
  }

  // Claude-style empty state: minimal topbar (no plan/upgrade pill, no
  // incognito) + centered hero with the composer inside. The sidebar is
  // intentionally left untouched — only the main panel changes.
  const isEmpty = messages.length === 0

  const topbarMinimal = (
    <header className="chat-topbar chat-topbar--minimal">
      <div className="topbar-left">
        <SidebarTrigger onOpen={() => setSidebarOpen(true)} />
      </div>
      <div className="top-actions">
        <ContextToggle onOpen={() => setContextOpen(true)} />
      </div>
    </header>
  )

  const topbarFull = (
    <header className="chat-topbar">
      <div className="topbar-left">
        <SidebarTrigger onOpen={() => setSidebarOpen(true)} />
        <div className="matter-title">
          {editingTitle ? (
            <input
              autoFocus
              className="session-title-input"
              value={sessionTitle}
              onChange={(e) => setSessionTitle(e.target.value)}
              onBlur={() => setEditingTitle(false)}
              onKeyDown={(e) => {
                if (e.key === 'Enter') {
                  setEditingTitle(false)
                  toast.success('Session renamed')
                }
              }}
              aria-label="Rename this chat"
            />
          ) : (
            <button
              type="button"
              className="session-title-btn"
              onClick={() => setEditingTitle(true)}
              title="Rename this chat"
            >
              <span>{sessionTitle || 'New chat'}</span>
              <span className="session-title-chevron">▾</span>
            </button>
          )}
        </div>
      </div>
      <div className="top-actions">
        <ContextToggle onOpen={() => setContextOpen(true)} />
      </div>
    </header>
  )

  const composer = (
    <Composer
      message={message}
      setMessage={setMessage}
      isLoading={isLoading}
      onSubmit={handleSubmit}
      voice={voice}
      writing={writing}
      allowance={allowance}
    />
  )

  return (
    <div className="chat-page">
      <Sidebar isOpen={sidebarOpen} onClose={() => setSidebarOpen(false)} recents={recents} onNewChat={startNewChat} onSelectRecent={loadPreviousChat} />
      <SidebarOverlay isOpen={sidebarOpen} onClose={() => setSidebarOpen(false)} />

      <main className={'chat-main' + (isEmpty ? ' chat-main--hero' : '')}>
        {isEmpty ? (
          <>
            {topbarMinimal}
            <div className="chat-hero">
              <h1 className="chat-hero-title">
                <span>What happened?</span>
              </h1>
              <p className="chat-hero-sub">Tell it in your own words, in English, Hindi or Hinglish. You get a court draft with only the facts you gave.</p>

              {backendUp === false ? (
                <div className="banner banner--error" role="alert">
                  <div>
                    <div className="banner-title">Backend not reachable</div>
                    <div className="banner-body">
                      The AI service did not answer. Make sure the backend is running
                      and you opened this page via http://localhost:5173
                      — the 127.0.0.1 address also works.
                    </div>
                  </div>
                </div>
              ) : null}

              <div className="chat-hero-composer">{composer}</div>

              <div className="suggested-prompts chat-hero-prompts">
                {SUGGESTIONS.map((s) => (
                  <button key={s.label} className="prompt-chip" type="button" onClick={() => setMessage(s.text)}>
                    {s.label}
                  </button>
                ))}
              </div>
            </div>
            {isLoading ? (
              <div className="chat-hero-loading">
                <LoadingMessage
                  statusText={
                    pollRound < 3
                      ? 'Extracting parties, court and statutes from your prompt…'
                      : pollRound < 10
                        ? 'Choosing the case type and the right format…'
                        : 'Writing the draft. The local model can take a few minutes…'
                  }
                />
              </div>
            ) : null}
          </>
        ) : (
          <>
            {topbarFull}

            <div className="chat-conversation">
              <DateRule>Today</DateRule>

              {backendUp === false ? (
                <div className="banner banner--error" role="alert">
                  <div>
                    <div className="banner-title">Backend not reachable</div>
                    <div className="banner-body">
                      The AI service did not answer. Make sure the backend is running
                      (docker compose up) and you opened this page via http://localhost:5173
                      — the 127.0.0.1 address also works.
                    </div>
                  </div>
                </div>
              ) : null}

              {messages.map((msg) => (
                msg.role === 'user' ? (
                  <UserMessage key={msg.id} time={msg.time}>
                    {msg.content}
                  </UserMessage>
                ) : (
                  <AssistantMessage
                    key={msg.id}
                    time={msg.time}
                    label="LEGAL DRAFTING"
                    draft={msg.caseId ? { modelUsed: msg.model } : null}
                    onViewDraft={msg.caseId ? () => navigate('/cases/' + msg.caseId) : null}
                    copyText={(msg.content || '') + (msg.preview ? '\n\n' + msg.preview : '')}
                    feedback={feedbackById[msg.id] || null}
                    onFeedback={(value) => setFeedbackById((cur) => ({ ...cur, [msg.id]: value }))}
                  >
                    {msg.content}
                    {msg.preview ? <p className="assistant-preview">{msg.preview}</p> : null}
                    {msg.suggestions ? (
                      <div className="suggested-prompts" style={{ justifyContent: 'flex-start', marginTop: '0.75rem' }}>
                        {msg.suggestions.map((s) => (
                          <button key={s} className="prompt-chip" type="button" onClick={() => setMessage(s)}>
                            {s}
                          </button>
                        ))}
                      </div>
                    ) : null}
                  </AssistantMessage>
                )
              ))}
              {isLoading ? (
                <LoadingMessage
                  statusText={
                    pollRound < 3
                      ? 'Extracting parties, court and statutes from your prompt…'
                      : pollRound < 10
                        ? 'Choosing the case type and the right format…'
                        : 'Writing the draft. The local model can take a few minutes…'
                  }
                />
              ) : null}
              <div ref={bottomRef} />
            </div>

            {composer}
          </>
        )}
      </main>

      <ContextPanel isOpen={contextOpen} onClose={() => setContextOpen(false)} info={contextInfo} />
      <SidebarOverlay isOpen={sidebarOpen} onClose={() => setSidebarOpen(false)} />
    </div>
  )
}