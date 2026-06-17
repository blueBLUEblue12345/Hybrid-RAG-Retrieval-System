import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const routes = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/views/LoginView.vue'),
    meta: { guest: true },
  },
  {
    path: '/',
    component: () => import('@/views/Layout.vue'),
    meta: { requiresAuth: true },
    children: [
      { path: '', name: 'Chat', component: () => import('@/views/ChatView.vue') },
      { path: 'chat/:sessionId', name: 'ChatSession', component: () => import('@/views/ChatView.vue') },
      { path: 'history', name: 'History', component: () => import('@/views/HistoryView.vue') },
      { path: 'knowledge', name: 'Knowledge', component: () => import('@/views/KnowledgeView.vue') },
      { path: 'documents', name: 'Documents', component: () => import('@/views/DocumentsView.vue') },
      { path: 'retrieval', name: 'Retrieval', component: () => import('@/views/RetrievalView.vue') },
      { path: 'users', name: 'Users', component: () => import('@/views/UsersView.vue'), meta: { requiresAdmin: true } },
      { path: 'settings', name: 'Settings', component: () => import('@/views/SettingsView.vue'), meta: { requiresAdmin: true } },
    ],
  },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

router.beforeEach((to, from, next) => {
  const authStore = useAuthStore()
  const isAuthenticated = authStore.isLoggedIn

  if (to.meta.requiresAuth && !isAuthenticated) {
    next({ name: 'Login' })
  } else if (to.meta.guest && isAuthenticated) {
    next({ name: 'Chat' })
  } else if (to.meta.requiresAdmin && !authStore.isAdmin) {
    next({ name: 'Chat' })
  } else {
    next()
  }
})

export default router
