import { useState, useEffect } from 'react'
export function useFetch(loader, deps = []) {
    const [attempt, setAttempt] = useState(0)
    const key = JSON.stringify([deps, attempt])
    const [result, setResult] = useState({ key: null, data: null, error: null })
    useEffect(() => {
        const controller = new AbortController()
        const [args] = JSON.parse(key)
        loader(...args, { signal: controller.signal }).then(data => {
            if (!controller.signal.aborted) setResult({ key, data, error: null })
        }).catch(error => {
            if (!controller.signal.aborted) setResult({ key, data: null, error })
        })
        return () => controller.abort()
    }, [key, loader])
    const loading = key !== result.key
    return { data: loading ? null : result.data, error: loading ? null : result.error, loading,
        reload: () => setAttempt(v => v + 1) }
}
