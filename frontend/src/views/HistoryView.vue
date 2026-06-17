<template>
  <div class="page">
    <PageHeader title="历史会话" subtitle="查看和管理您的对话记录" />
    <div class="history-container">
      <div class="history-search-bar">
        <div class="search-input-wrapper" :class="{ focused: searchFocused }">
          <svg-icon name="search" class="search-icon" />
          <input type="text" class="history-search" placeholder="搜索会话..." v-model="searchQuery" @focus="searchFocused = true" @blur="searchFocused = false">
        </div>
        <select class="history-filter" v-model="timeFilter">
          <option value="all">全部时间</option>
          <option value="today">今天</option>
          <option value="week">本周</option>
          <option value="month">本月</option>
        </select>
        <button class="clear-all-btn" @click="clearAll" :disabled="sessions.length === 0" title="清除所有会话">
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="3 6 5 6 21 6"/><path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"/></svg>
        </button>
      </div>
      <transition-group name="history-list" tag="div" class="history-list">
        <div v-if="filteredSessions.length === 0" key="empty" class="history-empty">
          <div class="history-empty-icon"><svg-icon name="history" /></div>
          <div class="history-empty-text">暂无历史会话记录</div>
        </div>
        <div v-for="(session, i) in filteredSessions" :key="session.id" class="history-item" :style="{ '--stagger': i * 0.04 + 's' }" @click="loadSession(session)">
          <div class="history-item-indicator"></div>
          <div class="history-item-content">
            <div class="history-item-title">{{ session.title || '未命名会话' }}</div>
            <div class="history-item-meta">
              <span class="history-item-time">
                <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/></svg>
                {{ formatTime(session.created_at) }}
              </span>
            </div>
          </div>
          <div class="history-item-arrow">
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="9 18 15 12 9 6"/></svg>
          </div>
          <div class="history-item-actions" @click.stop>
            <button class="history-action-btn ripple" @click="deleteSession(session.id)">
              <svg-icon name="trash" /> 删除
            </button>
          </div>
        </div>
      </transition-group>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { chatApi } from '@/api'
import SvgIcon from '@/components/SvgIcon.vue'
import PageHeader from '@/components/PageHeader.vue'
import { formatTime, parseError } from '@/utils/format'

const router = useRouter()
const sessions = ref([])
const searchQuery = ref('')
const timeFilter = ref('all')
const searchFocused = ref(false)

const filteredSessions = computed(() => {
  return sessions.value.filter(s => {
    const matchSearch = !searchQuery.value || (s.title || '').toLowerCase().includes(searchQuery.value.toLowerCase())
    return matchSearch
  })
})

const loadSession = (session) => {
  router.push({ name: 'ChatSession', params: { sessionId: session.id } })
}

const deleteSession = async (id) => {
  if (!confirm('确定要删除此会话吗？')) return
  try {
    await chatApi.deleteSession(id)
    sessions.value = sessions.value.filter(s => s.id !== id)
  } catch (err) {
    alert('删除失败: ' + parseError(err))
  }
}

const clearAll = async () => {
  if (!confirm('确定要清除所有历史会话吗？此操作不可恢复。')) return
  try {
    await chatApi.deleteAllSessions()
    sessions.value = []
  } catch (err) {
    alert('清除失败: ' + parseError(err))
  }
}

onMounted(async () => {
  try {
    const res = await chatApi.listSessions()
    sessions.value = res.data
  } catch {}
})
</script>

<style scoped>
.page { flex: 1; display: flex; flex-direction: column; overflow: hidden; }
.history-container { flex: 1; overflow-y: auto; padding: 32px; }
.history-search-bar { display: flex; gap: 12px; margin-bottom: 24px; align-items: center; }
.search-input-wrapper { flex: 1; position: relative; display: flex; align-items: center; border: 1px solid var(--border-light); border-radius: var(--radius-sm); background: var(--bg-secondary); transition: all var(--transition-smooth); }
.search-input-wrapper.focused { border-color: var(--accent-medium); box-shadow: 0 0 0 3px rgba(99, 99, 102, 0.1); background: var(--bg-primary); }
.search-icon { position: absolute; left: 14px; color: var(--text-tertiary); pointer-events: none; transition: color var(--transition-smooth); }
.search-input-wrapper.focused .search-icon { color: var(--accent-medium); }
.search-input-wrapper :deep(svg) { width: 16px; height: 16px; }
.history-search { flex: 1; padding: 10px 16px 10px 42px; border: none; border-radius: var(--radius-sm); font-size: 14px; background: transparent; }
.history-search:focus { outline: none; }
.history-filter { padding: 10px 16px; border: 1px solid var(--border-light); border-radius: var(--radius-sm); font-size: 14px; background: var(--bg-secondary); color: var(--text-primary); cursor: pointer; transition: all var(--transition-smooth); }
.history-filter:hover { border-color: var(--accent-medium); }
.history-filter:focus { outline: none; border-color: var(--accent-medium); box-shadow: 0 0 0 3px rgba(99, 99, 102, 0.1); }
.history-list { display: flex; flex-direction: column; gap: 8px; }
.history-list-enter-active { transition: all 0.4s cubic-bezier(0.34, 1.56, 0.64, 1); transition-delay: var(--stagger, 0s); }
.history-list-leave-active { transition: all 0.3s ease; }
.history-list-enter-from { opacity: 0; transform: translateX(-20px) scale(0.97); }
.history-list-leave-to { opacity: 0; transform: translateX(20px) scale(0.97); }
.history-list-move { transition: transform 0.4s cubic-bezier(0.4, 0, 0.2, 1); }
.history-item { display: flex; align-items: center; gap: 16px; padding: 16px 20px; background: var(--bg-secondary); border: 1px solid var(--border-light); border-radius: var(--radius-md); cursor: pointer; transition: all var(--transition-smooth); position: relative; overflow: hidden; }
.history-item::before { content: ''; position: absolute; inset: 0; background: linear-gradient(90deg, rgba(255,255,255,0.02) 0%, transparent 100%); opacity: 0; transition: opacity var(--transition-smooth); }
.history-item:hover::before { opacity: 1; }
.history-item:hover { border-color: var(--accent-medium); box-shadow: var(--shadow-sm), 0 0 0 1px rgba(99, 99, 102, 0.05); transform: translateX(4px); }
.history-item:active { transform: translateX(2px) scale(0.99); }
.history-item-indicator { width: 3px; height: 0; background: var(--accent-medium); border-radius: 2px; transition: height var(--transition-spring); flex-shrink: 0; }
.history-item:hover .history-item-indicator { height: 60%; }
.history-item-content { flex: 1; min-width: 0; }
.history-item-title { font-size: 15px; font-weight: 500; margin-bottom: 6px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.history-item-meta { display: flex; gap: 16px; font-size: 13px; color: var(--text-tertiary); }
.history-item-time, .history-item-msgs { display: flex; align-items: center; gap: 4px; }
.history-item-time svg, .history-item-msgs svg { opacity: 0.6; }
.history-item-arrow { opacity: 0; transform: translateX(-8px); transition: all var(--transition-smooth); color: var(--text-tertiary); flex-shrink: 0; }
.history-item:hover .history-item-arrow { opacity: 1; transform: translateX(0); }
.history-item-arrow svg { width: 16px; height: 16px; }
.history-item-actions { display: flex; gap: 8px; opacity: 0; transform: translateX(8px); transition: all var(--transition-smooth); flex-shrink: 0; }
.history-item:hover .history-item-actions { opacity: 1; transform: translateX(0); }
.history-action-btn { padding: 6px 12px; border: 1px solid var(--border-light); border-radius: 6px; font-size: 12px; cursor: pointer; background: var(--bg-secondary); color: var(--text-secondary); display: inline-flex; align-items: center; gap: 4px; transition: all var(--transition-smooth); position: relative; overflow: hidden; }
.history-action-btn:hover { background: var(--bg-tertiary); color: var(--text-primary); transform: scale(1.05); }
.history-action-btn:active { transform: scale(0.95); }
.history-action-btn :deep(svg) { width: 14px; height: 14px; }
.history-empty { display: flex; flex-direction: column; align-items: center; justify-content: center; padding: 64px 0; color: var(--text-tertiary); animation: fadeInUp 0.5s ease-out; }
.history-empty-icon { margin-bottom: 16px; }
.history-empty-icon :deep(svg) { width: 48px; height: 48px; color: var(--text-tertiary); }
.history-empty-text { font-size: 14px; }
.ripple { position: relative; overflow: hidden; }
.ripple::after { content: ''; position: absolute; top: 50%; left: 50%; width: 0; height: 0; border-radius: 50%; background: rgba(255, 255, 255, 0.3); transform: translate(-50%, -50%); transition: width 0.6s ease, height 0.6s ease, opacity 0.6s ease; opacity: 0; }
.ripple:active::after { width: 200px; height: 200px; opacity: 0; }
@keyframes fadeInUp { from { opacity: 0; transform: translateY(20px); } to { opacity: 1; transform: translateY(0); } }
.clear-all-btn { width: 38px; height: 38px; border: 1px solid var(--border-light); border-radius: var(--radius-sm); background: var(--bg-secondary); color: var(--text-tertiary); cursor: pointer; display: flex; align-items: center; justify-content: center; transition: all var(--transition-smooth); flex-shrink: 0; }
.clear-all-btn:hover:not(:disabled) { color: var(--error); border-color: rgba(239, 68, 68, 0.3); background: rgba(239, 68, 68, 0.05); transform: translateY(-1px); }
.clear-all-btn:active:not(:disabled) { transform: scale(0.95); }
.clear-all-btn:disabled { opacity: 0.3; cursor: not-allowed; }
.clear-all-btn svg { width: 16px; height: 16px; }
</style>
