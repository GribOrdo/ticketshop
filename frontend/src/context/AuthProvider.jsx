import { useEffect, useState } from 'react'
import * as api from '../api.js'
import { AuthContext } from './AuthContext.js'
export default function AuthProvider({ children }) {
    const [user, setUser] = useState(null)
    const [checking, setChecking] = useState(() => Boolean(api.access()))
    useEffect(() => {
        api.onUnauthorized(() => { setUser(null); setChecking(false) })
        return () => api.onUnauthorized(() => {})
    }, [])
    useEffect(() => {
        if (!api.access()) return
        const controller = new AbortController()
        api.me({ signal: controller.signal }).then(value => {
            if (!controller.signal.aborted) { setUser(value); setChecking(false) }
        }).catch(e => {
            if (!controller.signal.aborted) {
                if (e.status === 401) api.clearTokens()
                setChecking(false)
            }
        })
        return () => controller.abort()
    }, [])
    async function signIn(credentials) {
        api.storeTokens(await api.login(credentials))
        try { setUser(await api.me()) }
        catch (error) { api.clearTokens(); throw error }
    }
    function signOut() { api.clearTokens(); setUser(null); setChecking(false) }
    return <AuthContext.Provider value={{ user, checking, signIn, signOut, setUser }}>{children}</AuthContext.Provider>
}
