<template>
  <div class="chat-page" ref="chatPage">
    <PixelDog :container="chatPage" />
    <div class="chat-messages" ref="messagesContainer">
      <div v-if="!chatStore.hasMessages && !isStreaming" class="welcome-screen">
        <div class="welcome-icon float">
          <svg-icon name="chat" />
        </div>
        <h2 class="welcome-title">你好，有什么可以帮助你的？</h2>
        <p class="welcome-subtitle">基于混合检索的 RAG 对话系统，支持 BM25、向量检索和关键词检索三路召回</p>
      </div>
      <transition-group name="message-list" tag="div">
        <div v-for="(msg, idx) in chatStore.messages" :key="idx" :class="['message', msg.role]" :style="{ animationDelay: idx * 0.05 + 's' }" v-show="msg.content || msg.role === 'user'">
          <div class="message-avatar">
            <span v-if="msg.role === 'user'">{{ authStore.user?.username?.charAt(0)?.toUpperCase() || 'U' }}</span>
            <svg-icon v-else name="chat" />
          </div>
          <div class="message-content">
            <div class="message-role">{{ msg.role === 'user' ? '你' : 'RAG 助手' }}</div>
            <div class="message-text" v-html="msg.content"></div>
            <div v-if="msg.sources && msg.sources.length" class="retrieval-info">
              <div class="retrieval-info-title">参考来源 ({{ msg.sources.length }}个文档)</div>
              <div class="retrieval-sources">
                <span v-for="(s, i) in msg.sources" :key="i" class="source-tag">{{ s }}</span>
              </div>
            </div>
            <div class="message-time">{{ msg.time }}</div>
          </div>
        </div>
      </transition-group>
      <div v-if="isStreaming" class="message assistant slide-in-left">
        <div class="message-avatar">
          <svg-icon name="chat" />
        </div>
        <div class="message-content">
          <div class="message-role">RAG 助手</div>
          <div class="message-text">
            <div class="typing-dots">
              <span></span><span></span><span></span>
            </div>
          </div>
        </div>
      </div>
    </div>
    <div class="chat-input-area">
      <div class="chat-toolbar">
        <button class="toolbar-btn" :class="{ active: chatStore.deepThinking }" @click="chatStore.setDeepThinking(!chatStore.deepThinking)">
          <svg-icon name="sparkle" />
          <span>深度思考</span>
        </button>
        <button class="toolbar-btn" v-if="chatStore.hasMessages" @click="startNewChat" title="新建对话">
          <svg-icon name="plus" />
          <span>新建对话</span>
        </button>
      </div>
      <div class="chat-input-wrapper" :class="{ focused: inputFocused, hasText: inputMessage.trim() }">
        <textarea
          ref="chatInput"
          v-model="inputMessage"
          @keydown.enter.exact.prevent="sendMessage"
          @focus="inputFocused = true"
          @blur="inputFocused = false"
          placeholder="输入你的问题..."
          rows="1"
        ></textarea>
        <button class="btn-send" @click="sendMessage" :disabled="!inputMessage.trim() || isStreaming">
          <svg-icon name="send" />
        </button>
      </div>
      <div class="chat-input-hint">按 Enter 发送，Shift+Enter 换行</div>
    </div>
  </div>
</template>

<script setup>
import { ref, nextTick, onMounted, watch } from 'vue'
import { useRouter } from 'vue-router'
import { chatApi } from '@/api'
import { useAuthStore } from '@/stores/auth'
import { useChatStore } from '@/stores/chat'
import SvgIcon from '@/components/SvgIcon.vue'
import PixelDog from '@/components/PixelDog.vue'

const router = useRouter()
const authStore = useAuthStore()
const chatStore = useChatStore()

const inputMessage = ref('')
const isStreaming = ref(false)
const inputFocused = ref(false)
const messagesContainer = ref(null)
const chatInput = ref(null)
const chatPage = ref(null)

onMounted(() => {
  chatStore.loadLastSession()
  scrollToBottom()
})

const scrollToBottom = () => {
  nextTick(() => {
    if (messagesContainer.value) {
      messagesContainer.value.scrollTop = messagesContainer.value.scrollHeight
    }
  })
}

const startNewChat = () => {
  chatStore.clearMessages()
  router.replace({ name: 'Chat' })
}

const sendMessage = async () => {
  const msg = inputMessage.value.trim()
  if (!msg || isStreaming.value) return

  const time = new Date().toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' })
  chatStore.addMessage({ role: 'user', content: msg, time })
  inputMessage.value = ''
  isStreaming.value = true
  scrollToBottom()

  let assistantContent = ''
  const assistantMsg = { role: 'assistant', content: '', time, sources: [] }
  chatStore.addMessage(assistantMsg)
  const assistantIdx = chatStore.messages.length - 1

  try {
    const response = await chatApi.sendMessage({
      message: msg,
      session_id: chatStore.currentSessionId || undefined,
      deep_thinking: chatStore.deepThinking,
    })
    const text = response.data
    const lines = text.split('\n')

    for (const line of lines) {
      if (line.startsWith('data: ')) {
        try {
          const data = JSON.parse(line.slice(6))
          if (data.type === 'start' && data.session_id) {
            chatStore.setSessionId(data.session_id)
          } else if (data.type === 'chunk') {
            assistantContent += data.content
            chatStore.updateMessage(assistantIdx, { content: assistantContent })
            scrollToBottom()
          } else if (data.type === 'end') {
            chatStore.updateMessage(assistantIdx, { sources: data.sources || [] })
          } else if (data.type === 'error') {
            chatStore.updateMessage(assistantIdx, { content: `⚠️ ${data.content}` })
          }
        } catch {}
      }
    }
  } catch (err) {
    chatStore.updateMessage(assistantIdx, { content: `⚠️ 请求失败: ${err.message}` })
  } finally {
    isStreaming.value = false
    scrollToBottom()
  }
}
</script>

<style scoped>
.chat-page { flex: 1; display: flex; flex-direction: column; overflow: hidden; position: relative; }
.chat-messages { flex: 1; overflow-y: auto; padding: 32px; scroll-behavior: smooth; position: relative; z-index: 1; }

/* Welcome screen */
.welcome-screen { display: flex; flex-direction: column; align-items: center; justify-content: center; min-height: 60vh; text-align: center; }
.welcome-icon { width: 64px; height: 64px; border-radius: 16px; background: var(--bg-tertiary); display: flex; align-items: center; justify-content: center; margin-bottom: 24px; }
.welcome-icon :deep(svg) { width: 32px; height: 32px; color: var(--text-secondary); }
.welcome-title { font-size: 28px; font-weight: 700; margin-bottom: 12px; animation: staggerIn 0.5s ease forwards; }
.welcome-subtitle { color: var(--text-secondary); font-size: 15px; max-width: 500px; line-height: 1.6; animation: staggerIn 0.5s ease 0.1s forwards; opacity: 0; }

/* Messages */
.message-list { width: 100%; }
.message { display: flex; gap: 12px; margin-bottom: 24px; max-width: 800px; }
.message.user { margin-left: auto; flex-direction: row-reverse; }
.message-avatar {
  width: 36px;
  height: 36px;
  border-radius: 50%;
  background: var(--bg-tertiary);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 14px;
  font-weight: 600;
  flex-shrink: 0;
  transition: transform var(--transition-spring);
}
.message-avatar:hover { transform: scale(1.15) rotate(10deg); }
.message.user .message-avatar { background: var(--accent-medium); color: #fff; }
.message-avatar :deep(svg) { width: 18px; height: 18px; color: var(--text-secondary); }
.message-content { max-width: 70%; }
.message-role { font-size: 12px; font-weight: 500; color: var(--text-tertiary); margin-bottom: 4px; }
.message.user .message-role { text-align: right; }
.message-text {
  font-size: 14px;
  line-height: 1.7;
  color: var(--text-primary);
  background: var(--bg-secondary);
  padding: 12px 16px;
  border-radius: var(--radius-md);
  border: 1px solid var(--border-light);
  transition: box-shadow var(--transition-smooth);
}
.message-text:hover { box-shadow: var(--shadow-sm); }
.message.user .message-text { background: var(--text-primary); color: #fff; border-color: var(--text-primary); }
.message-text p { margin-bottom: 8px; }
.message-text p:last-child { margin-bottom: 0; }
.message-text code { background: rgba(0,0,0,0.06); padding: 2px 6px; border-radius: 4px; font-size: 13px; }
.message.user .message-text code { background: rgba(255,255,255,0.15); }
.retrieval-info { margin-top: 12px; }
.retrieval-info-title { font-size: 12px; color: var(--text-tertiary); margin-bottom: 6px; }
.retrieval-sources { display: flex; gap: 6px; flex-wrap: wrap; }
.source-tag {
  padding: 4px 8px;
  background: var(--bg-tertiary);
  border-radius: 4px;
  font-size: 11px;
  color: var(--text-secondary);
  transition: all var(--transition-smooth);
  cursor: default;
}
.source-tag:hover { background: var(--accent-medium); color: #fff; transform: translateY(-1px); }
.message-time { font-size: 11px; color: var(--text-tertiary); margin-top: 6px; }
.message.user .message-time { text-align: right; }

/* Typing dots */
.typing-dots { display: flex; gap: 4px; align-items: center; padding: 4px 0; }
.typing-dots span {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: var(--text-secondary);
  animation: typingBounce 1.4s ease-in-out infinite;
}
.typing-dots span:nth-child(2) { animation-delay: 0.2s; }
.typing-dots span:nth-child(3) { animation-delay: 0.4s; }
@keyframes typingBounce {
  0%, 60%, 100% { transform: translateY(0); opacity: 0.4; }
  30% { transform: translateY(-6px); opacity: 1; }
}

/* Message transitions */
.message-list-enter-active {
  transition: all 0.4s cubic-bezier(0.34, 1.56, 0.64, 1);
}
.message-list-leave-active {
  transition: all 0.2s ease;
}
.message-list-enter-from {
  opacity: 0;
  transform: translateY(16px) scale(0.95);
}
.message-list-leave-to {
  opacity: 0;
  transform: scale(0.95);
}

/* Input area */
.chat-input-area { padding: 12px 32px 24px; border-top: 1px solid var(--border-light); background: var(--bg-primary); }

/* Toolbar */
.chat-toolbar {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 8px;
}
.toolbar-btn {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 6px 12px;
  border: 1px solid var(--border-light);
  border-radius: var(--radius-sm);
  background: transparent;
  color: var(--text-secondary);
  font-size: 13px;
  font-weight: 500;
  cursor: pointer;
  transition: all var(--transition-smooth);
}
.toolbar-btn :deep(svg) { width: 16px; height: 16px; transition: all var(--transition-smooth); }
.toolbar-btn.active {
  background: var(--accent-medium);
  border-color: var(--accent-medium);
  color: #fff;
}
.toolbar-btn.active :deep(svg) {
  filter: drop-shadow(0 0 4px rgba(255,255,255,0.3));
}
.toolbar-btn:hover:not(.active) {
  background: var(--bg-tertiary);
  color: var(--text-primary);
  border-color: var(--border-medium);
}

.chat-input-wrapper {
  display: flex;
  gap: 12px;
  align-items: flex-end;
  padding: 4px;
  border-radius: calc(var(--radius-sm) + 4px);
  transition: all var(--transition-smooth);
}
.chat-input-wrapper.focused {
  background: var(--bg-secondary);
  box-shadow: 0 0 0 2px var(--accent-medium), var(--shadow-md);
}
.chat-input-wrapper textarea {
  flex: 1;
  padding: 12px 16px;
  border: 1px solid var(--border-light);
  border-radius: var(--radius-sm);
  font-size: 14px;
  resize: none;
  background: var(--bg-secondary);
  transition: all var(--transition-smooth);
  line-height: 1.5;
  max-height: 120px;
}
.chat-input-wrapper.focused textarea {
  background: var(--bg-primary);
  border-color: var(--accent-medium);
}
.chat-input-wrapper textarea:focus { outline: none; }
.btn-send {
  width: 44px;
  height: 44px;
  border: none;
  border-radius: var(--radius-sm);
  background: var(--text-primary);
  color: #fff;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all var(--transition-spring);
  flex-shrink: 0;
  position: relative;
  overflow: hidden;
}
.btn-send :deep(svg) { width: 20px; height: 20px; transition: transform var(--transition-spring); }
.btn-send:hover:not(:disabled) { background: var(--accent-dark); transform: translateY(-2px) scale(1.05); box-shadow: var(--shadow-md); }
.btn-send:hover:not(:disabled) :deep(svg) { transform: translateX(2px) translateY(-2px); }
.btn-send:active:not(:disabled) { transform: scale(0.9); }
.btn-send:disabled { opacity: 0.4; cursor: not-allowed; transform: none; }
.chat-input-hint { font-size: 11px; color: var(--text-tertiary); margin-top: 8px; text-align: center; transition: opacity var(--transition-smooth); }
.chat-input-wrapper.focused ~ .chat-input-hint { opacity: 0.5; }
</style>
