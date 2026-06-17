<template>
  <div class="page">
    <PageHeader title="文档管理" subtitle="上传和管理知识文档">
      <button class="btn btn-primary ripple" @click="triggerUpload">
        <svg-icon name="upload" />
        上传文档
      </button>
      <input type="file" ref="fileInput" @change="handleUpload" style="display:none" accept=".pdf,.docx,.txt,.md,.xlsx,.pptx,.csv">
    </PageHeader>
    <div class="doc-container">
      <div v-if="documents.length === 0" class="doc-empty">
        <div class="doc-empty-icon float"><svg-icon name="document" /></div>
        <div class="doc-empty-text">暂无文档，点击上方按钮上传</div>
      </div>
      <transition-group name="doc-list" tag="div" class="doc-list">
        <div v-for="(doc, i) in documents" :key="doc.id" class="doc-item" :style="{ animationDelay: i * 0.05 + 's' }">
          <div class="doc-icon"><svg-icon :name="getDocIcon(doc.file_type)" /></div>
          <div class="doc-info">
            <div class="doc-name">{{ doc.filename }}</div>
            <div class="doc-meta">
              <span>{{ doc.file_type.toUpperCase() }}</span>
              <span>{{ formatFileSize(doc.file_size) }}</span>
              <span>{{ doc.chunk_count }} 个文本块</span>
            </div>
          </div>
          <div class="doc-status" :class="doc.status">
            <span class="status-dot" :class="doc.status"></span>
            {{ doc.status === 'completed' ? '已完成' : doc.status === 'processing' ? '处理中' : '失败' }}
          </div>
          <div class="doc-actions">
            <button class="doc-action-btn ripple" @click="previewDoc(doc)" title="预览">
              <svg-icon name="eye" />
            </button>
            <button class="doc-action-btn ripple" @click="downloadDoc(doc)" title="下载">
              <svg-icon name="download" />
            </button>
            <button class="doc-delete ripple" @click="deleteDoc(doc.id)">
              <svg-icon name="trash" />
            </button>
          </div>
        </div>
      </transition-group>
    </div>

    <!-- Preview Modal -->
    <div v-if="showPreview" class="modal-overlay" @click.self="closePreview">
      <div class="modal modal-lg">
        <div class="modal-header">
          <h3 class="modal-title">{{ previewDocInfo?.filename }}</h3>
          <button class="modal-close" @click="closePreview">&times;</button>
        </div>
        <div class="modal-body preview-body">
          <iframe v-if="previewType === 'pdf'" :src="previewUrl" class="preview-iframe"></iframe>
          <pre v-else-if="previewType === 'text'" class="preview-text">{{ previewContent }}</pre>
          <div v-else class="preview-unsupported">{{ previewMessage }}</div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { documentApi } from '@/api'
import SvgIcon from '@/components/SvgIcon.vue'
import PageHeader from '@/components/PageHeader.vue'
import { DOC_ICON_MAP } from '@/utils/constants'
import { formatFileSize, parseError } from '@/utils/format'

const documents = ref([])
const fileInput = ref(null)

const showPreview = ref(false)
const previewType = ref('')
const previewUrl = ref('')
const previewContent = ref('')
const previewMessage = ref('')
const previewDocInfo = ref(null)

const closePreview = () => {
  if (previewUrl.value && previewType.value === 'pdf') {
    window.URL.revokeObjectURL(previewUrl.value)
  }
  showPreview.value = false
  previewType.value = ''
  previewUrl.value = ''
  previewContent.value = ''
  previewMessage.value = ''
  previewDocInfo.value = null
}

const triggerUpload = () => fileInput.value?.click()

const handleUpload = async (e) => {
  const file = e.target.files[0]
  if (!file) return
  const formData = new FormData()
  formData.append('file', file)
  try {
    await documentApi.upload(formData)
    await loadDocs()
  } catch (err) {
    alert('上传失败: ' + parseError(err))
  }
  e.target.value = ''
}

const loadDocs = async () => {
  try {
    const res = await documentApi.list()
    documents.value = res.data.documents
  } catch {}
}

const deleteDoc = async (id) => {
  if (!confirm('确定要删除此文档吗？')) return
  try {
    await documentApi.delete(id)
    await loadDocs()
  } catch {}
}

const previewDoc = async (doc) => {
  try {
    const res = await documentApi.preview(doc.id)
    previewDocInfo.value = doc
    if (res.data.type === 'pdf') {
      previewType.value = 'pdf'
      const dlRes = await documentApi.download(doc.id)
      const blobUrl = window.URL.createObjectURL(new Blob([dlRes.data], { type: 'application/pdf' }))
      previewUrl.value = blobUrl
    } else if (res.data.type === 'text') {
      previewType.value = 'text'
      previewContent.value = res.data.content
    } else {
      previewType.value = 'unsupported'
      previewMessage.value = res.data.message
    }
    showPreview.value = true
  } catch (err) {
    alert('预览失败: ' + parseError(err))
  }
}

const downloadDoc = async (doc) => {
  try {
    const res = await documentApi.download(doc.id)
    const url = window.URL.createObjectURL(new Blob([res.data]))
    const link = document.createElement('a')
    link.href = url
    link.setAttribute('download', doc.filename)
    document.body.appendChild(link)
    link.click()
    link.remove()
    window.URL.revokeObjectURL(url)
  } catch (err) {
    alert('下载失败: ' + parseError(err))
  }
}

const getDocIcon = (type) => DOC_ICON_MAP[type] || 'document'

onMounted(loadDocs)
</script>

<style scoped>
.page { flex: 1; display: flex; flex-direction: column; overflow: hidden; }
.page-header { padding: 24px 32px; border-bottom: 1px solid var(--border-light); display: flex; justify-content: space-between; align-items: flex-start; }
.page-title { font-size: 22px; font-weight: 700; }
.page-subtitle { font-size: 13px; color: var(--text-secondary); margin-top: 4px; }
.btn { padding: 10px 20px; border: none; border-radius: var(--radius-sm); font-size: 14px; font-weight: 500; cursor: pointer; display: inline-flex; align-items: center; gap: 8px; transition: all var(--transition-spring); }
.btn :deep(svg) { width: 16px; height: 16px; transition: transform var(--transition-spring); }
.btn-primary { background: var(--text-primary); color: #fff; }
.btn-primary:hover { background: var(--accent-dark); transform: translateY(-2px); box-shadow: var(--shadow-md); }
.btn-primary:hover :deep(svg) { transform: translateY(-2px); }
.btn-primary:active { transform: translateY(0) scale(0.97); }
.doc-container { flex: 1; overflow-y: auto; padding: 32px; }
.doc-empty { display: flex; flex-direction: column; align-items: center; justify-content: center; padding: 64px 0; color: var(--text-tertiary); }
.doc-empty-icon { margin-bottom: 16px; }
.doc-empty-icon :deep(svg) { width: 48px; height: 48px; color: var(--text-tertiary); }
.doc-empty-text { font-size: 14px; }

/* Doc list transitions */
.doc-list { display: flex; flex-direction: column; gap: 8px; }
.doc-list-enter-active { transition: all 0.4s cubic-bezier(0.34, 1.56, 0.64, 1); }
.doc-list-leave-active { transition: all 0.3s ease; }
.doc-list-enter-from { opacity: 0; transform: translateX(-20px) scale(0.95); }
.doc-list-leave-to { opacity: 0; transform: translateX(20px) scale(0.95); }
.doc-list-move { transition: transform 0.4s cubic-bezier(0.4, 0, 0.2, 1); }

.doc-item {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 16px 20px;
  background: var(--bg-secondary);
  border: 1px solid var(--border-light);
  border-radius: var(--radius-md);
  transition: all var(--transition-smooth);
  cursor: default;
}
.doc-item:hover { border-color: var(--accent-medium); box-shadow: var(--shadow-sm); transform: translateX(4px); }
.doc-icon { flex-shrink: 0; transition: transform var(--transition-spring); }
.doc-item:hover .doc-icon { transform: scale(1.1); }
.doc-icon :deep(svg) { width: 28px; height: 28px; color: var(--text-secondary); }
.doc-info { flex: 1; min-width: 0; }
.doc-name { font-size: 14px; font-weight: 500; margin-bottom: 4px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.doc-meta { display: flex; gap: 12px; font-size: 12px; color: var(--text-tertiary); }
.doc-meta span { transition: color var(--transition-smooth); }
.doc-status {
  padding: 4px 10px;
  border-radius: 12px;
  font-size: 11px;
  font-weight: 500;
  display: flex;
  align-items: center;
  gap: 6px;
  transition: all var(--transition-smooth);
}
.doc-status:hover { transform: scale(1.05); }
.status-dot { width: 6px; height: 6px; border-radius: 50%; }
.status-dot.completed { background: #16a34a; }
.status-dot.processing { background: #d97706; animation: pulse 1.5s ease-in-out infinite; }
.status-dot.failed { background: #dc2626; }
.doc-status.completed { background: #dcfce7; color: #16a34a; }
.doc-status.processing { background: #fef3c7; color: #d97706; }
.doc-status.failed { background: #fee2e2; color: #dc2626; }
.doc-actions { display: flex; gap: 4px; align-items: center; }
.doc-action-btn {
  padding: 8px;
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
.doc-action-btn :deep(svg) { width: 16px; height: 16px; transition: transform var(--transition-spring); }
.doc-action-btn:hover { background: var(--bg-tertiary); color: var(--text-primary); border-color: var(--accent-medium); }
.doc-action-btn:hover :deep(svg) { transform: scale(1.2); }
.doc-action-btn:active { transform: scale(0.9); }
.doc-delete {
  padding: 8px;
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
.doc-delete :deep(svg) { width: 16px; height: 16px; transition: transform var(--transition-spring); }
.doc-delete:hover { background: #fee2e2; color: var(--error); border-color: #fecaca; }
.doc-delete:hover :deep(svg) { transform: scale(1.2); }
.doc-delete:active { transform: scale(0.9); }

/* Preview Modal */
.modal-overlay {
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
  backdrop-filter: blur(4px);
}
.modal {
  background: var(--bg-secondary);
  border: 1px solid var(--border-light);
  border-radius: var(--radius-lg);
  width: 90%;
  max-width: 800px;
  max-height: 90vh;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}
.modal-lg { max-width: 900px; }
.modal-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 16px 20px;
  border-bottom: 1px solid var(--border-light);
}
.modal-title { font-size: 16px; font-weight: 600; }
.modal-close {
  background: none;
  border: none;
  font-size: 24px;
  color: var(--text-secondary);
  cursor: pointer;
  padding: 4px 8px;
  border-radius: 4px;
  transition: all var(--transition-smooth);
}
.modal-close:hover { background: var(--bg-tertiary); color: var(--text-primary); }
.modal-body { padding: 20px; overflow-y: auto; flex: 1; }
.preview-body { padding: 0; flex: 1; display: flex; flex-direction: column; }
.preview-iframe { width: 100%; height: 70vh; border: none; }
.preview-text {
  padding: 20px;
  font-size: 13px;
  line-height: 1.8;
  white-space: pre-wrap;
  word-break: break-word;
  max-height: 70vh;
  overflow-y: auto;
  color: var(--text-primary);
  background: var(--bg-tertiary);
  margin: 0;
}
.preview-unsupported {
  padding: 40px;
  text-align: center;
  color: var(--text-secondary);
  font-size: 14px;
}
</style>
