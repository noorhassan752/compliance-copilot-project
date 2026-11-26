import { createContext, useCallback, useContext, useEffect, useState } from 'react'
import { api, tokenStore } from '../lib/api'

const AuthContext = createContext(null)

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null)
  const [loading, setLoading] = useState(Boolean(tokenStore.get()))

  // On page load: if a token is saved, ask the API who we are.
  useEffect(() => {
    if (!tokenStore.get()) return
    api('/api/auth/me')
      .then(setUser)
      .catch(() => tokenStore.clear())
      .finally(() => setLoading(false))
  }, [])

  useEffect(() => {
    const onExpired = () => setUser(null)
    window.addEventListener('auth-expired', onExpired)
    return () => window.removeEventListener('auth-expired', onExpired)
  }, [])

  const handleAuth = (data) => {
    tokenStore.set(data.access_token)
    setUser(data.user)
    return data.user
  }

  const login = useCallback(
    (email, password) =>
      api('/api/auth/login', { method: 'POST', body: { email, password }, auth: false }).then(handleAuth),
    [],
  )

  const register = useCallback(
    (payload) => api('/api/auth/register', { method: 'POST', body: payload, auth: false }).then(handleAuth),
    [],
  )

  const logout = useCallback(() => {
    tokenStore.clear()
    setUser(null)
  }, [])

  return (
    <AuthContext.Provider value={{ user, loading, login, register, logout }}>{children}</AuthContext.Provider>
  )
}

// eslint-disable-next-line react-refresh/only-export-components
export function useAuth() {
  return useContext(AuthContext)
}
