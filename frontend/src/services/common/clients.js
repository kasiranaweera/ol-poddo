/**
 * Common HTTP Clients for API requests
 * Provides authenticated (privateClient) and unauthenticated (publicClient) fetch clients
 * with standardized error extraction and automatic 401 token refresh.
 */

export const API_BASE_URL = (() => {
  if (import.meta.env.DEV) {
    return import.meta.env.VITE_API_URL || 'http://localhost:8000/api'
  }
  return (
    import.meta.env.VITE_API_URL_PROD ||
    import.meta.env.VITE_API_URL ||
    'https://ol-poddo-backend.vercel.app/api'
  )
})()

export class HttpError extends Error {
  constructor(message, status, data = null) {
    super(message)
    this.name = 'HttpError'
    this.status = status
    this.data = data
  }
}

function extractErrorMessage(data) {
  if (!data) return 'An error occurred'
  if (typeof data === 'string') return data
  if (data.detail) {
    if (typeof data.detail === 'string') {
      return data.detail
    }
    if (Array.isArray(data.detail)) {
      return data.detail
        .map((err) => {
          if (typeof err === 'object' && err.msg) {
            const field = Array.isArray(err.loc) ? err.loc[err.loc.length - 1] : ''
            return field ? `${field}: ${err.msg}` : err.msg
          }
          return 'Validation error'
        })
        .join('; ')
    }
    if (typeof data.detail === 'object' && data.detail.msg) {
      return data.detail.msg
    }
  }
  if (data.message) return data.message
  return 'An error occurred'
}

async function parseResponseBody(response) {
  if (response.status === 204 || response.status === 205) {
    return null
  }
  const text = await response.text()
  if (!text) return null
  try {
    return JSON.parse(text)
  } catch {
    return { detail: text }
  }
}

class PrivateClient {
  constructor(baseURL = API_BASE_URL) {
    this.baseURL = baseURL
    this._refreshPromise = null
  }

  getAccessToken() {
    return localStorage.getItem('accessToken')
  }

  getRefreshToken() {
    return localStorage.getItem('refreshToken')
  }

  setTokens(accessToken, refreshToken) {
    localStorage.setItem('accessToken', accessToken)
    localStorage.setItem('refreshToken', refreshToken)
  }

  clearTokens() {
    localStorage.removeItem('accessToken')
    localStorage.removeItem('refreshToken')
    localStorage.removeItem('user')
  }

  async _tryRefreshToken() {
    const refreshToken = this.getRefreshToken()
    if (!refreshToken) return false

    if (!this._refreshPromise) {
      this._refreshPromise = (async () => {
        try {
          const response = await fetch(`${this.baseURL}/auth/refresh`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ refresh_token: refreshToken }),
          })
          if (!response.ok) {
            this.clearTokens()
            return false
          }
          const data = await parseResponseBody(response)
          if (data?.access_token && data?.refresh_token) {
            this.setTokens(data.access_token, data.refresh_token)
            if (data.user) {
              localStorage.setItem('user', JSON.stringify(data.user))
            }
            return true
          }
          this.clearTokens()
          return false
        } catch {
          this.clearTokens()
          return false
        } finally {
          this._refreshPromise = null
        }
      })()
    }
    return this._refreshPromise
  }

  async request(endpoint, options = {}, _retried = false) {
    const url = `${this.baseURL}${endpoint}`
    const headers = { ...options.headers }

    if (!(options.body instanceof FormData)) {
      headers['Content-Type'] = 'application/json'
    }

    const token = this.getAccessToken()
    if (token) {
      headers['Authorization'] = `Bearer ${token}`
    }

    try {
      const response = await fetch(url, { ...options, headers })

      if (response.status === 401 && !_retried && this.getRefreshToken()) {
        const refreshed = await this._tryRefreshToken()
        if (refreshed) {
          return this.request(endpoint, options, true)
        }
      }

      const data = await parseResponseBody(response)
      if (!response.ok) {
        throw new HttpError(extractErrorMessage(data), response.status, data)
      }
      return data
    } catch (error) {
      if (error instanceof TypeError && error.message === 'Failed to fetch') {
        throw new HttpError(
          'Network error: Unable to reach the server. Please check your connection.',
          0
        )
      }
      throw error
    }
  }

  get(endpoint, options = {}) {
    return this.request(endpoint, { ...options, method: 'GET' })
  }

  post(endpoint, body, options = {}) {
    const requestBody = body instanceof FormData ? body : JSON.stringify(body)
    return this.request(endpoint, { ...options, method: 'POST', body: requestBody })
  }

  put(endpoint, body, options = {}) {
    const requestBody = body instanceof FormData ? body : JSON.stringify(body)
    return this.request(endpoint, { ...options, method: 'PUT', body: requestBody })
  }

  delete(endpoint, options = {}) {
    return this.request(endpoint, { ...options, method: 'DELETE' })
  }

  isAuthenticated() {
    return !!this.getAccessToken()
  }

  getStoredUser() {
    const user = localStorage.getItem('user')
    return user ? JSON.parse(user) : null
  }
}

class PublicClient {
  constructor(baseURL = API_BASE_URL) {
    this.baseURL = baseURL
  }

  async request(endpoint, options = {}) {
    const url = `${this.baseURL}${endpoint}`
    const headers = {
      'Content-Type': 'application/json',
      ...options.headers,
    }

    try {
      const response = await fetch(url, { ...options, headers })
      const data = await parseResponseBody(response)
      if (!response.ok) {
        throw new HttpError(extractErrorMessage(data), response.status, data)
      }
      return data
    } catch (error) {
      if (error instanceof TypeError && error.message === 'Failed to fetch') {
        throw new HttpError(
          'Network error: Unable to reach the server. Please check your connection.',
          0
        )
      }
      throw error
    }
  }

  get(endpoint, options = {}) {
    return this.request(endpoint, { ...options, method: 'GET' })
  }

  post(endpoint, body, options = {}) {
    return this.request(endpoint, {
      ...options,
      method: 'POST',
      body: JSON.stringify(body),
    })
  }

  put(endpoint, body, options = {}) {
    return this.request(endpoint, {
      ...options,
      method: 'PUT',
      body: JSON.stringify(body),
    })
  }

  delete(endpoint, options = {}) {
    return this.request(endpoint, { ...options, method: 'DELETE' })
  }
}

export const privateClient = new PrivateClient()
export const publicClient = new PublicClient()

export { PrivateClient, PublicClient }
