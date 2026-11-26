/**
 * Tiny wrapper around fetch() for talking to the FastAPI backend.
 *
 * - Adds the base URL and the login token automatically.
 * - Turns FastAPI error responses into readable Error messages.
 * - Fires a "api-slow" event when a request takes long (Render's free tier
 *   sleeps after 15 min idle and needs up to a minute to wake up).
 */
export const API_URL = (import.meta.env.VITE_API_URL || 'http://localhost:8000').replace(/\/$/, '')

const TOKEN_KEY = 'sp_token'

export const tokenStore = {
  get: () => {
    try { return localStorage.getItem(TOKEN_KEY) } catch { return null }
  },
  set: (token) => {
    try { localStorage.setItem(TOKEN_KEY, token) } catch { /* storage unavailable */ }
  },
  clear: () => {
    try { localStorage.removeItem(TOKEN_KEY) } catch { /* storage unavailable */ }
  },
}

let pending = 0

function errorMessage(data, status) {
  if (!data) return `Request failed (${status}).`
  if (typeof data.detail === 'string') return data.detail
  if (Array.isArray(data.detail)) {
    // FastAPI validation errors (422): [{loc: [...], msg: "..."}]
    return data.detail
      .map((e) => {
        const field = e.loc?.filter((p) => p !== 'body').join(' > ')
        const msg = (e.msg || '').replace(/^Value error, /, '')
        return field ? `${field}: ${msg}` : msg
      })
      .join(' ')
  }
  return `Request failed (${status}).`
}

export async function api(path, { method = 'GET', body, form, auth = true } = {}) {
  const headers = {}
  const token = tokenStore.get()
  if (auth && token) headers.Authorization = `Bearer ${token}`
  if (body !== undefined) headers['Content-Type'] = 'application/json'

  pending += 1
  const slowTimer = setTimeout(() => window.dispatchEvent(new Event('api-slow')), 6000)
  let response
  try {
    response = await fetch(`${API_URL}${path}`, {
      method,
      headers,
      body: form ?? (body !== undefined ? JSON.stringify(body) : undefined),
    })
  } catch {
    throw new Error('Cannot reach the server. Check your internet connection, or wait a minute if the server is waking up.')
  } finally {
    clearTimeout(slowTimer)
    pending -= 1
    if (pending === 0) window.dispatchEvent(new Event('api-done'))
  }

  if (response.status === 204) return null
  const data = await response.json().catch(() => null)
  if (!response.ok) {
    if (response.status === 401 && auth && token) {
      tokenStore.clear()
      window.dispatchEvent(new Event('auth-expired'))
    }
    const error = new Error(errorMessage(data, response.status))
    error.status = response.status
    throw error
  }
  return data
}
