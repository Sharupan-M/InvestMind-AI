import { useCallback, useEffect, useState } from 'react'

// Load data when a page opens and keep track of the three possible states:
//
//   const { data, error, loading, reload } = useApi(() => api.getCompany(ticker), [ticker])
//
// `deps` works like useEffect's list: when a value in it changes (e.g. the
// ticker in the address), the data is loaded again. `reload()` loads the
// same data again (e.g. after saving something); the old data stays on
// screen until the new answer arrives.
export function useApi(load, deps) {
  const [version, setVersion] = useState(0)
  const depsKey = JSON.stringify(deps)
  // Which request a result belongs to. While the stored result is for an
  // older key (or there is none yet), the page is loading.
  const key = `${depsKey}#${version}`
  const [result, setResult] = useState({ key: null, depsKey: null, data: null, error: null })

  useEffect(() => {
    // If the page changes before the answer arrives, ignore the old answer.
    let ignore = false
    load()
      .then((data) => !ignore && setResult({ key, depsKey, data, error: null }))
      .catch((error) => !ignore && setResult({ key, depsKey, data: null, error }))
    return () => {
      ignore = true
    }
    // `load` is a new function on every render; `key` captures what matters.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [key])

  const reload = useCallback(() => setVersion((v) => v + 1), [])
  const sameDeps = result.depsKey === depsKey
  return {
    data: sameDeps ? result.data : null,
    error: result.key === key ? result.error : null,
    loading: result.key !== key,
    reload,
  }
}
