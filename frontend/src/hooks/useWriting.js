import { useCallback, useEffect, useRef, useState } from 'react'
import { aiAPI } from '../services/api'

const read = (key, fallback) => {
  try { return localStorage.getItem(key) || fallback } catch { return fallback }
}
const write = (key, value) => {
  try { localStorage.setItem(key, value) } catch { /* private mode: the choice just is not remembered */ }
}

/** A choice that is remembered in this browser. */
export function useSavedChoice(key, fallback) {
  const [value, setValue] = useState(() => read(key, fallback))
  const update = useCallback((next) => { setValue(next); write(key, next) }, [key])
  return [value, update]
}

/** Engines this server can use, plus the user's pick. '' = the admin's default. */
export function useEngines() {
  const [engines, setEngines] = useState([])
  const [engine, setEngine] = useSavedChoice('writing_engine', '')
  useEffect(() => {
    let live = true
    aiAPI.engines().then(({ data }) => { if (live) setEngines(data) }).catch(() => {})
    return () => { live = false }
  }, [])
  const known = engines.some((e) => e.id === engine)
  return { engines, engine: known ? engine : '', setEngine }
}

/** What is left of the user's own allowance ('drafts' or 'advice'). */
export function useAllowance(rule) {
  const [allowance, setAllowance] = useState(null)
  const refresh = useCallback(() => {
    aiAPI.limits().then(({ data }) => setAllowance(data[rule])).catch(() => {})
  }, [rule])
  useEffect(() => { refresh() }, [refresh])
  return { allowance, refresh }
}

/** Speech to text in English or Hindi (Chrome and Edge). */
export function useVoice(onText) {
  const [language, setLanguage] = useSavedChoice('voice_language', 'hi-IN')
  const [listening, setListening] = useState(false)
  const [notice, setNotice] = useState('')
  const recognition = useRef(null)
  const deliver = useRef(onText)
  deliver.current = onText

  const stop = useCallback(() => {
    try { recognition.current?.stop() } catch { /* already stopped */ }
    setListening(false)
  }, [])
  useEffect(() => stop, [stop])

  const start = () => {
    const Recognition = window.SpeechRecognition || window.webkitSpeechRecognition
    if (!Recognition) {
      setNotice('This browser has no voice input. Use Chrome or Edge.')
      return
    }
    const session = new Recognition()
    session.lang = language
    session.onresult = (event) => {
      const words = Array.from(event.results).slice(event.resultIndex).map((r) => r[0].transcript).join('').trim()
      if (words) deliver.current(words)
    }
    session.onend = () => setListening(false)
    session.onerror = (event) => {
      setListening(false)
      setNotice(event.error === 'network'
        ? 'Voice input needs the internet. Type instead.'
        : event.error === 'no-speech' ? 'Nothing was heard. Try again.' : 'Allow the microphone in your browser, then try again.')
    }
    recognition.current = session
    setNotice('')
    setListening(true)
    try { session.start() } catch { setListening(false) }
  }

  return { language, setLanguage, listening, notice, toggle: listening ? stop : start, stop }
}
