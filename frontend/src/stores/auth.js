import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { authApi } from '@/api'

export const useAuthStore = defineStore('auth', () => {
  const token = ref(localStorage.getItem('jwt_token') || '')
  const refreshTokenVal = ref(localStorage.getItem('jwt_refresh_token') || '')
  const user = ref(null)

  const isLoggedIn = computed(() => !!token.value)
  const isAdmin = computed(() => user.value?.role === 'admin')

  async function login(username, password) {
    const res = await authApi.login({ username, password })
    token.value = res.data.access_token
    refreshTokenVal.value = res.data.refresh_token
    localStorage.setItem('jwt_token', res.data.access_token)
    localStorage.setItem('jwt_refresh_token', res.data.refresh_token)
    await fetchUser()
  }

  async function register(username, email, password) {
    const res = await authApi.register({ username, email, password })
    token.value = res.data.access_token
    refreshTokenVal.value = res.data.refresh_token
    localStorage.setItem('jwt_token', res.data.access_token)
    localStorage.setItem('jwt_refresh_token', res.data.refresh_token)
    await fetchUser()
  }

  async function fetchUser() {
    try {
      const res = await authApi.getMe()
      user.value = res.data
    } catch {
      user.value = null
    }
  }

  async function refreshToken() {
    if (!refreshTokenVal.value) return false
    try {
      const res = await authApi.refreshToken({ token: refreshTokenVal.value })
      token.value = res.data.access_token
      refreshTokenVal.value = res.data.refresh_token
      localStorage.setItem('jwt_token', res.data.access_token)
      localStorage.setItem('jwt_refresh_token', res.data.refresh_token)
      return true
    } catch {
      return false
    }
  }

  function logout() {
    token.value = ''
    refreshTokenVal.value = ''
    user.value = null
    localStorage.removeItem('jwt_token')
    localStorage.removeItem('jwt_refresh_token')
  }

  return { token, user, isLoggedIn, isAdmin, login, register, fetchUser, refreshToken, logout }
})
