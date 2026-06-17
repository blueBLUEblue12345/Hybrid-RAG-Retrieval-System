<template>
  <div class="page">
    <PageHeader title="系统设置" subtitle="系统信息和运行状态" />
    <div class="settings-container">
      <div class="settings-section">
        <h3 class="section-title">系统信息</h3>
        <div class="info-grid">
          <div class="info-item">
            <div class="info-label">系统版本</div>
            <div class="info-value">RAG 对话系统 v2.0</div>
          </div>
          <div class="info-item">
            <div class="info-label">后端框架</div>
            <div class="info-value">FastAPI</div>
          </div>
          <div class="info-item">
            <div class="info-label">前端框架</div>
            <div class="info-value">Vue3 + Vite</div>
          </div>
          <div class="info-item">
            <div class="info-label">数据库</div>
            <div class="info-value">MySQL 8.0 + SQLAlchemy</div>
          </div>
          <div class="info-item">
            <div class="info-label">向量数据库</div>
            <div class="info-value">ChromaDB (本地持久化)</div>
          </div>
        </div>
      </div>

      <div class="settings-section">
        <h3 class="section-title">模型配置</h3>
        <div class="info-grid">
          <div class="info-item">
            <div class="info-label">LLM 提供商</div>
            <div class="info-value provider-badge dashscope">DashScope</div>
          </div>
          <div class="info-item">
            <div class="info-label">LLM 模型</div>
            <div class="info-value">qwen-plus</div>
          </div>
          <div class="info-item">
            <div class="info-label">向量嵌入提供商</div>
            <div class="info-value provider-badge dashscope">DashScope</div>
          </div>
          <div class="info-item">
            <div class="info-label">向量嵌入模型</div>
            <div class="info-value">text-embedding-v3 (1024维)</div>
          </div>
        </div>
      </div>

      <div class="settings-section">
        <h3 class="section-title">检索配置</h3>
        <div class="info-grid">
          <div class="info-item">
            <div class="info-label">检索策略</div>
            <div class="info-value">BM25 + 向量 + 关键词 (RRF融合)</div>
          </div>
          <div class="info-item">
            <div class="info-label">BM25 k1</div>
            <div class="info-value">1.5</div>
          </div>
          <div class="info-item">
            <div class="info-label">BM25 b</div>
            <div class="info-value">0.75</div>
          </div>
          <div class="info-item">
            <div class="info-label">RRF k</div>
            <div class="info-value">60</div>
          </div>
          <div class="info-item">
            <div class="info-label">最终返回文档数</div>
            <div class="info-value">5</div>
          </div>
          <div class="info-item">
            <div class="info-label">文本块大小</div>
            <div class="info-value">500 tokens</div>
          </div>
          <div class="info-item">
            <div class="info-label">重叠大小</div>
            <div class="info-value">50 tokens</div>
          </div>
        </div>
      </div>

      <div class="settings-section">
        <h3 class="section-title">服务状态</h3>
        <div class="status-grid">
          <div class="status-item" :class="healthStatus ? 'ok' : 'unknown'">
            <div class="status-dot"></div>
            <div>
              <div class="status-name">后端服务</div>
              <div class="status-desc">{{ healthStatus ? '运行中 (8000)' : '检测中...' }}</div>
            </div>
          </div>
          <div class="status-item ok">
            <div class="status-dot"></div>
            <div>
              <div class="status-name">前端服务</div>
              <div class="status-desc">运行中 (3000)</div>
            </div>
          </div>
          <div class="status-item" :class="djangoStatus ? 'ok' : 'unknown'">
            <div class="status-dot"></div>
            <div>
              <div class="status-name">Django 用户服务</div>
              <div class="status-desc">{{ djangoStatus ? '运行中 (8080)' : '未连接' }}</div>
            </div>
          </div>
        </div>
      </div>

      <div class="settings-section">
        <h3 class="section-title">支持的文件格式</h3>
        <div class="format-tags">
          <span class="format-tag" v-for="fmt in formats" :key="fmt">{{ fmt }}</span>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { healthApi } from '@/api'
import PageHeader from '@/components/PageHeader.vue'

const healthStatus = ref(false)
const djangoStatus = ref(false)
const formats = ['PDF', 'DOCX', 'TXT', 'Markdown', 'Excel (xlsx)', 'PPTX', 'CSV']

onMounted(async () => {
  try {
    await healthApi.check()
    healthStatus.value = true
  } catch {}
  try {
    const res = await fetch('http://localhost:8080/api/auth/login/', { method: 'GET' })
    djangoStatus.value = res.status === 405
  } catch {}
})
</script>

<style scoped>
.page { flex: 1; display: flex; flex-direction: column; overflow: hidden; }
.settings-container { flex: 1; overflow-y: auto; padding: 32px; display: flex; flex-direction: column; gap: 32px; }
.settings-section { background: var(--bg-secondary); border: 1px solid var(--border-light); border-radius: var(--radius-md); padding: 24px; }
.section-title { font-size: 16px; font-weight: 600; margin-bottom: 20px; padding-bottom: 12px; border-bottom: 1px solid var(--border-light); }
.info-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(280px, 1fr)); gap: 20px; }
.info-item { padding: 16px; background: var(--bg-primary); border-radius: var(--radius-sm); border: 1px solid var(--border-light); }
.info-label { font-size: 12px; color: var(--text-tertiary); margin-bottom: 6px; }
.info-value { font-size: 14px; font-weight: 500; }
.provider-badge { display: inline-block; padding: 2px 8px; border-radius: 4px; font-size: 12px; font-weight: 500; }
.provider-badge.dashscope { background: #dbeafe; color: #1d4ed8; }
.provider-badge.ollama { background: #dcfce7; color: #16a34a; }

.status-grid { display: flex; flex-direction: column; gap: 12px; }
.status-item { display: flex; align-items: center; gap: 12px; padding: 12px 16px; background: var(--bg-primary); border-radius: var(--radius-sm); border: 1px solid var(--border-light); }
.status-dot { width: 8px; height: 8px; border-radius: 50%; flex-shrink: 0; }
.status-item.ok .status-dot { background: #16a34a; box-shadow: 0 0 6px rgba(22, 163, 74, 0.4); }
.status-item.unknown .status-dot { background: #9ca3af; }
.status-item.error .status-dot { background: #dc2626; }
.status-name { font-size: 14px; font-weight: 500; }
.status-desc { font-size: 12px; color: var(--text-tertiary); }

.format-tags { display: flex; flex-wrap: wrap; gap: 8px; }
.format-tag { padding: 6px 14px; background: var(--bg-primary); border: 1px solid var(--border-light); border-radius: 20px; font-size: 13px; color: var(--text-secondary); }
</style>
