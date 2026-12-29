import { useCallback, useEffect, useState } from 'react'
import { getErrorMessage } from '../../services/api'

export const PAGE_SIZE = 25

/** Search, filter and pages for the user and case lists. `fetcher` must not change between renders. */
export default function usePagedList(fetcher, filter = '') {
  const [query, setQuery] = useState('')
  const [page, setPage] = useState(0)
  const [data, setData] = useState({ items: [], total: 0 })
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(true)

  const load = useCallback(async () => {
    setLoading(true)
    try {
      const response = await fetcher({ q: query, status: filter, skip: page * PAGE_SIZE, limit: PAGE_SIZE })
      setData(response.data)
      setError('')
    } catch (err) {
      setError(getErrorMessage(err, 'The list could not be loaded.'))
    } finally {
      setLoading(false)
    }
  }, [fetcher, query, filter, page])

  useEffect(() => {
    const timer = setTimeout(load, query ? 250 : 0) // wait until typing pauses
    return () => clearTimeout(timer)
  }, [load, query])
  useEffect(() => { setPage(0) }, [query, filter])

  return { ...data, query, setQuery, page, setPage, error, loading, reload: load }
}
