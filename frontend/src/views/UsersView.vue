<template>
  <div class="page">
    <PageHeader title="用户管理" subtitle="管理系统用户和权限">
      <button class="btn btn-primary" @click="showCreateDialog = true">
        <svg-icon name="user" /> 创建用户
      </button>
    </PageHeader>
    <div class="users-container">
      <div class="users-table">
        <table>
          <thead>
            <tr>
              <th>用户名</th>
              <th>邮箱</th>
              <th>角色</th>
              <th>状态</th>
              <th>注册时间</th>
              <th>操作</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="user in users" :key="user.id">
              <td>{{ user.username }}</td>
              <td>{{ user.email }}</td>
              <td>
                <select class="role-select" :value="user.role" @change="updateRole(user, $event.target.value)" :disabled="user.id === currentUserId">
                  <option value="admin">管理员</option>
                  <option value="user">普通用户</option>
                </select>
              </td>
              <td>
                <span class="status-badge" :class="user.is_active ? 'active' : 'inactive'" @click="toggleStatus(user)" :title="user.is_active ? '点击禁用' : '点击启用'">
                  {{ user.is_active ? '活跃' : '禁用' }}
                </span>
              </td>
              <td>{{ user.created_at }}</td>
              <td>
                <button class="btn-icon" @click="confirmDelete(user)" :disabled="user.id === currentUserId" :title="user.id === currentUserId ? '不能删除自己' : '删除用户'">
                  <svg-icon name="trash" />
                </button>
              </td>
            </tr>
          </tbody>
        </table>
        <div class="pagination" v-if="total > pageSize">
          <button class="btn-page" :disabled="page <= 1" @click="page--; loadUsers()">上一页</button>
          <span class="page-info">第 {{ page }} 页 / 共 {{ Math.ceil(total / pageSize) }} 页 ({{ total }} 用户)</span>
          <button class="btn-page" :disabled="page * pageSize >= total" @click="page++; loadUsers()">下一页</button>
        </div>
      </div>
    </div>

    <!-- 创建用户弹窗 -->
    <div class="modal-overlay" v-if="showCreateDialog" @click.self="showCreateDialog = false">
      <div class="modal">
        <h3>创建用户</h3>
        <div class="form-group">
          <label>用户名</label>
          <input class="form-input" v-model="createForm.username" placeholder="3-50个字符">
        </div>
        <div class="form-group">
          <label>邮箱</label>
          <input class="form-input" v-model="createForm.email" type="email" placeholder="邮箱地址">
        </div>
        <div class="form-group">
          <label>密码</label>
          <input class="form-input" v-model="createForm.password" type="password" placeholder="至少6个字符">
        </div>
        <div class="form-group">
          <label>角色</label>
          <select class="form-input" v-model="createForm.role">
            <option value="user">普通用户</option>
            <option value="admin">管理员</option>
          </select>
        </div>
        <div class="modal-actions">
          <button class="btn btn-secondary" @click="showCreateDialog = false">取消</button>
          <button class="btn btn-primary" @click="createUser" :disabled="creating">
            {{ creating ? '创建中...' : '创建' }}
          </button>
        </div>
      </div>
    </div>

    <!-- 删除确认弹窗 -->
    <div class="modal-overlay" v-if="deleteTarget" @click.self="deleteTarget = null">
      <div class="modal modal-sm">
        <h3>确认删除</h3>
        <p>确定要删除用户 <strong>{{ deleteTarget?.username }}</strong> 吗？此操作不可撤销。</p>
        <div class="modal-actions">
          <button class="btn btn-secondary" @click="deleteTarget = null">取消</button>
          <button class="btn btn-danger" @click="doDelete" :disabled="deleting">
            {{ deleting ? '删除中...' : '确认删除' }}
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { userApi } from '@/api'
import { useAuthStore } from '@/stores/auth'
import PageHeader from '@/components/PageHeader.vue'

const authStore = useAuthStore()
const currentUserId = computed(() => authStore.user?.user_id)

const users = ref([])
const total = ref(0)
const page = ref(1)
const pageSize = 20

const showCreateDialog = ref(false)
const createForm = ref({ username: '', email: '', password: '', role: 'user' })
const creating = ref(false)

const deleteTarget = ref(null)
const deleting = ref(false)

async function loadUsers() {
  try {
    const res = await userApi.list({ skip: (page.value - 1) * pageSize, limit: pageSize })
    users.value = res.data.users
    total.value = res.data.total
  } catch (e) {
    if (e.response?.status === 403) {
      users.value = []
    }
  }
}

async function createUser() {
  const { username, email, password } = createForm.value
  if (!username || !email || !password) return
  if (password.length < 6) return
  creating.value = true
  try {
    await userApi.create({ username, email, password })
    showCreateDialog.value = false
    createForm.value = { username: '', email: '', password: '', role: 'user' }
    page.value = 1
    await loadUsers()
  } catch (e) {
    alert(e.response?.data?.detail || '创建失败')
  } finally {
    creating.value = false
  }
}

async function updateRole(user, newRole) {
  try {
    await userApi.update(user.id, { role: newRole })
    user.role = newRole
  } catch (e) {
    alert(e.response?.data?.detail || '更新失败')
    await loadUsers()
  }
}

async function toggleStatus(user) {
  try {
    await userApi.update(user.id, { is_active: !user.is_active })
    user.is_active = !user.is_active
  } catch (e) {
    alert(e.response?.data?.detail || '更新失败')
  }
}

function confirmDelete(user) {
  if (user.id === currentUserId.value) return
  deleteTarget.value = user
}

async function doDelete() {
  if (!deleteTarget.value) return
  deleting.value = true
  try {
    await userApi.delete(deleteTarget.value.id)
    deleteTarget.value = null
    await loadUsers()
  } catch (e) {
    alert(e.response?.data?.detail || '删除失败')
  } finally {
    deleting.value = false
  }
}

onMounted(loadUsers)
</script>

<style scoped>
.page { flex: 1; display: flex; flex-direction: column; overflow: hidden; }
.users-container { flex: 1; overflow-y: auto; padding: 32px; }
.users-table { background: var(--bg-secondary); border: 1px solid var(--border-light); border-radius: var(--radius-md); overflow: hidden; }
table { width: 100%; border-collapse: collapse; }
thead { background: var(--bg-tertiary); }
th { padding: 12px 16px; text-align: left; font-size: 12px; font-weight: 600; color: var(--text-tertiary); text-transform: uppercase; letter-spacing: 0.5px; border-bottom: 1px solid var(--border-light); }
td { padding: 14px 16px; font-size: 14px; border-bottom: 1px solid var(--border-light); }
tr:last-child td { border-bottom: none; }
tr:hover td { background: var(--bg-tertiary); }
.role-select { padding: 4px 8px; border: 1px solid var(--border-light); border-radius: 4px; font-size: 12px; background: var(--bg-primary); color: var(--text-primary); cursor: pointer; }
.role-select:disabled { opacity: 0.5; cursor: not-allowed; }
.status-badge { padding: 3px 8px; border-radius: 4px; font-size: 11px; font-weight: 500; cursor: pointer; transition: opacity 0.2s; }
.status-badge:hover { opacity: 0.8; }
.status-badge.active { background: #dcfce7; color: #16a34a; }
.status-badge.inactive { background: #fee2e2; color: #dc2626; }
.btn-icon { padding: 4px; border: none; background: transparent; color: var(--text-tertiary); cursor: pointer; border-radius: 4px; transition: all 0.2s; display: inline-flex; }
.btn-icon:hover:not(:disabled) { color: #dc2626; background: #fee2e2; }
.btn-icon:disabled { opacity: 0.3; cursor: not-allowed; }
.btn-icon :deep(svg) { width: 16px; height: 16px; }
.pagination { display: flex; align-items: center; justify-content: center; gap: 16px; padding: 16px; }
.btn-page { padding: 6px 16px; border: 1px solid var(--border-light); border-radius: 6px; background: var(--bg-primary); color: var(--text-primary); cursor: pointer; font-size: 13px; }
.btn-page:disabled { opacity: 0.4; cursor: not-allowed; }
.page-info { font-size: 13px; color: var(--text-tertiary); }

/* Modal */
.modal-overlay { position: fixed; inset: 0; background: rgba(0,0,0,0.5); display: flex; align-items: center; justify-content: center; z-index: 100; }
.modal { background: var(--bg-secondary); border-radius: var(--radius-md); padding: 24px; width: 400px; max-width: 90vw; border: 1px solid var(--border-light); }
.modal-sm { width: 360px; }
.modal h3 { font-size: 16px; font-weight: 600; margin-bottom: 16px; }
.modal p { font-size: 14px; color: var(--text-secondary); margin-bottom: 20px; }
.form-group { margin-bottom: 16px; }
.form-group label { display: block; font-size: 13px; font-weight: 500; color: var(--text-secondary); margin-bottom: 6px; }
.form-input { width: 100%; padding: 10px 14px; border: 1px solid var(--border-light); border-radius: var(--radius-sm); font-size: 14px; background: var(--bg-primary); color: var(--text-primary); box-sizing: border-box; }
.form-input:focus { outline: none; border-color: var(--accent-medium); box-shadow: 0 0 0 3px rgba(99,99,102,0.1); }
.modal-actions { display: flex; justify-content: flex-end; gap: 12px; margin-top: 20px; }
.btn { padding: 10px 20px; border: none; border-radius: var(--radius-sm); font-size: 14px; font-weight: 500; cursor: pointer; transition: all 0.2s; display: inline-flex; align-items: center; gap: 6px; }
.btn:disabled { opacity: 0.5; cursor: not-allowed; }
.btn-primary { background: var(--text-primary); color: #fff; }
.btn-primary:hover:not(:disabled) { background: var(--accent-dark); transform: translateY(-1px); }
.btn-secondary { background: var(--bg-tertiary); color: var(--text-primary); }
.btn-secondary:hover:not(:disabled) { background: var(--border-medium); }
.btn-danger { background: #dc2626; color: #fff; }
.btn-danger:hover:not(:disabled) { background: #b91c1c; }
</style>
