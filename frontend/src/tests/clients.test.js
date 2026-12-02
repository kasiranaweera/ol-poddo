import { describe, expect, it, vi, beforeEach } from 'vitest'
import { PrivateClient } from '../services/common/clients'

describe('PrivateClient', () => {
  beforeEach(() => {
    localStorage.clear()
    vi.restoreAllMocks()
  })

  it('handles 204 No Content without failing JSON parsing', async () => {
    localStorage.setItem('accessToken', 'token-123')
    global.fetch = vi.fn().mockResolvedValue(new Response(null, { status: 204 }))

    const client = new PrivateClient('http://localhost:8000/api')
    const result = await client.delete('/papers/1')
    expect(result).toBeNull()
  })

  it('automatically refreshes expired access token on 401 and retries request', async () => {
    localStorage.setItem('accessToken', 'expired-token')
    localStorage.setItem('refreshToken', 'valid-refresh')

    global.fetch = vi
      .fn()
      .mockResolvedValueOnce(
        new Response(JSON.stringify({ detail: 'Invalid or expired token' }), { status: 401 })
      )
      .mockResolvedValueOnce(
        new Response(
          JSON.stringify({
            access_token: 'new-access',
            refresh_token: 'new-refresh',
            user: { id: 1, username: 'kasun' },
          }),
          { status: 200 }
        )
      )
      .mockResolvedValueOnce(new Response(JSON.stringify({ username: 'kasun' }), { status: 200 }))

    const client = new PrivateClient('http://localhost:8000/api')
    const data = await client.get('/auth/me')

    expect(data).toEqual({ username: 'kasun' })
    expect(localStorage.getItem('accessToken')).toBe('new-access')
    expect(localStorage.getItem('refreshToken')).toBe('new-refresh')
    expect(global.fetch).toHaveBeenCalledTimes(3)
  })
})
