/**
 * Authentication API Service
 */
import { privateClient, publicClient } from './common/clients'

export const authAPI = {
  register: async (username, email, password, fullName) => {
    return publicClient.post('/auth/register', {
      username,
      email,
      password,
      full_name: fullName,
    })
  },

  verifyEmail: async (token) => {
    return publicClient.post(`/auth/verify-email?token=${encodeURIComponent(token)}`, {})
  },

  login: async (usernameOrEmail, password) => {
    const response = await publicClient.post('/auth/login', {
      username_or_email: usernameOrEmail,
      password,
    })

    if (response.access_token && response.refresh_token) {
      privateClient.setTokens(response.access_token, response.refresh_token)
      if (response.user) {
        localStorage.setItem('user', JSON.stringify(response.user))
      }
    }
    return response
  },

  refreshToken: async () => {
    const refreshToken = privateClient.getRefreshToken()
    if (!refreshToken) {
      throw new Error('No refresh token available')
    }

    try {
      const response = await publicClient.post('/auth/refresh', {
        refresh_token: refreshToken,
      })

      if (response.access_token && response.refresh_token) {
        privateClient.setTokens(response.access_token, response.refresh_token)
        if (response.user) {
          localStorage.setItem('user', JSON.stringify(response.user))
        }
      }
      return response
    } catch (error) {
      privateClient.clearTokens()
      throw error
    }
  },

  getCurrentUser: async () => {
    return privateClient.get('/auth/me')
  },

  forgotPassword: async (email) => {
    return publicClient.post('/auth/forgot-password', { email })
  },

  resetPassword: async (token, newPassword) => {
    return publicClient.post('/auth/reset-password', {
      token,
      new_password: newPassword,
    })
  },

  logout: async () => {
    try {
      await privateClient.post('/auth/logout', {})
    } catch (error) {
      console.warn('Logout API call failed:', error)
    } finally {
      privateClient.clearTokens()
    }
  },

  isAuthenticated: () => privateClient.isAuthenticated(),

  getGoogleAuthUrl: async () => {
    return publicClient.get('/auth/google/auth-url')
  },

  googleCallback: async (code) => {
    const response = await publicClient.post('/auth/google/callback', { code })
    if (response.access_token && response.refresh_token) {
      privateClient.setTokens(response.access_token, response.refresh_token)
      if (response.user) {
        localStorage.setItem('user', JSON.stringify(response.user))
      }
    }
    return response
  },
}

export default authAPI
