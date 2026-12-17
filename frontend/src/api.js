const base = import.meta.env.VITE_API_URL ?? ''
const ACCESS = 'afisha-access'
const REFRESH = 'afisha-refresh'
let refreshPromise = null
let unauthorized = () => {}
export const access = () => localStorage.getItem(ACCESS)
export const refresh = () => localStorage.getItem(REFRESH)
export function storeTokens(tokens) {
    localStorage.setItem(ACCESS, tokens.access)
    if (tokens.refresh) localStorage.setItem(REFRESH, tokens.refresh)
}
export function clearTokens() {
    localStorage.removeItem(ACCESS)
    localStorage.removeItem(REFRESH)
}
export function onUnauthorized(fn) { unauthorized = fn }
export function errorText(data) {
    if (typeof data === 'string') return data
    if (Array.isArray(data)) return data.map(errorText).join(' ')
    if (data && typeof data === 'object') return Object.entries(data).map(([field, value]) => field + ': ' + errorText(value)).join('; ')
    return 'Не удалось выполнить запрос.'
}
async function send(path, { method = 'GET', body, auth = true, signal } = {}) {
    const headers = {}
    if (auth && access()) headers.Authorization = 'Bearer ' + access()
    if (body !== undefined && !(body instanceof FormData)) headers['Content-Type'] = 'application/json'
    try {
        return await fetch(base + path, { method, headers, signal,
            body: body === undefined ? undefined : body instanceof FormData ? body : JSON.stringify(body) })
    } catch (e) {
        if (e.name === 'AbortError') throw e
        throw new Error('Django недоступен. Проверьте запуск сервера.')
    }
}
async function refreshAccess() {
    if (!refreshPromise) {
        const token = refresh()
        refreshPromise = (async () => {
            if (!token) return false
            const r = await send('/api/auth/token/refresh/', { method: 'POST', auth: false, body: { refresh: token } })
            if (!r.ok || refresh() !== token) return false
            storeTokens(await r.json())
            return true
        })().finally(() => { refreshPromise = null })
    }
    return refreshPromise
}
export async function request(path, options = {}) {
    const token = access()
    const oldRefresh = refresh()
    let r = await send(path, options)
    if (r.status === 401 && options.auth !== false && token) {
        if ((access() && access() !== token) || await refreshAccess()) r = await send(path, options)
        else if (refresh() === oldRefresh) { clearTokens(); unauthorized() }
        if (r.status === 401 && refresh() === oldRefresh) { clearTokens(); unauthorized() }
    }
    const data = await r.json().catch(() => null)
    if (!r.ok) {
        const error = new Error(r.status >= 500 ? 'Ошибка сервера. Попробуйте позже.' : errorText(data?.detail ?? data))
        error.status = r.status
        error.data = data
        throw error
    }
    return data
}
export function apiGet(path, options) { return request(path, options) }
export const getEvent = (id, options) => request('/api/catalog/events/' + id + '/', { ...options, auth: false })
export const getEvents = (query, options) => request('/api/catalog/events/?' + query, { ...options, auth: false })
export const getCategories = options => request('/api/catalog/categories/', { ...options, auth: false })
export const getVenues = options => request('/api/catalog/venues/', { ...options, auth: false })
export const checkPromo = (code, subtotal, options) => request('/api/promo/check/', { ...options, auth: false, method: 'POST', body: { code, subtotal: subtotal.toFixed(2) } })
export const login = body => request('/api/auth/token/', { auth: false, method: 'POST', body })
export const register = body => request('/api/auth/register/', { auth: false, method: 'POST', body })
export const me = options => request('/api/auth/me/', options)
export const order = id => request('/api/orders/' + id + '/')
export const placeOrder = body => request('/api/orders/', { method: 'POST', body })
