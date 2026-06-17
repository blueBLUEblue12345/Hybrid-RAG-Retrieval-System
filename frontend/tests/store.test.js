import { describe, it, expect, vi, beforeEach } from 'vitest'
import { setActivePinia, createPinia } from 'pinia'
import { useAuthStore } from '../src/stores/auth'

vi.mock('@/api', () => ({
  authApi: {
    login: vi.fn().mockResolvedValue({
      data: { access_token: 'test_token', refresh_token: 'test_refresh', expires_in: 86400 },
    }),
    register: vi.fn().mockResolvedValue({
      data: { access_token: 'test_token', refresh_token: 'test_refresh', expires_in: 86400 },
    }),
    refreshToken: vi.fn().mockResolvedValue({
      data: { access_token: 'new_token', refresh_token: 'new_refresh', expires_in: 86400 },
    }),
    getMe: vi.fn().mockResolvedValue({
      data: { user_id: 'u1', username: 'test', email: 'test@example.com', role: 'user' },
    }),
  },
}))

describe('authStore', () => {
  beforeEach(() => {
    setActivePinia(createPinia())
    localStorage.clear()
  })

  it('starts logged out', () => {
    const store = useAuthStore()
    expect(store.isLoggedIn).toBe(false)
    expect(store.token).toBe('')
  })

  it('logs in and sets tokens', async () => {
    const store = useAuthStore()
    await store.login('testuser', 'password123')
    expect(store.token).toBe('test_token')
    expect(store.isLoggedIn).toBe(true)
  })

  it('logs out and clears state', async () => {
    const store = useAuthStore()
    await store.login('testuser', 'password123')
    expect(store.isLoggedIn).toBe(true)

    store.logout()
    expect(store.token).toBe('')
    expect(store.user).toBe(null)
    expect(store.isLoggedIn).toBe(false)
  })

  it('registers and sets tokens', async () => {
    const store = useAuthStore()
    await store.register('newuser', 'new@example.com', 'password123')
    expect(store.token).toBe('test_token')
    expect(store.isLoggedIn).toBe(true)
  })
})
