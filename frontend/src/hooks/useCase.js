import { useState, useEffect, useCallback, useRef } from 'react'
import { casesAPI, getErrorMessage } from '../services/api'
import toast from 'react-hot-toast'

export function useCaseList() {
  const [cases, setCases] = useState([])
  const [loading, setLoading] = useState(true)

  const fetch = useCallback(async () => {
    try {
      setLoading(true)
      const { data } = await casesAPI.list()
      setCases(data)
    } catch {
      toast.error('Failed to load cases')
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => { fetch() }, [fetch])
  return { cases, loading, refetch: fetch }
}

export function useCaseDetail(caseId) {
  const [caseData, setCaseData] = useState(null)
  const [loading, setLoading] = useState(true)
  const [polling, setPolling] = useState(false)
  const pollRef = useRef(null)

  const fetch = useCallback(async () => {
    if (!caseId) return
    try {
      const { data } = await casesAPI.get(caseId)
      setCaseData(data)
      // If still processing, keep polling
      if (data.status === 'processing' || data.status === 'pending') {
        setPolling(true)
      } else {
        setPolling(false)
        if (pollRef.current) clearInterval(pollRef.current)
      }
      return data
    } catch {
      toast.error('Failed to load case')
    } finally {
      setLoading(false)
    }
  }, [caseId])

  useEffect(() => {
    fetch()
  }, [fetch])

  useEffect(() => {
    if (polling) {
      pollRef.current = setInterval(() => fetch(), 3000)
    }
    return () => { if (pollRef.current) clearInterval(pollRef.current) }
  }, [polling, fetch])

  /** Resolves to true when the section was changed. */
  const regenerate = async (section, instruction) => {
    try {
      toast.loading(section === 'all' ? 'Starting again…' : 'Changing the section…', { id: 'regen' })
      const { data } = await casesAPI.regenerate(caseId, section, instruction)
      if (section === 'all') {
        // Queued in the background: the poller shows the draft when it is ready.
        toast.success('The draft is being written again', { id: 'regen' })
        fetch()
        return true
      }
      if (!data.instruction_applied) {
        toast.error('No AI is available to make this change. The section was left as it is.', { id: 'regen', duration: 7000 })
        return false
      }
      await fetch()
      toast.success('Section changed', { id: 'regen' })
      return true
    } catch (err) {
      toast.error(getErrorMessage(err, 'The section could not be changed.'), { id: 'regen' })
      return false
    }
  }

  const exportPdf = async () => {
    try {
      toast.loading('Generating PDF...', { id: 'pdf' })
      const resp = await casesAPI.exportPdf(caseId)
      // The backend falls back to HTML when ReportLab fails: download that as a
      // .html file instead of a broken "PDF".
      const contentType = resp.headers?.['content-type'] || ''
      const isPdf = !contentType.includes('html')
      const type = isPdf ? 'application/pdf' : 'text/html'
      const filename = `legal_draft_${caseId.slice(0, 8)}${isPdf ? '.pdf' : '.html'}`
      const url = URL.createObjectURL(new Blob([resp.data], { type }))
      const a = document.createElement('a')
      a.href = url
      a.download = filename
      document.body.appendChild(a)
      a.click()
      a.remove()
      // Revoking immediately can cancel the download in some browsers.
      setTimeout(() => URL.revokeObjectURL(url), 5000)
      toast.success('PDF downloaded', { id: 'pdf' })
    } catch {
      toast.error('PDF export failed', { id: 'pdf' })
    }
  }

  return { caseData, loading, polling, refetch: fetch, regenerate, exportPdf }
}
