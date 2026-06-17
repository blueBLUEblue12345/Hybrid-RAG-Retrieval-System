<template>
  <div class="page">
    <div v-if="!selectedKB">
      <PageHeader title="知识库管理" subtitle="创建和管理您的知识库集合">
        <button class="btn btn-primary ripple" @click="showCreateModal = true">
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="12" y1="5" x2="12" y2="19"/><line x1="5" y1="12" x2="19" y2="12"/></svg>
          创建知识库
        </button>
      </PageHeader>
      <div class="kb-container">
        <div v-if="knowledgeBases.length === 0" class="kb-empty">
          <div class="kb-empty-icon"><svg-icon name="folder" /></div>
          <div class="kb-empty-text">暂无知识库，点击上方按钮创建</div>
        </div>
        <transition-group name="kb-grid" tag="div" class="kb-grid">
          <div v-for="(kb, i) in knowledgeBases" :key="kb.id" class="kb-card" :style="{ '--stagger': i * 0.06 + 's' }" @click="openKB(kb)">
            <div class="kb-card-shimmer"></div>
            <div class="kb-card-icon"><svg-icon name="folder" /></div>
            <div class="kb-card-title">{{ kb.name }}</div>
            <div class="kb-card-desc">{{ kb.description || '暂无描述' }}</div>
            <div class="kb-card-meta">
              <span class="meta-dot"></span>
              {{ kb.document_count || 0 }} 个文档
            </div>
            <div class="kb-card-actions">
              <button class="kb-action-btn ripple" @click.stop="deleteKB(kb.id)">
                <svg-icon name="trash" /> 删除
              </button>
            </div>
          </div>
        </transition-group>
      </div>
    </div>

    <div v-else class="kb-detail">
      <PageHeader :title="selectedKB.name" :subtitle="selectedKB.description || '知识库详情'">
        <button class="btn btn-secondary ripple" @click="selectedKB = null">
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="19" y1="12" x2="5" y2="12"/><polyline points="12 19 5 12 12 5"/></svg>
          返回
        </button>
        <button class="btn btn-primary ripple" @click="showAddDocModal = true">
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="12" y1="5" x2="12" y2="19"/><line x1="5" y1="12" x2="19" y2="12"/></svg>
          添加文档
        </button>
      </PageHeader>
      <div class="kb-doc-container">
        <div v-if="kbDocs.length === 0" class="kb-empty">
          <div class="kb-empty-icon"><svg-icon name="document" /></div>
          <div class="kb-empty-text">暂无文档，点击"添加文档"关联已有文档</div>
        </div>
        <div v-else class="kb-doc-list">
          <div v-for="doc in kbDocs" :key="doc.id" class="kb-doc-item">
            <div class="kb-doc-info">
              <div class="kb-doc-name">{{ doc.filename }}</div>
              <div class="kb-doc-meta">{{ doc.file_type }} · {{ formatFileSize(doc.file_size) }} · {{ formatTime(doc.created_at) }}</div>
            </div>
            <button class="kb-doc-remove ripple" @click="removeDoc(doc.id)">
              <svg-icon name="trash" /> 移除
            </button>
          </div>
        </div>
      </div>
    </div>

    <transition name="modal-fade">
      <div v-if="showCreateModal" class="modal-overlay" @click.self="showCreateModal = false">
        <div class="modal">
          <h3 class="modal-title">创建知识库</h3>
          <div class="modal-body">
            <div class="form-field">
              <label>知识库名称</label>
              <input type="text" class="form-input" v-model="newKB.name" placeholder="请输入知识库名称" @keyup.enter="createKB">
            </div>
            <div class="form-field">
              <label>描述（可选）</label>
              <textarea class="form-input" v-model="newKB.description" rows="3" placeholder="请输入描述"></textarea>
            </div>
          </div>
          <div class="modal-footer">
            <button class="btn btn-secondary" @click="showCreateModal = false">取消</button>
            <button class="btn btn-primary ripple" @click="createKB">创建</button>
          </div>
        </div>
      </div>
    </transition>

    <transition name="modal-fade">
      <div v-if="showAddDocModal" class="modal-overlay" @click.self="showAddDocModal = false">
        <div class="modal modal-lg">
          <h3 class="modal-title">添加文档到知识库</h3>
          <div class="modal-body">
            <div v-if="availableDocs.length === 0" class="add-doc-empty">
              <svg-icon name="document" />
              <p>暂无可用文档，请先上传文档</p>
            </div>
            <div v-else class="doc-select-list">
              <div v-for="doc in availableDocs" :key="doc.id" class="doc-select-item" :class="{ selected: selectedDocs.includes(doc.id) }" @click="toggleDoc(doc.id)">
                <div class="doc-select-check">
                  <svg v-if="selectedDocs.includes(doc.id)" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="20 6 9 17 4 12"/></svg>
                </div>
                <div class="doc-select-info">
                  <div class="doc-select-name">{{ doc.filename }}</div>
                  <div class="doc-select-meta">{{ doc.file_type }} · {{ formatFileSize(doc.file_size) }}</div>
                </div>
              </div>
            </div>
          </div>
          <div class="modal-footer">
            <button class="btn btn-secondary" @click="showAddDocModal = false">取消</button>
            <button class="btn btn-primary ripple" @click="addDocs" :disabled="selectedDocs.length === 0">添加 ({{ selectedDocs.length }})</button>
          </div>
        </div>
      </div>
    </transition>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import { knowledgeApi, documentApi } from '@/api'
import SvgIcon from '@/components/SvgIcon.vue'
import PageHeader from '@/components/PageHeader.vue'
import { parseError, formatFileSize, formatTime } from '@/utils/format'

const knowledgeBases = ref([])
const showCreateModal = ref(false)
const newKB = ref({ name: '', description: '' })
const selectedKB = ref(null)
const kbDocs = ref([])
const showAddDocModal = ref(false)
const selectedDocs = ref([])
const allDocs = ref([])

const availableDocs = computed(() => {
  const kbDocIds = kbDocs.value.map(d => d.id)
  return allDocs.value.filter(d => !kbDocIds.includes(d.id))
})

const loadKBs = async () => {
  try {
    const res = await knowledgeApi.list()
    knowledgeBases.value = res.data.knowledge_bases
  } catch {}
}

const loadAllDocs = async () => {
  try {
    const res = await documentApi.list()
    allDocs.value = res.data.documents
  } catch {}
}

const loadKBDocs = async (kbId) => {
  try {
    const res = await knowledgeApi.getDocs(kbId)
    kbDocs.value = res.data.documents
  } catch {}
}

const openKB = async (kb) => {
  selectedKB.value = kb
  await loadKBDocs(kb.id)
}

const createKB = async () => {
  if (!newKB.value.name.trim()) return
  try {
    await knowledgeApi.create(newKB.value)
    showCreateModal.value = false
    newKB.value = { name: '', description: '' }
    await loadKBs()
  } catch (err) {
    alert('创建失败: ' + parseError(err))
  }
}

const deleteKB = async (id) => {
  if (!confirm('确定要删除此知识库吗？')) return
  try {
    await knowledgeApi.delete(id)
    await loadKBs()
  } catch {}
}

const addDocs = async () => {
  if (!selectedKB.value || selectedDocs.value.length === 0) return
  const kbId = selectedKB.value.id
  try {
    for (const docId of selectedDocs.value) {
      try {
        await knowledgeApi.addDocument(kbId, docId)
      } catch (err) {
        // 409 = 文档已存在，跳过
        if (err.response?.status !== 409) throw err
      }
    }
    showAddDocModal.value = false
    selectedDocs.value = []
    await loadKBDocs(kbId)
    await loadKBs()
    // 同步更新详情页引用
    const kb = knowledgeBases.value.find(k => k.id === kbId)
    if (kb) selectedKB.value = kb
  } catch (err) {
    alert('添加失败: ' + parseError(err))
  }
}

const removeDoc = async (docId) => {
  if (!confirm('确定要移除此文档吗？')) return
  const kbId = selectedKB.value.id
  try {
    await knowledgeApi.removeDocument(kbId, docId)
    await loadKBDocs(kbId)
    await loadKBs()
    // 同步更新详情页引用
    const kb = knowledgeBases.value.find(k => k.id === kbId)
    if (kb) selectedKB.value = kb
  } catch {}
}

const toggleDoc = (docId) => {
  const idx = selectedDocs.value.indexOf(docId)
  if (idx >= 0) {
    selectedDocs.value.splice(idx, 1)
  } else {
    selectedDocs.value.push(docId)
  }
}

onMounted(() => {
  loadKBs()
  loadAllDocs()
})
</script>

<style scoped>
.page { flex: 1; display: flex; flex-direction: column; overflow: hidden; }
.kb-container { flex: 1; overflow-y: auto; padding: 32px; }
.kb-empty { display: flex; flex-direction: column; align-items: center; justify-content: center; padding: 64px 0; color: var(--text-tertiary); animation: fadeInUp 0.5s ease-out; }
.kb-empty-icon { margin-bottom: 16px; }
.kb-empty-icon :deep(svg) { width: 48px; height: 48px; color: var(--text-tertiary); }
.kb-empty-text { font-size: 14px; }
.kb-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(280px, 1fr)); gap: 16px; }
.kb-grid-enter-active { transition: all 0.5s cubic-bezier(0.34, 1.56, 0.64, 1); transition-delay: var(--stagger, 0s); }
.kb-grid-leave-active { transition: all 0.3s ease; }
.kb-grid-enter-from { opacity: 0; transform: translateY(24px) scale(0.92); }
.kb-grid-leave-to { opacity: 0; transform: scale(0.92); }
.kb-grid-move { transition: transform 0.4s cubic-bezier(0.4, 0, 0.2, 1); }
.kb-card { background: var(--bg-secondary); border: 1px solid var(--border-light); border-radius: var(--radius-md); padding: 24px; transition: all var(--transition-smooth); position: relative; overflow: hidden; cursor: pointer; }
.kb-card::before { content: ''; position: absolute; inset: 0; background: linear-gradient(135deg, rgba(255,255,255,0.03) 0%, transparent 50%); opacity: 0; transition: opacity var(--transition-smooth); }
.kb-card:hover::before { opacity: 1; }
.kb-card:hover { border-color: var(--accent-medium); box-shadow: var(--shadow-md), 0 0 0 1px rgba(99, 99, 102, 0.05); transform: translateY(-4px); }
.kb-card:active { transform: translateY(-2px) scale(0.99); }
.kb-card-shimmer { position: absolute; top: 0; left: -100%; width: 50%; height: 100%; background: linear-gradient(90deg, transparent, rgba(255,255,255,0.04), transparent); pointer-events: none; }
.kb-card:hover .kb-card-shimmer { animation: shimmer 1.5s ease-in-out; }
@keyframes shimmer { to { left: 150%; } }
.kb-card-icon { margin-bottom: 12px; transition: transform var(--transition-spring); }
.kb-card:hover .kb-card-icon { transform: scale(1.1) rotate(-5deg); }
.kb-card-icon :deep(svg) { width: 32px; height: 32px; color: var(--text-secondary); }
.kb-card-title { font-size: 16px; font-weight: 600; margin-bottom: 6px; }
.kb-card-desc { font-size: 13px; color: var(--text-secondary); margin-bottom: 12px; display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; }
.kb-card-meta { font-size: 12px; color: var(--text-tertiary); display: flex; align-items: center; gap: 6px; }
.meta-dot { width: 4px; height: 4px; border-radius: 50%; background: var(--text-tertiary); }
.kb-card-actions { position: absolute; top: 16px; right: 16px; opacity: 0; transform: translateX(8px); transition: all var(--transition-smooth); }
.kb-card:hover .kb-card-actions { opacity: 1; transform: translateX(0); }
.kb-action-btn { padding: 6px 12px; border: 1px solid var(--border-light); border-radius: 6px; font-size: 12px; cursor: pointer; background: var(--bg-secondary); color: var(--text-secondary); display: inline-flex; align-items: center; gap: 4px; transition: all var(--transition-smooth); }
.kb-action-btn:hover { background: rgba(239, 68, 68, 0.08); color: var(--error); border-color: rgba(239, 68, 68, 0.2); transform: scale(1.05); }
.kb-action-btn:active { transform: scale(0.95); }
.kb-action-btn :deep(svg) { width: 14px; height: 14px; }

.kb-detail { flex: 1; display: flex; flex-direction: column; overflow: hidden; }
.kb-doc-container { flex: 1; overflow-y: auto; padding: 32px; }
.kb-doc-list { display: flex; flex-direction: column; gap: 12px; }
.kb-doc-item { display: flex; align-items: center; justify-content: space-between; padding: 16px 20px; background: var(--bg-secondary); border: 1px solid var(--border-light); border-radius: var(--radius-sm); transition: all var(--transition-smooth); }
.kb-doc-item:hover { border-color: var(--accent-medium); transform: translateX(4px); }
.kb-doc-info { flex: 1; min-width: 0; }
.kb-doc-name { font-size: 14px; font-weight: 500; margin-bottom: 4px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.kb-doc-meta { font-size: 12px; color: var(--text-tertiary); }
.kb-doc-remove { padding: 6px 12px; border: 1px solid var(--border-light); border-radius: 6px; font-size: 12px; cursor: pointer; background: var(--bg-secondary); color: var(--text-secondary); display: inline-flex; align-items: center; gap: 4px; transition: all var(--transition-smooth); flex-shrink: 0; }
.kb-doc-remove:hover { background: rgba(239, 68, 68, 0.08); color: var(--error); border-color: rgba(239, 68, 68, 0.2); }
.kb-doc-remove :deep(svg) { width: 14px; height: 14px; }

.modal-fade-enter-active, .modal-fade-leave-active { transition: opacity 0.3s ease; }
.modal-fade-enter-from, .modal-fade-leave-to { opacity: 0; }
.modal-overlay { position: fixed; inset: 0; background: rgba(0,0,0,0.4); display: flex; align-items: center; justify-content: center; z-index: 100; backdrop-filter: blur(4px); }
.modal { background: var(--bg-primary); border-radius: var(--radius-lg); padding: 32px; width: 100%; max-width: 480px; box-shadow: var(--shadow-lg); animation: modalSlideIn 0.35s cubic-bezier(0.34, 1.56, 0.64, 1); }
.modal-lg { max-width: 560px; }
@keyframes modalSlideIn { from { opacity: 0; transform: translateY(20px) scale(0.95); } to { opacity: 1; transform: translateY(0) scale(1); } }
.modal-title { font-size: 18px; font-weight: 600; margin-bottom: 24px; }
.modal-body { display: flex; flex-direction: column; gap: 16px; margin-bottom: 24px; }
.modal-footer { display: flex; justify-content: flex-end; gap: 12px; }
.form-field { display: flex; flex-direction: column; gap: 8px; }
.form-field label { font-size: 13px; font-weight: 500; color: var(--text-secondary); }
.form-input { width: 100%; padding: 10px 14px; border: 1px solid var(--border-light); border-radius: var(--radius-sm); font-size: 14px; transition: all var(--transition-smooth); background: var(--bg-secondary); }
.form-input:focus { outline: none; border-color: var(--accent-medium); box-shadow: 0 0 0 3px rgba(99, 99, 102, 0.1); background: var(--bg-primary); }
textarea.form-input { resize: vertical; line-height: 1.5; }
.btn { padding: 10px 20px; border: none; border-radius: var(--radius-sm); font-size: 14px; font-weight: 500; cursor: pointer; display: inline-flex; align-items: center; gap: 8px; transition: all var(--transition-smooth); position: relative; overflow: hidden; }
.btn-primary { background: var(--text-primary); color: #fff; }
.btn-primary:hover:not(:disabled) { background: var(--accent-dark); transform: translateY(-2px) scale(1.02); box-shadow: var(--shadow-md); }
.btn-primary:active:not(:disabled) { transform: scale(0.96); }
.btn-primary:disabled { opacity: 0.5; cursor: not-allowed; }
.btn-secondary { background: var(--bg-tertiary); color: var(--text-primary); }
.btn-secondary:hover { background: var(--border-medium); transform: translateY(-1px); }
.ripple { position: relative; overflow: hidden; }
.ripple::after { content: ''; position: absolute; top: 50%; left: 50%; width: 0; height: 0; border-radius: 50%; background: rgba(255, 255, 255, 0.3); transform: translate(-50%, -50%); transition: width 0.6s ease, height 0.6s ease, opacity 0.6s ease; opacity: 0; }
.ripple:active::after { width: 200px; height: 200px; opacity: 0; }
@keyframes fadeInUp { from { opacity: 0; transform: translateY(20px); } to { opacity: 1; transform: translateY(0); } }

.add-doc-empty { display: flex; flex-direction: column; align-items: center; padding: 32px 0; color: var(--text-tertiary); }
.add-doc-empty :deep(svg) { width: 40px; height: 40px; margin-bottom: 12px; }
.add-doc-empty p { font-size: 14px; }

.doc-select-list { display: flex; flex-direction: column; gap: 8px; max-height: 400px; overflow-y: auto; }
.doc-select-item { display: flex; align-items: center; gap: 12px; padding: 12px 16px; border: 1px solid var(--border-light); border-radius: var(--radius-sm); cursor: pointer; transition: all var(--transition-smooth); }
.doc-select-item:hover { border-color: var(--accent-medium); background: rgba(99, 99, 102, 0.05); }
.doc-select-item.selected { border-color: var(--accent-medium); background: rgba(99, 99, 102, 0.08); }
.doc-select-check { flex-shrink: 0; width: 20px; height: 20px; border: 2px solid var(--border-medium); border-radius: 4px; display: flex; align-items: center; justify-content: center; transition: all var(--transition-smooth); }
.doc-select-item.selected .doc-select-check { background: var(--text-primary); border-color: var(--text-primary); }
.doc-select-item.selected .doc-select-check svg { color: #fff; }
.doc-select-info { flex: 1; min-width: 0; }
.doc-select-name { font-size: 14px; font-weight: 500; margin-bottom: 2px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.doc-select-meta { font-size: 12px; color: var(--text-tertiary); }
</style>
