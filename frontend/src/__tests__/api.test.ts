import { describe, it, expect, vi, beforeEach } from 'vitest'

// Mock fetch
const mockFetch = vi.fn()
global.fetch = mockFetch

// Import after mocking
import { setTokens, clearTokens, loadTokens, getAccessToken, apiClient } from '@/lib/api'

describe('API Client - Token Management', () => {
  beforeEach(() => {
    localStorage.clear()
    vi.clearAllMocks()
  })

  it('setTokens stores tokens in memory and localStorage', () => {
    setTokens('access-123', 'refresh-456')
    expect(getAccessToken()).toBe('access-123')
    expect(localStorage.getItem('access_token')).toBe('access-123')
    expect(localStorage.getItem('refresh_token')).toBe('refresh-456')
  })

  it('clearTokens removes tokens from memory and localStorage', () => {
    setTokens('access-123', 'refresh-456')
    clearTokens()
    expect(getAccessToken()).toBeNull()
    expect(localStorage.getItem('access_token')).toBeNull()
  })

  it('loadTokens loads tokens from localStorage', () => {
    localStorage.setItem('access_token', 'stored-access')
    localStorage.setItem('refresh_token', 'stored-refresh')
    loadTokens()
    expect(getAccessToken()).toBe('stored-access')
  })
})

describe('API Client - apiClient', () => {
  beforeEach(() => {
    localStorage.clear()
    vi.clearAllMocks()
  })

  it('sends request with Authorization header when token exists', async () => {
    setTokens('test-token', 'test-refresh')
    mockFetch.mockResolvedValueOnce({
      ok: true,
      status: 200,
      json: async () => ({ success: true }),
    })

    await apiClient('/test-endpoint')

    expect(mockFetch).toHaveBeenCalledWith(
      expect.stringContaining('/test-endpoint'),
      expect.objectContaining({
        headers: expect.objectContaining({
          Authorization: 'Bearer test-token',
        }),
      })
    )
  })

  it('handles 401 and attempts token refresh', async () => {
    setTokens('expired-token', 'valid-refresh')

    // First call returns 401
    mockFetch.mockResolvedValueOnce({
      ok: false,
      status: 401,
      json: async () => ({ detail: 'Unauthorized' }),
    })

    // Refresh call succeeds
    mockFetch.mockResolvedValueOnce({
      ok: true,
      status: 200,
      json: async () => ({
        access_token: 'new-access',
        refresh_token: 'new-refresh',
      }),
    })

    // Retry call succeeds
    mockFetch.mockResolvedValueOnce({
      ok: true,
      status: 200,
      json: async () => ({ success: true }),
    })

    const result = await apiClient('/test-endpoint')
    expect(result).toEqual({ success: true })
  })

  it('throws error on non-401 failure', async () => {
    setTokens('test-token', 'test-refresh')
    mockFetch.mockResolvedValueOnce({
      ok: false,
      status: 404,
      json: async () => ({ detail: 'Not found' }),
    })

    await expect(apiClient('/test-endpoint')).rejects.toThrow('Not found')
  })
})
