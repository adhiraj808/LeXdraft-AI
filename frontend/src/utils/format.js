/** Dates and engine names, written the same way on every page. */

const DATE = new Intl.DateTimeFormat('en-IN', { day: 'numeric', month: 'short', year: 'numeric' })
const DATE_TIME = new Intl.DateTimeFormat('en-IN', { day: 'numeric', month: 'short', hour: 'numeric', minute: '2-digit' })
const DAY = new Intl.DateTimeFormat('en-IN', { day: 'numeric', month: 'short' })

/** The API sends UTC, sometimes without saying so. */
export function parseTime(iso) {
  if (!iso) return null
  const date = new Date(/[zZ]|[+-]\d\d:?\d\d$/.test(iso) ? iso : `${iso}Z`)
  return Number.isNaN(date.getTime()) ? null : date
}

const show = (format, iso) => {
  const date = parseTime(iso)
  return date ? format.format(date) : ''
}

export const formatDate = (iso) => show(DATE, iso)
export const formatDateTime = (iso) => show(DATE_TIME, iso)
/** '2026-12-29' (a calendar day, no time zone) -> '29 Dec' */
export const formatDay = (day) => DAY.format(new Date(`${day}T00:00:00`))

export function timeAgo(iso) {
  const date = parseTime(iso)
  if (!date) return ''
  const minutes = Math.round((Date.now() - date.getTime()) / 60000)
  if (minutes < 1) return 'just now'
  if (minutes < 60) return `${minutes} min ago`
  if (minutes < 24 * 60) return `${Math.round(minutes / 60)} h ago`
  return formatDateTime(iso)
}

const PROVIDERS = { groq: 'Groq', hf: 'Hugging Face', openai: 'Custom API' }

/** 'groq:openai/gpt-oss-120b' -> 'Groq (gpt-oss-120b)'; 'local:...' -> 'Local model'. */
export function engineName(source) {
  if (!source) return ''
  return source
    .split('+')
    .map((part) => {
      const [provider, ...rest] = part.split(':')
      if (provider === 'template') return 'Template'
      if (provider === 'local') return 'Local model'
      const model = rest.join(':').split('/').pop()
      const name = PROVIDERS[provider] || provider
      return model ? `${name} (${model})` : name
    })
    .join(' + ')
}

export const plural = (count, one, many = `${one}s`) => `${count.toLocaleString('en-IN')} ${count === 1 ? one : many}`
