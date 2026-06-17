import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { chatApi } from '@/api'

export const useChatStore = defineStore('chat', () => {
  const currentSessionId = ref(localStorage.getItem('chat_session_id') || '')
  const messages = ref([])
  const deepThinking = ref(localStorage.getItem('chat_deep_thinking') === 'true')

  const hasMessages = computed(() => messages.value.length > 0)

  function setMessages(msgs) {
    messages.value = msgs
  }

  function addMessage(msg) {
    messages.value.push(msg)
  }

  function updateMessage(idx, data) {
    messages.value[idx] = { ...messages.value[idx], ...data }
  }

  function clearMessages() {
    messages.value = []
    currentSessionId.value = ''
    localStorage.removeItem('chat_session_id')
  }

  function setSessionId(id) {
    currentSessionId.value = id
    localStorage.setItem('chat_session_id', id)
  }

  function setDeepThinking(val) {
    deepThinking.value = val
    localStorage.setItem('chat_deep_thinking', val)
  }

  async function loadSession(sessionId) {
    try {
      const res = await chatApi.getMessages(sessionId)
      messages.value = res.data.map(m => ({
        role: m.role,
        content: m.content,
        time: m.created_at ? new Date(m.created_at).toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' }) : '',
        sources: m.sources || [],
      }))
      setSessionId(sessionId)
    } catch {
      messages.value = []
    }
  }

  async function loadLastSession() {
    if (currentSessionId.value) {
      await loadSession(currentSessionId.value)
    }
  }

  async function fetchSessions() {
    try {
      const res = await chatApi.listSessions()
      return res.data
    } catch {
      return []
    }
  }

  async function deleteSession(sessionId) {
    await chatApi.deleteSession(sessionId)
    if (currentSessionId.value === sessionId) {
      clearMessages()
    }
  }

  return {
    currentSessionId, messages, deepThinking, hasMessages,
    setMessages, addMessage, updateMessage, clearMessages,
    setSessionId, setDeepThinking, loadSession, loadLastSession,
    fetchSessions, deleteSession,
  }
})
