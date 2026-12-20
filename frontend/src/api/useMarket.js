import { useCallback, useEffect, useRef, useState } from 'react'
import { api } from './client.js'

const POLL_MS = 5000
const MAX_POLLS = 36 // stop checking after 3 minutes

// The market view, shared by the home page and the News page. While the
// server is searching ("refreshing"), it checks back every few seconds.
export function useMarket() {
  const [state, setState] = useState(null)
  const [error, setError] = useState(null)
  const polls = useRef(0)

  const load = useCallback((request = api.getMarket) => {
    request()
      .then((data) => { setState(data); setError(null) })
      .catch(setError)
  }, [])

  useEffect(() => { load() }, [load])

  useEffect(() => {
    if (!state?.refreshing || polls.current >= MAX_POLLS) return undefined
    const timer = setTimeout(() => { polls.current += 1; load() }, POLL_MS)
    return () => clearTimeout(timer)
  }, [state, load])

  const refresh = useCallback(() => {
    polls.current = 0
    load(api.refreshMarket)
  }, [load])

  return { market: state, error, refresh }
}
