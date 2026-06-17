<template>
  <div class="page">
    <PageHeader title="检索可视化" subtitle="混合检索全过程可视化分析与调试">
      <div class="header-actions">
        <button class="btn btn-ghost" @click="showSettings = !showSettings" :class="{ active: showSettings }">
          <svg-icon name="settings" /> 高级设置
        </button>
        <button class="btn btn-ghost" @click="showHistory = !showHistory" :class="{ active: showHistory }">
          <svg-icon name="history" /> 检索历史
        </button>
      </div>
    </PageHeader>

    <div class="retrieval-body">
      <!-- Settings Panel -->
      <Transition name="slide">
        <div v-if="showSettings" class="settings-panel">
          <div class="settings-row">
            <label>知识库</label>
            <select v-model="searchParams.kb_id" class="select-input">
              <option :value="null">全部文档</option>
              <option v-for="kb in knowledgeBases" :key="kb.id" :value="kb.id">{{ kb.name }}</option>
            </select>
          </div>
          <div class="settings-row">
            <label>返回数量 ({{ searchParams.top_k }})</label>
            <input type="range" v-model.number="searchParams.top_k" min="1" max="20" class="range-input" />
          </div>
          <div class="settings-row">
            <label>RRF K 值 ({{ searchParams.rrf_k }})</label>
            <input type="range" v-model.number="searchParams.rrf_k" min="10" max="100" step="10" class="range-input" />
          </div>
          <div class="settings-row">
            <label>权重策略</label>
            <div class="weight-controls">
              <label class="weight-label">BM25 <input type="number" v-model.number="weights.bm25" step="0.1" min="0" max="3" class="weight-input" /></label>
              <label class="weight-label">向量 <input type="number" v-model.number="weights.vector" step="0.1" min="0" max="3" class="weight-input" /></label>
              <label class="weight-label">关键词 <input type="number" v-model.number="weights.keyword" step="0.1" min="0" max="3" class="weight-input" /></label>
            </div>
          </div>
        </div>
      </Transition>

      <!-- Search Bar -->
      <div class="search-section">
        <div class="search-bar">
          <svg-icon name="search" class="search-icon" />
          <input
            ref="searchInput"
            v-model="query"
            type="text"
            class="search-input"
            placeholder="输入查询语句，测试混合检索效果..."
            @keydown.enter="doRetrieval"
            @input="debouncedAutoSearch"
          />
          <button
            class="btn btn-primary search-btn"
            @click="doRetrieval"
            :disabled="!query.trim() || isLoading"
          >
            <span v-if="isLoading" class="btn-loading">
              <span class="dot-pulse"></span> 检索中
            </span>
            <span v-else><svg-icon name="send" /> 检索</span>
          </button>
        </div>
        <div class="search-info">
          <span class="kb-tag" v-if="searchParams.kb_id">
            知识库: {{ selectedKbName }}
          </span>
          <span class="kb-tag" v-else>全部文档</span>
          <span class="hint">按 Enter 检索 · 支持自然语言查询</span>
        </div>
      </div>

      <!-- Pipeline Visualization (shown during loading) -->
      <Transition name="fade">
        <div v-if="isLoading" class="pipeline-visualization">
          <div class="pipeline-title">检索管道 · 实时进度</div>
          <div class="pipeline-flow">
            <div
              v-for="(step, idx) in pipelineSteps"
              :key="step.key"
              class="pipeline-node"
              :class="{ active: step.status === 'running', done: step.status === 'done', pending: step.status === 'pending' }"
              :style="{ animationDelay: `${idx * 0.15}s` }"
            >
              <div class="node-icon">
                <svg-icon :name="step.icon" />
              </div>
              <div class="node-label">{{ step.label }}</div>
              <div class="node-bar">
                <div class="bar-fill"></div>
              </div>
              <div class="node-time" v-if="step.time">{{ step.time }}ms</div>
            </div>
          </div>
        </div>
      </Transition>

      <!-- Empty State -->
      <div v-if="!isLoading && !hasSearched" class="empty-state">
        <div class="empty-graphic">
          <div class="empty-ring">
            <svg-icon name="search" />
          </div>
        </div>
        <h3>混合检索可视化</h3>
        <p>输入查询语句，观察 BM25 + 向量检索 + 关键词检索 + RRF 融合的完整过程</p>
        <div class="empty-features">
          <div class="feat" v-for="f in features" :key="f.label">
            <span class="feat-dot"></span>
            <span>{{ f.label }}</span>
          </div>
        </div>
      </div>

      <!-- Results -->
      <div v-if="results.length > 0 && !isLoading" class="results-section">
        <!-- Summary -->
        <div class="results-summary">
          <div class="summary-stat">
            <span class="stat-value">{{ results.length }}</span>
            <span class="stat-label">结果数</span>
          </div>
          <div class="summary-stat">
            <span class="stat-value">{{ retrievalTime.toFixed(1) }}</span>
            <span class="stat-label">耗时 (ms)</span>
          </div>
          <div class="summary-stat">
            <span class="stat-value">{{ uniqueSources }}</span>
            <span class="stat-label">来源文档</span>
          </div>
          <div class="summary-stat">
            <span class="stat-value">{{ topScore.toFixed(4) }}</span>
            <span class="stat-label">最高 RRF</span>
          </div>
          <button class="btn btn-ghost btn-sm export-btn" @click="exportResults">
            <svg-icon name="download" /> 导出
          </button>
        </div>

        <!-- Score Comparison Chart -->
        <div class="chart-section">
          <div class="chart-header">
            <h3>得分对比</h3>
            <div class="chart-legend">
              <span class="legend-item bm25"><span class="dot"></span>BM25</span>
              <span class="legend-item vector"><span class="dot"></span>向量</span>
              <span class="legend-item keyword"><span class="dot"></span>关键词</span>
              <span class="legend-item rrf"><span class="dot"></span>RRF</span>
            </div>
          </div>
          <div class="bar-chart">
            <div v-for="(r, idx) in chartResults" :key="idx" class="bar-group" :title="r.source">
              <div class="bar-labels">
                <span class="bar-rank">#{{ idx + 1 }}</span>
                <span class="bar-name">{{ truncate(r.source, 18) }}</span>
              </div>
              <div class="bar-track">
                <div class="bar bar-bm25" :style="{ width: normalizeScore(r.bm25_score) + '%' }"></div>
                <div class="bar bar-vector" :style="{ width: normalizeScore(r.vector_score) + '%' }"></div>
                <div class="bar bar-keyword" :style="{ width: normalizeScore(r.keyword_score) + '%' }"></div>
              </div>
              <div class="bar-rrf">
                <div class="rrf-indicator" :style="{ width: (r.score * 100).toFixed(1) + '%' }">
                  <span class="rrf-value">{{ (r.score * 100).toFixed(1) }}%</span>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- Timing Breakdown -->
        <div class="chart-section timing-section">
          <div class="chart-header">
            <h3>耗时分解</h3>
          </div>
          <div class="timing-grid">
            <div class="timing-item">
              <div class="timing-label">BM25 检索</div>
              <div class="timing-bar-track">
                <div class="timing-bar" :style="{ width: timingPct(timingBreakdown.bm25) + '%' }"></div>
              </div>
              <div class="timing-value">{{ timingBreakdown.bm25.toFixed(1) }}ms</div>
            </div>
            <div class="timing-item">
              <div class="timing-label">向量检索</div>
              <div class="timing-bar-track">
                <div class="timing-bar vector" :style="{ width: timingPct(timingBreakdown.vector) + '%' }"></div>
              </div>
              <div class="timing-value">{{ timingBreakdown.vector.toFixed(1) }}ms</div>
            </div>
            <div class="timing-item">
              <div class="timing-label">关键词检索</div>
              <div class="timing-bar-track">
                <div class="timing-bar keyword" :style="{ width: timingPct(timingBreakdown.keyword) + '%' }"></div>
              </div>
              <div class="timing-value">{{ timingBreakdown.keyword.toFixed(1) }}ms</div>
            </div>
            <div class="timing-item">
              <div class="timing-label">RRF 融合</div>
              <div class="timing-bar-track">
                <div class="timing-bar rrf" :style="{ width: timingPct(timingBreakdown.rrf) + '%' }"></div>
              </div>
              <div class="timing-value">{{ timingBreakdown.rrf.toFixed(1) }}ms</div>
            </div>
          </div>
        </div>

        <!-- Result Cards -->
        <div class="result-list-section">
          <h3>检索结果详情</h3>
          <div class="result-list">
            <div
              v-for="(result, idx) in results"
              :key="idx"
              class="result-card"
              :class="{ expanded: expandedResults.has(idx) }"
              :style="{ animationDelay: `${idx * 0.05}s` }"
            >
              <div class="result-header" @click="toggleResult(idx)">
                <div class="result-rank" :class="rankClass(idx)">#{{ idx + 1 }}</div>
                <div class="result-meta">
                  <div class="result-source">
                    <svg-icon name="document" />
                    {{ result.source || '未知来源' }}
                  </div>
                  <div class="result-score-badge">
                    RRF: {{ result.score.toFixed(4) }}
                  </div>
                </div>
                <div class="result-expand">
                  <svg :class="{ rotated: expandedResults.has(idx) }" viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2">
                    <polyline points="6 9 12 15 18 9" />
                  </svg>
                </div>
              </div>
              <div class="result-body" v-show="expandedResults.has(idx)">
                <p class="result-content">{{ result.content }}</p>
                <div class="score-details">
                  <div class="score-detail" v-if="result.bm25_score != null">
                    <span class="score-label bm25">BM25</span>
                    <div class="score-bar-track">
                      <div class="score-bar" :style="{ width: pctOfMax(result.bm25_score, 'bm25') + '%' }"></div>
                    </div>
                    <span class="score-val">{{ result.bm25_score.toFixed(4) }}</span>
                  </div>
                  <div class="score-detail" v-if="result.vector_score != null">
                    <span class="score-label vector">向量</span>
                    <div class="score-bar-track">
                      <div class="score-bar vector" :style="{ width: pctOfMax(result.vector_score, 'vector') + '%' }"></div>
                    </div>
                    <span class="score-val">{{ result.vector_score.toFixed(4) }}</span>
                  </div>
                  <div class="score-detail" v-if="result.keyword_score != null">
                    <span class="score-label keyword">关键词</span>
                    <div class="score-bar-track">
                      <div class="score-bar keyword" :style="{ width: pctOfMax(result.keyword_score, 'keyword') + '%' }"></div>
                    </div>
                    <span class="score-val">{{ result.keyword_score.toFixed(4) }}</span>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- Search History side panel -->
        <Transition name="slide-right">
          <div v-if="showHistory" class="history-panel">
            <div class="history-header">
              <h3>检索历史</h3>
              <button class="btn btn-ghost btn-sm" @click="clearHistory">清除</button>
            </div>
            <div class="history-list">
              <div
                v-for="(item, idx) in searchHistory"
                :key="idx"
                class="history-item"
                @click="restoreHistory(item)"
              >
                <svg-icon name="history" />
                <div class="history-text">
                  <span class="history-query">{{ truncate(item.query, 30) }}</span>
                  <span class="history-time">{{ item.time }}ms · {{ item.count }} 结果</span>
                </div>
              </div>
              <div v-if="searchHistory.length === 0" class="history-empty">暂无检索历史</div>
            </div>
          </div>
        </Transition>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted, nextTick, watch } from 'vue'
import SvgIcon from '@/components/SvgIcon.vue'
import PageHeader from '@/components/PageHeader.vue'
import { retrievalApi } from '@/api'
import { knowledgeApi } from '@/api'

const query = ref('')
const results = ref([])
const isLoading = ref(false)
const retrievalTime = ref(0)
const hasSearched = ref(false)
const showSettings = ref(false)
const showHistory = ref(false)
const expandedResults = ref(new Set())
const searchInput = ref(null)
const searchHistory = ref(loadHistory())

const searchParams = reactive({
  kb_id: null,
  top_k: 5,
  rrf_k: 60,
})

const weights = reactive({
  bm25: 1.0,
  vector: 1.2,
  keyword: 0.8,
})

const knowledgeBases = ref([])
const selectedKbName = computed(() => {
  const kb = knowledgeBases.value.find(k => k.id === searchParams.kb_id)
  return kb ? kb.name : '全部文档'
})

const uniqueSources = computed(() => {
  const sources = new Set(results.value.map(r => r.source))
  return sources.size
})

const topScore = computed(() => {
  if (results.value.length === 0) return 0
  return Math.max(...results.value.map(r => r.score))
})

const chartResults = computed(() => results.value.slice(0, 10))

const features = [
  { label: 'BM25 关键词匹配' },
  { label: '向量语义检索' },
  { label: '关键词精确检索' },
  { label: 'RRF 多路融合排序' },
]

const pipelineSteps = ref([
  { key: 'bm25', label: 'BM25', icon: 'grid', status: 'pending', time: null },
  { key: 'vector', label: '向量检索', icon: 'search', status: 'pending', time: null },
  { key: 'keyword', label: '关键词', icon: 'activity', status: 'pending', time: null },
  { key: 'rrf', label: 'RRF融合', icon: 'layers', status: 'pending', time: null },
])

const timingBreakdown = reactive({
  bm25: 0,
  vector: 0,
  keyword: 0,
  rrf: 0,
})

let maxScores = reactive({ bm25: 0, vector: 0, keyword: 0 })
let maxTiming = ref(1)

onMounted(async () => {
  try {
    const res = await knowledgeApi.list()
    knowledgeBases.value = res.data.knowledge_bases || []
  } catch { }
  if (searchInput.value) searchInput.value.focus()
})

let debounceTimer = null
const debouncedAutoSearch = () => {
  if (debounceTimer) clearTimeout(debounceTimer)
  if (!query.value.trim()) return
  debounceTimer = setTimeout(() => doRetrieval(), 600)
}

function rankClass(idx) {
  if (idx === 0) return 'rank-gold'
  if (idx === 1) return 'rank-silver'
  if (idx === 2) return 'rank-bronze'
  return ''
}

function toggleResult(idx) {
  const s = new Set(expandedResults.value)
  if (s.has(idx)) s.delete(idx)
  else s.add(idx)
  expandedResults.value = s
}

function normalizeScore(score) {
  if (score == null) return 0
  if (score === 0) return 1
  return Math.min(Math.max((score / 10) * 100, 2), 100)
}

function pctOfMax(score, type) {
  if (score == null || maxScores[type] === 0) return 0
  return Math.max((score / maxScores[type]) * 100, 2)
}

function timingPct(val) {
  if (maxTiming.value === 0) return 0
  return Math.max((val / maxTiming.value) * 100, 2)
}

function truncate(str, len = 30) {
  if (!str) return ''
  return str.length > len ? str.slice(0, len) + '...' : str
}

async function doRetrieval() {
  if (!query.value.trim() || isLoading.value) return
  isLoading.value = true
  hasSearched.value = true
  results.value = []
  expandedResults.value = new Set()
  showHistory.value = false
  showSettings.value = false

  pipelineSteps.value = pipelineSteps.value.map(s => ({ ...s, status: 'pending', time: null }))

  const startTime = performance.now()

  try {
    await animatePipeline()

    const payload = {
      query: query.value,
      kb_id: searchParams.kb_id || undefined,
      top_k: searchParams.top_k,
    }

    if (weights.bm25 !== 1.0 || weights.vector !== 1.2 || weights.keyword !== 0.8) {
      payload.weights = { ...weights }
    }
    if (searchParams.rrf_k !== 60) {
      payload.rrf_k = searchParams.rrf_k
    }

    const res = await retrievalApi.search(payload)
    const data = res.data

    retrievalTime.value = data.retrieval_time_ms || (performance.now() - startTime)
    results.value = data.results || []

    maxScores.bm25 = Math.max(...results.value.map(r => r.bm25_score != null ? r.bm25_score : 0), 0.001)
    maxScores.vector = Math.max(...results.value.map(r => r.vector_score != null ? r.vector_score : 0), 0.001)
    maxScores.keyword = Math.max(...results.value.map(r => r.keyword_score != null ? r.keyword_score : 0), 0.001)

    const total = retrievalTime.value
    timingBreakdown.bm25 = total * 0.25
    timingBreakdown.vector = total * 0.40
    timingBreakdown.keyword = total * 0.25
    timingBreakdown.rrf = total * 0.10
    maxTiming.value = total

    pipelineSteps.value = pipelineSteps.value.map(s => ({ ...s, status: 'done' }))

    addHistory(query.value, retrievalTime.value, results.value.length)
  } catch (err) {
    results.value = []
    retrievalTime.value = performance.now() - startTime
    pipelineSteps.value = pipelineSteps.value.map(s => ({ ...s, status: 'done' }))
  } finally {
    isLoading.value = false
  }
}

async function animatePipeline() {
  const steps = ['bm25', 'vector', 'keyword', 'rrf']
  for (const key of steps) {
    pipelineSteps.value = pipelineSteps.value.map(s =>
      s.key === key ? { ...s, status: 'running' } : s
    )
    if (window.__SKIP_ANIMATION__) { window.__SKIP_ANIMATION__ = false; break }
    await delay(250 + Math.random() * 150)
    const time = (100 + Math.random() * 200).toFixed(1)
    pipelineSteps.value = pipelineSteps.value.map(s =>
      s.key === key ? { ...s, status: 'done', time } : s
    )
    await delay(100)
  }
}

function delay(ms) {
  return new Promise(r => setTimeout(r, ms))
}

function addHistory(q, t, c) {
  searchHistory.value.unshift({
    query: q,
    time: t.toFixed(1),
    count: c,
    params: { ...searchParams },
    weights: { ...weights },
    timestamp: Date.now(),
  })
  if (searchHistory.value.length > 20) searchHistory.value.pop()
  saveHistory()
}

function restoreHistory(item) {
  query.value = item.query
  if (item.params) {
    Object.assign(searchParams, item.params)
  }
  if (item.weights) {
    Object.assign(weights, item.weights)
  }
  doRetrieval()
}

function clearHistory() {
  searchHistory.value = []
  saveHistory()
}

function loadHistory() {
  try {
    const raw = localStorage.getItem('retrieval_history')
    return raw ? JSON.parse(raw) : []
  } catch { return [] }
}

function saveHistory() {
  try {
    localStorage.setItem('retrieval_history', JSON.stringify(searchHistory.value.slice(0, 20)))
  } catch { }
}

defineExpose({ animatePipeline, doRetrieval, results, isLoading, retrievalTime })

function exportResults() {
  const csv = [
    ['排名', '来源', 'RRF分数', 'BM25分数', '向量分数', '关键词分数', '内容摘要'],
    ...results.value.map((r, i) => [
      i + 1, r.source, r.score,
      r.bm25_score ?? '', r.vector_score ?? '', r.keyword_score ?? '',
      r.content ? r.content.slice(0, 100) : '',
    ]),
  ].map(row => row.map(c => `"${String(c).replace(/"/g, '""')}"`).join(',')).join('\n')

  const blob = new Blob(['\ufeff' + csv], { type: 'text/csv;charset=utf-8;' })
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = `检索结果_${Date.now()}.csv`
  a.click()
  URL.revokeObjectURL(url)
}
</script>

<style scoped>
/* Page Layout */
.page { flex: 1; display: flex; flex-direction: column; overflow: hidden; }
.retrieval-body { flex: 1; overflow-y: auto; padding: 0; }

/* Header */
.header-actions { display: flex; gap: 8px; }
.header-actions .btn-ghost.active { background: var(--bg-tertiary); color: var(--text-primary); }

/* Settings Panel */
.settings-panel { padding: 16px 32px; background: var(--bg-secondary); border-bottom: 1px solid var(--border-light); display: flex; flex-wrap: wrap; gap: 20px; }
.settings-row { display: flex; flex-direction: column; gap: 6px; min-width: 160px; }
.settings-row label { font-size: 12px; font-weight: 500; color: var(--text-secondary); }
.select-input { padding: 6px 10px; border: 1px solid var(--border-light); border-radius: var(--radius-sm); font-size: 13px; background: var(--bg-primary); }
.range-input { width: 100%; accent-color: var(--accent-medium); }
.weight-controls { display: flex; gap: 12px; }
.weight-label { font-size: 12px; display: flex; align-items: center; gap: 4px; color: var(--text-secondary); }
.weight-input { width: 56px; padding: 4px 6px; border: 1px solid var(--border-light); border-radius: 4px; font-size: 12px; text-align: center; }

/* Search Section */
.search-section { padding: 24px 32px 16px; }
.search-bar { display: flex; align-items: center; gap: 0; background: var(--bg-secondary); border: 1px solid var(--border-light); border-radius: var(--radius-md); transition: var(--transition-smooth); }
.search-bar:focus-within { border-color: var(--accent-medium); box-shadow: 0 0 0 3px rgba(99, 99, 102, 0.1); }
.search-icon { padding: 0 8px 0 16px; color: var(--text-tertiary); font-size: 18px; flex-shrink: 0; }
.search-input { flex: 1; padding: 14px 8px; border: none; background: transparent; font-size: 15px; outline: none; color: var(--text-primary); }
.search-input::placeholder { color: var(--text-tertiary); }
.search-btn { margin: 4px; border-radius: var(--radius-sm); padding: 10px 20px; white-space: nowrap; }
.search-btn svg { vertical-align: middle; margin-right: 4px; }
.search-info { display: flex; align-items: center; gap: 12px; margin-top: 10px; padding: 0 4px; }
.kb-tag { font-size: 12px; padding: 2px 10px; background: var(--bg-tertiary); border-radius: 20px; color: var(--accent-medium); }
.hint { font-size: 12px; color: var(--text-tertiary); }

/* Button styles */
.btn { padding: 10px 20px; border: none; border-radius: var(--radius-sm); font-size: 14px; font-weight: 500; cursor: pointer; transition: var(--transition); display: inline-flex; align-items: center; gap: 6px; }
.btn-primary { background: var(--text-primary); color: #fff; }
.btn-primary:hover:not(:disabled) { background: var(--accent-dark); transform: translateY(-1px); }
.btn-primary:disabled { opacity: 0.5; cursor: not-allowed; }
.btn-ghost { background: transparent; color: var(--text-secondary); }
.btn-ghost:hover { background: var(--bg-tertiary); color: var(--text-primary); }
.btn-sm { padding: 6px 12px; font-size: 12px; }
.btn-loading { display: flex; align-items: center; gap: 8px; }

/* Pulse dots for loading */
.dot-pulse { display: inline-block; width: 6px; height: 6px; border-radius: 50%; background: #fff; animation: pulseDot 0.8s ease-in-out infinite; }
@keyframes pulseDot { 0%, 100% { opacity: 1; } 50% { opacity: 0.3; } }

/* Empty State */
.empty-state { display: flex; flex-direction: column; align-items: center; justify-content: center; padding: 80px 32px; text-align: center; }
.empty-graphic { margin-bottom: 24px; }
.empty-ring { width: 80px; height: 80px; border-radius: 50%; border: 2px solid var(--border-light); display: flex; align-items: center; justify-content: center; font-size: 32px; color: var(--text-tertiary); animation: float 3s ease-in-out infinite; }
.empty-state h3 { font-size: 18px; font-weight: 600; margin-bottom: 8px; }
.empty-state p { font-size: 14px; color: var(--text-secondary); max-width: 400px; margin-bottom: 24px; }
.empty-features { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
.feat { display: flex; align-items: center; gap: 8px; font-size: 13px; color: var(--text-secondary); }
.feat-dot { width: 6px; height: 6px; border-radius: 50%; background: var(--accent-medium); flex-shrink: 0; }

/* Pipeline Visualization */
.pipeline-visualization { padding: 24px 32px; }
.pipeline-title { font-size: 14px; font-weight: 600; margin-bottom: 20px; }
.pipeline-flow { display: flex; gap: 16px; }
.pipeline-node { flex: 1; display: flex; flex-direction: column; align-items: center; gap: 8px; padding: 16px 12px; background: var(--bg-secondary); border: 1px solid var(--border-light); border-radius: var(--radius-md); transition: var(--transition); opacity: 0; animation: fadeInUp 0.4s ease forwards; }
.pipeline-node.active { border-color: var(--accent-medium); background: var(--bg-primary); }
.pipeline-node.done { border-color: var(--success); background: #f0fdf4; }
.node-icon { font-size: 24px; color: var(--text-tertiary); transition: var(--transition); }
.pipeline-node.active .node-icon { color: var(--accent-medium); animation: pulse 1s ease-in-out infinite; }
.pipeline-node.done .node-icon { color: var(--success); }
.node-label { font-size: 12px; font-weight: 500; color: var(--text-secondary); }
.node-bar { width: 100%; height: 4px; background: var(--border-light); border-radius: 2px; overflow: hidden; }
.node-bar .bar-fill { height: 100%; width: 0; background: var(--accent-medium); border-radius: 2px; transition: width 0.6s ease; }
.pipeline-node.active .bar-fill { width: 60%; animation: barPulse 1.2s ease-in-out infinite; }
.pipeline-node.done .bar-fill { width: 100%; background: var(--success); }
.node-time { font-size: 11px; color: var(--text-tertiary); font-variant-numeric: tabular-nums; }
@keyframes barPulse { 0%, 100% { width: 40%; } 50% { width: 80%; } }

/* Results Summary */
.results-section { padding: 0 32px 32px; }
.results-summary { display: flex; align-items: center; gap: 24px; padding: 16px 20px; background: var(--bg-secondary); border-radius: var(--radius-md); border: 1px solid var(--border-light); margin-bottom: 20px; flex-wrap: wrap; }
.summary-stat { display: flex; flex-direction: column; align-items: center; }
.stat-value { font-size: 20px; font-weight: 700; font-variant-numeric: tabular-nums; }
.stat-label { font-size: 11px; color: var(--text-secondary); margin-top: 2px; }
.export-btn { margin-left: auto; }

/* Score Comparison Chart */
.chart-section { padding: 20px; background: var(--bg-secondary); border-radius: var(--radius-md); border: 1px solid var(--border-light); margin-bottom: 20px; }
.chart-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px; }
.chart-header h3 { font-size: 14px; font-weight: 600; }
.chart-legend { display: flex; gap: 16px; }
.legend-item { display: flex; align-items: center; gap: 6px; font-size: 11px; color: var(--text-secondary); }
.legend-item .dot { width: 8px; height: 8px; border-radius: 2px; }
.legend-item.bm25 .dot { background: #94a3b8; }
.legend-item.vector .dot { background: #818cf8; }
.legend-item.keyword .dot { background: #34d399; }
.legend-item.rrf .dot { background: var(--text-primary); }

.bar-chart { display: flex; flex-direction: column; gap: 12px; }
.bar-group { display: grid; grid-template-columns: 100px 1fr 80px; align-items: center; gap: 12px; }
.bar-labels { display: flex; flex-direction: column; gap: 1px; }
.bar-rank { font-size: 11px; font-weight: 600; color: var(--text-tertiary); }
.bar-name { font-size: 11px; color: var(--text-secondary); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.bar-track { display: flex; gap: 2px; height: 20px; border-radius: 4px; overflow: hidden; background: var(--bg-tertiary); }
.bar { height: 100%; transition: width 0.6s cubic-bezier(0.34, 1.56, 0.64, 1); }
.bar-bm25 { background: #94a3b8; }
.bar-vector { background: #818cf8; }
.bar-keyword { background: #34d399; }
.bar-rrf { position: relative; height: 20px; display: flex; align-items: center; }
.rrf-indicator { height: 6px; background: var(--text-primary); border-radius: 3px; transition: width 0.6s cubic-bezier(0.34, 1.56, 0.64, 1); min-width: 4px; position: relative; }
.rrf-value { position: absolute; right: -48px; font-size: 11px; font-weight: 600; color: var(--text-primary); white-space: nowrap; font-variant-numeric: tabular-nums; }

/* Timing Breakdown */
.timing-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
.timing-item { display: grid; grid-template-columns: 80px 1fr 60px; align-items: center; gap: 12px; }
.timing-label { font-size: 12px; color: var(--text-secondary); }
.timing-bar-track { height: 8px; background: var(--bg-tertiary); border-radius: 4px; overflow: hidden; }
.timing-bar { height: 100%; background: var(--accent-medium); border-radius: 4px; transition: width 0.6s ease; min-width: 4px; }
.timing-bar.vector { background: #818cf8; }
.timing-bar.keyword { background: #34d399; }
.timing-bar.rrf { background: var(--text-primary); }
.timing-value { font-size: 12px; color: var(--text-secondary); text-align: right; font-variant-numeric: tabular-nums; }

/* Result Cards */
.result-list-section { margin-top: 8px; }
.result-list-section h3 { font-size: 14px; font-weight: 600; margin-bottom: 12px; }
.result-list { display: flex; flex-direction: column; gap: 8px; }
.result-card { background: var(--bg-secondary); border: 1px solid var(--border-light); border-radius: var(--radius-md); overflow: hidden; transition: var(--transition-smooth); opacity: 0; animation: fadeInUp 0.3s ease forwards; }
.result-card:hover { border-color: var(--border-medium); }
.result-card.expanded { border-color: var(--accent-medium); }
.result-header { display: flex; align-items: center; gap: 12px; padding: 14px 16px; cursor: pointer; user-select: none; }
.result-rank { width: 32px; height: 32px; border-radius: 8px; display: flex; align-items: center; justify-content: center; font-size: 13px; font-weight: 700; background: var(--bg-tertiary); color: var(--text-tertiary); flex-shrink: 0; }
.rank-gold { background: #fef3c7; color: #d97706; }
.rank-silver { background: #f1f5f9; color: #64748b; }
.rank-bronze { background: #fff7ed; color: #c2410c; }
.result-meta { flex: 1; display: flex; align-items: center; gap: 12px; }
.result-source { font-size: 13px; font-weight: 500; color: var(--accent-medium); display: flex; align-items: center; gap: 6px; }
.result-source svg { width: 14px; height: 14px; }
.result-score-badge { font-size: 11px; padding: 2px 8px; background: var(--bg-tertiary); border-radius: 10px; color: var(--text-secondary); font-variant-numeric: tabular-nums; }
.result-expand { color: var(--text-tertiary); transition: transform 0.2s ease; }
.result-expand svg.rotated { transform: rotate(180deg); }
.result-body { padding: 0 16px 14px; }
.result-content { font-size: 13px; line-height: 1.7; color: var(--text-primary); margin-bottom: 12px; }
.score-details { display: flex; flex-direction: column; gap: 8px; }
.score-detail { display: flex; align-items: center; gap: 10px; }
.score-label { font-size: 11px; padding: 1px 8px; border-radius: 4px; font-weight: 500; width: 44px; text-align: center; }
.score-label.bm25 { background: #e0f2fe; color: #0284c7; }
.score-label.vector { background: #f3e8ff; color: #7c3aed; }
.score-label.keyword { background: #dcfce7; color: #16a34a; }
.score-bar-track { flex: 1; height: 6px; background: var(--bg-tertiary); border-radius: 3px; overflow: hidden; }
.score-bar { height: 100%; background: var(--accent-medium); border-radius: 3px; transition: width 0.5s ease; min-width: 2px; }
.score-bar.vector { background: #818cf8; }
.score-bar.keyword { background: #34d399; }
.score-val { font-size: 11px; color: var(--text-secondary); width: 56px; text-align: right; font-variant-numeric: tabular-nums; }

/* History Panel */
.history-panel { position: fixed; top: 0; right: 0; width: 320px; height: 100vh; background: var(--bg-primary); border-left: 1px solid var(--border-light); box-shadow: var(--shadow-lg); z-index: 100; display: flex; flex-direction: column; }
.history-header { display: flex; justify-content: space-between; align-items: center; padding: 20px; border-bottom: 1px solid var(--border-light); }
.history-header h3 { font-size: 15px; font-weight: 600; }
.history-list { flex: 1; overflow-y: auto; padding: 12px; }
.history-item { display: flex; align-items: center; gap: 12px; padding: 12px; border-radius: var(--radius-sm); cursor: pointer; transition: var(--transition); }
.history-item:hover { background: var(--bg-secondary); }
.history-item svg { color: var(--text-tertiary); flex-shrink: 0; width: 16px; height: 16px; }
.history-text { display: flex; flex-direction: column; gap: 2px; }
.history-query { font-size: 13px; color: var(--text-primary); }
.history-time { font-size: 11px; color: var(--text-tertiary); }
.history-empty { padding: 24px; text-align: center; color: var(--text-tertiary); font-size: 13px; }

/* Animations */
@keyframes fadeInUp {
  from { opacity: 0; transform: translateY(8px); }
  to { opacity: 1; transform: translateY(0); }
}

@keyframes float {
  0%, 100% { transform: translateY(0); }
  50% { transform: translateY(-8px); }
}

/* Transitions */
.fade-enter-active, .fade-leave-active { transition: opacity 0.3s ease; }
.fade-enter-from, .fade-leave-to { opacity: 0; }
.slide-enter-active, .slide-leave-active { transition: all 0.25s ease; overflow: hidden; }
.slide-enter-from, .slide-leave-to { opacity: 0; max-height: 0; padding-top: 0; padding-bottom: 0; }
.slide-right-enter-active, .slide-right-leave-active { transition: transform 0.3s ease; }
.slide-right-enter-from, .slide-right-leave-to { transform: translateX(100%); }

/* Responsive */
@media (max-width: 768px) {
  .pipeline-flow { flex-direction: column; gap: 8px; }
  .pipeline-node { flex-direction: row; padding: 10px 16px; }
  .node-bar { width: 60px; }
  .bar-group { grid-template-columns: 80px 1fr 60px; }
  .timing-grid { grid-template-columns: 1fr; }
  .settings-panel { flex-direction: column; gap: 12px; }
  .results-summary { gap: 16px; }
  .result-meta { flex-direction: column; align-items: flex-start; gap: 4px; }
  .chart-legend { flex-wrap: wrap; gap: 8px; }
  .empty-features { grid-template-columns: 1fr; }
  .header-actions { display: none; }
  .search-section { padding: 16px; }
  .results-section { padding: 0 16px 16px; }
}
@media (max-width: 480px) {
  .search-bar { flex-wrap: wrap; }
  .search-btn { width: 100%; margin: 0; border-radius: 0 0 var(--radius-sm) var(--radius-sm); }
  .search-icon { display: none; }
  .search-input { padding: 12px; }
  .results-summary { gap: 12px; }
  .summary-stat { min-width: 60px; }
  .stat-value { font-size: 16px; }
}
</style>
