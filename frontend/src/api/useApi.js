import { useEffect, useState } from 'react'

// Load data when a page opens and keep track of the three possible states:
//
//   const { data, error, loading } = useApi(() => api.getCompany(ticker), [ticker])
//
// `deps` works like useEffect's list: when a value in it changes (e.g. the
// ticker in the address), the data is loaded again.
export function useApi(load, deps) {
  // Which request a result belongs to. While the stored result is for an
  // older key (or there is none yet), the page is loading.
  const key = JSON.stringify(deps)
  const [result, setResult] = useState({ key: null, data: null, error: null })

  useEffect(() => {
    // If the page changes before the answer arrives, ignore the old answer.
    let ignore = false
    load()
      .then((data) => !ignore && setResult({ key, data, error: null }))
      .catch((error) => !ignore && setResult({ key, data: null, error }))
    return () => {
      ignore = true
    }
    // `load` is a new function on every render; `key` captures what matters.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [key])

  const current = result.key === key
  return {
    data: current ? result.data : null,
    error: current ? result.error : null,
    loading: !current,
  }
}
