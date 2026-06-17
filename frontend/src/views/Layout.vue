<template>
  <div class="layout">
    <aside class="sidebar" :class="{ collapsed: sidebarCollapsed }">
      <div class="sidebar-header">
        <div class="sidebar-logo">
          <svg-icon name="layers" />
        </div>
        <span class="sidebar-title" v-show="!sidebarCollapsed">RAG 对话系统</span>
      </div>
      <nav class="sidebar-nav">
        <div class="nav-section">
          <div class="nav-section-title" v-show="!sidebarCollapsed">核心功能</div>
          <router-link to="/" class="nav-item" active-class="active" exact-active-class="active" :title="sidebarCollapsed ? '智能对话' : ''">
            <svg-icon name="chat" /><span v-show="!sidebarCollapsed">智能对话</span>
          </router-link>
          <router-link to="/history" class="nav-item" active-class="active" :title="sidebarCollapsed ? '历史会话' : ''">
            <svg-icon name="history" /><span v-show="!sidebarCollapsed">历史会话</span>
          </router-link>
          <router-link to="/knowledge" class="nav-item" active-class="active" :title="sidebarCollapsed ? '知识库管理' : ''">
            <svg-icon name="folder" /><span v-show="!sidebarCollapsed">知识库管理</span>
          </router-link>
          <router-link to="/documents" class="nav-item" active-class="active" :title="sidebarCollapsed ? '文档管理' : ''">
            <svg-icon name="document" /><span v-show="!sidebarCollapsed">文档管理</span>
          </router-link>
          <router-link to="/retrieval" class="nav-item" active-class="active" :title="sidebarCollapsed ? '检索可视化' : ''">
            <svg-icon name="search" /><span v-show="!sidebarCollapsed">检索可视化</span>
          </router-link>
        </div>
        <div class="nav-section" v-if="authStore.isAdmin">
          <div class="nav-section-title" v-show="!sidebarCollapsed">系统管理</div>
          <router-link to="/users" class="nav-item" active-class="active" :title="sidebarCollapsed ? '用户管理' : ''">
            <svg-icon name="user" /><span v-show="!sidebarCollapsed">用户管理</span>
          </router-link>
          <router-link to="/settings" class="nav-item" active-class="active" :title="sidebarCollapsed ? '系统设置' : ''">
            <svg-icon name="settings" /><span v-show="!sidebarCollapsed">系统设置</span>
          </router-link>
        </div>
      </nav>
      <div class="sidebar-footer">
        <div class="user-info" v-show="!sidebarCollapsed">
          <div class="user-avatar">{{ authStore.user?.username?.charAt(0)?.toUpperCase() || 'U' }}</div>
          <div class="user-details">
            <div class="user-name">{{ authStore.user?.username || '用户' }}</div>
            <div class="user-role">{{ authStore.user?.email || '' }}</div>
          </div>
        </div>
        <button class="btn-logout" @click="handleLogout" :title="sidebarCollapsed ? '退出' : ''">
          <svg-icon name="logout" />
        </button>
      </div>
      <button class="sidebar-toggle" @click="sidebarCollapsed = !sidebarCollapsed">
        <svg-icon :name="sidebarCollapsed ? 'send' : 'login'" />
      </button>
    </aside>
    <main class="main-content">
      <router-view v-slot="{ Component }">
        <transition name="page-fade" mode="out-in">
          <component :is="Component" />
        </transition>
      </router-view>
    </main>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import SvgIcon from '@/components/SvgIcon.vue'

const router = useRouter()
const authStore = useAuthStore()
const sidebarCollapsed = ref(false)

onMounted(() => {
  if (!authStore.user) authStore.fetchUser()
})

const handleLogout = () => {
  authStore.logout()
  router.push({ name: 'Login' })
}
</script>

<style scoped>
.layout { display: flex; height: 100vh; background: var(--bg-primary); }
.sidebar {
  width: 260px;
  background: var(--bg-secondary);
  border-right: 1px solid var(--border-light);
  display: flex;
  flex-direction: column;
  flex-shrink: 0;
  transition: width var(--transition-smooth);
  position: relative;
  overflow: hidden;
}
.sidebar.collapsed { width: 72px; }
.sidebar-header {
  padding: 20px 24px;
  display: flex;
  align-items: center;
  gap: 12px;
  border-bottom: 1px solid var(--border-light);
  transition: padding var(--transition-smooth);
  white-space: nowrap;
}
.sidebar.collapsed .sidebar-header { padding: 20px 18px; justify-content: center; }
.sidebar-logo {
  width: 36px;
  height: 36px;
  border-radius: 8px;
  background: var(--bg-tertiary);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  transition: transform var(--transition-spring);
}
.sidebar:hover .sidebar-logo { transform: rotate(15deg); }
.sidebar-logo :deep(svg) { width: 20px; height: 20px; color: var(--text-secondary); }
.sidebar-title {
  font-size: 16px;
  font-weight: 600;
  transition: opacity var(--transition-smooth), transform var(--transition-smooth);
}
.sidebar-nav { flex: 1; padding: 16px 12px; overflow-y: auto; }
.nav-section { margin-bottom: 24px; }
.nav-section-title {
  font-size: 11px;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.5px;
  color: var(--text-tertiary);
  padding: 0 12px;
  margin-bottom: 8px;
  transition: opacity var(--transition-smooth);
}
.nav-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 10px 12px;
  border-radius: var(--radius-sm);
  font-size: 14px;
  color: var(--text-secondary);
  text-decoration: none;
  margin-bottom: 2px;
  transition: all var(--transition-smooth);
  position: relative;
  overflow: hidden;
  white-space: nowrap;
}
.nav-item::before {
  content: '';
  position: absolute;
  left: 0;
  top: 50%;
  transform: translateY(-50%) scaleY(0);
  width: 3px;
  height: 60%;
  background: var(--accent-medium);
  border-radius: 0 2px 2px 0;
  transition: transform var(--transition-spring);
}
.nav-item:hover { background: var(--bg-tertiary); color: var(--text-primary); }
.nav-item:hover::before { transform: translateY(-50%) scaleY(1); }
.nav-item:active { transform: scale(0.97); }
.nav-item.active { background: var(--bg-tertiary); color: var(--text-primary); font-weight: 500; }
.nav-item.active::before { transform: translateY(-50%) scaleY(1); }
.nav-item :deep(svg) { width: 18px; height: 18px; flex-shrink: 0; transition: transform var(--transition-spring); }
.nav-item:hover :deep(svg) { transform: scale(1.15); }
.sidebar.collapsed .nav-item { justify-content: center; padding: 10px; }
.sidebar-footer {
  padding: 16px 20px;
  border-top: 1px solid var(--border-light);
  display: flex;
  align-items: center;
  justify-content: space-between;
  transition: padding var(--transition-smooth);
  white-space: nowrap;
}
.sidebar.collapsed .sidebar-footer { padding: 16px 18px; justify-content: center; }
.user-info { display: flex; align-items: center; gap: 10px; min-width: 0; }
.user-avatar {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  background: var(--accent-medium);
  color: #fff;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 14px;
  font-weight: 600;
  flex-shrink: 0;
  transition: transform var(--transition-spring);
}
.user-avatar:hover { transform: scale(1.1); }
.user-details { min-width: 0; }
.user-name { font-size: 13px; font-weight: 500; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.user-role { font-size: 11px; color: var(--text-tertiary); }
.btn-logout {
  padding: 6px;
  border: 1px solid var(--border-light);
  border-radius: 6px;
  cursor: pointer;
  background: transparent;
  color: var(--text-secondary);
  transition: all var(--transition-smooth);
  display: flex;
  align-items: center;
  justify-content: center;
}
.btn-logout :deep(svg) { width: 16px; height: 16px; transition: transform var(--transition-spring); }
.btn-logout:hover { background: var(--bg-tertiary); color: var(--text-primary); }
.btn-logout:hover :deep(svg) { transform: rotate(180deg); }
.btn-logout:active { transform: scale(0.9); }
.main-content { flex: 1; overflow: hidden; display: flex; flex-direction: column; }

.sidebar-toggle {
  position: absolute;
  top: 50%;
  right: -12px;
  transform: translateY(-50%);
  width: 24px;
  height: 48px;
  border-radius: 12px;
  background: var(--bg-primary);
  border: 1px solid var(--border-light);
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  color: var(--text-tertiary);
  transition: all var(--transition-smooth);
  z-index: 10;
  opacity: 0;
}
.sidebar:hover .sidebar-toggle { opacity: 1; }
.sidebar-toggle:hover { background: var(--bg-tertiary); color: var(--text-primary); box-shadow: var(--shadow-md); }
.sidebar-toggle :deep(svg) { width: 12px; height: 12px; transition: transform var(--transition-smooth); }
.sidebar.collapsed .sidebar-toggle :deep(svg) { transform: rotate(180deg); }

/* Page transition */
.page-fade-enter-active {
  transition: opacity 0.3s ease, transform 0.3s cubic-bezier(0.4, 0, 0.2, 1);
}
.page-fade-leave-active {
  transition: opacity 0.2s ease, transform 0.2s ease;
}
.page-fade-enter-from {
  opacity: 0;
  transform: translateY(12px) scale(0.98);
}
.page-fade-leave-to {
  opacity: 0;
  transform: translateY(-8px);
}
</style>
