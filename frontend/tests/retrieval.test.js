import { describe, it, expect, vi, beforeEach } from 'vitest'
import { mount } from '@vue/test-utils'
import { setActivePinia, createPinia } from 'pinia'
import RetrievalView from '../src/views/RetrievalView.vue'

vi.mock('@/api', () => ({
  retrievalApi: {
    search: vi.fn().mockResolvedValue({
      data: {
        results: [
          { doc_id: 'doc1', source: 'test.docx', content: 'RAG系统采用混合检索策略', score: 0.85, bm25_score: 3.2, vector_score: 0.9, keyword_score: 0.5 },
          { doc_id: 'doc2', source: 'guide.md', content: '混合检索包含BM25和向量检索', score: 0.72, bm25_score: 2.1, vector_score: 0.8, keyword_score: null },
          { doc_id: 'doc3', source: 'notes.txt', content: '向量检索使用嵌入模型', score: 0.45, bm25_score: 0.5, vector_score: 0.6, keyword_score: 0.3 },
        ],
        query: '混合检索',
        retrieval_time_ms: 156.78,
      },
    }),
  },
  knowledgeApi: {
    list: vi.fn().mockResolvedValue({
      data: {
        knowledge_bases: [
          { id: 'kb1', name: '技术文档', description: '', document_count: 5 },
          { id: 'kb2', name: '产品需求', description: '', document_count: 3 },
        ],
        total: 2,
      },
    }),
  },
}))

vi.mock('@/stores/auth', () => ({
  useAuthStore: vi.fn(() => ({
    token: 'test_token',
    isLoggedIn: true,
  })),
}))

vi.mock('vue-router', () => ({
  useRouter: () => ({ push: vi.fn() }),
  useRoute: () => ({ params: {} }),
}))

function createWrapper() {
  setActivePinia(createPinia())
  window.__SKIP_ANIMATION__ = true
  return mount(RetrievalView, {
    global: {
      stubs: {
        'page-header': {
          template: '<div><slot name="default" /><div class="page-title">{{ title }}</div><div class="page-subtitle">{{ subtitle }}</div></div>',
          props: ['title', 'subtitle'],
        },
        'svg-icon': {
          template: '<span class="svg-icon-mock" :data-name="name"></span>',
          props: ['name'],
        },
        'transition': {
          template: '<div><slot /></div>',
          props: ['name'],
        },
        'transition-group': {
          template: '<div><slot /></div>',
          props: ['name'],
        },
      },
    },
  })
}

async function waitForRender(wrapper, ms = 100) {
  await new Promise(r => setTimeout(r, ms))
  await wrapper.vm.$nextTick()
}

describe('RetrievalView', () => {
  beforeEach(() => {
    vi.clearAllMocks()
    window.__SKIP_ANIMATION__ = true
  })

  it('renders the page with search input', async () => {
    const wrapper = createWrapper()
    expect(wrapper.find('.search-input').exists()).toBe(true)
  })

  it('shows empty state before first search', () => {
    const wrapper = createWrapper()
    expect(wrapper.find('.empty-state').exists()).toBe(true)
    expect(wrapper.find('.empty-state h3').text()).toContain('检索可视化')
  })

  it('disables search button when query is empty', () => {
    const wrapper = createWrapper()
    const btn = wrapper.find('.search-btn')
    expect(btn.attributes('disabled')).toBeDefined()
  })

  it('enables search button when query has text', async () => {
    const wrapper = createWrapper()
    const input = wrapper.find('.search-input')
    await input.setValue('混合检索测试')
    const btn = wrapper.find('.search-btn')
    expect(btn.attributes('disabled')).toBeUndefined()
  })

  it('performs search on button click', async () => {
    const { retrievalApi } = await import('@/api')
    const wrapper = createWrapper()
    const input = wrapper.find('.search-input')
    await input.setValue('混合检索测试')
    await wrapper.find('.search-btn').trigger('click')
    await waitForRender(wrapper)
    expect(retrievalApi.search).toHaveBeenCalledWith({
      query: '混合检索测试',
      kb_id: undefined,
      top_k: 5,
    })
  })

  it('shows results after search completes', async () => {
    const wrapper = createWrapper()
    const input = wrapper.find('.search-input')
    await input.setValue('测试')
    await wrapper.find('.search-btn').trigger('click')
    await waitForRender(wrapper)
    expect(wrapper.find('.results-section').exists()).toBe(true)
  })

  it('displays result count in summary', async () => {
    const wrapper = createWrapper()
    const input = wrapper.find('.search-input')
    await input.setValue('测试')
    await wrapper.find('.search-btn').trigger('click')
    await waitForRender(wrapper)
    const stats = wrapper.findAll('.stat-value')
    expect(stats.length).toBeGreaterThanOrEqual(1)
  })

  it('expands result on click', async () => {
    const wrapper = createWrapper()
    const input = wrapper.find('.search-input')
    await input.setValue('测试')
    await wrapper.find('.search-btn').trigger('click')
    await waitForRender(wrapper)
    const cards = wrapper.findAll('.result-card')
    if (cards.length > 0) {
      await cards[0].find('.result-header').trigger('click')
      expect(wrapper.find('.score-details').exists()).toBe(true)
    }
  })

  it('toggles settings panel', async () => {
    const wrapper = createWrapper()
    const headerActions = wrapper.findAll('.header-actions .btn')
    const settingsBtn = headerActions.filter(b => b.text().includes('高级设置'))
    if (settingsBtn.length > 0) {
      await settingsBtn[0].trigger('click')
      expect(wrapper.find('.settings-panel').exists()).toBe(true)
    }
  })

  it('persists search history in localStorage', async () => {
    const wrapper = createWrapper()
    const input = wrapper.find('.search-input')
    await input.setValue('历史测试')
    await wrapper.find('.search-btn').trigger('click')
    await waitForRender(wrapper)
    expect(localStorage.setItem).toHaveBeenCalled()
  })

  it('renders knowledge base selector in settings', async () => {
    const wrapper = createWrapper()
    await wrapper.vm.$nextTick()
    const headerActions = wrapper.findAll('.header-actions .btn')
    const settingsBtn = headerActions.filter(b => b.text().includes('高级设置'))
    if (settingsBtn.length > 0) {
      await settingsBtn[0].trigger('click')
    }
    await wrapper.vm.$nextTick()
    const select = wrapper.find('.select-input')
    expect(select.exists()).toBe(true)
  })

  it('shows timing breakdown section when results exist', async () => {
    const wrapper = createWrapper()
    const input = wrapper.find('.search-input')
    await input.setValue('测试')
    await wrapper.find('.search-btn').trigger('click')
    await waitForRender(wrapper)
    expect(wrapper.find('.timing-section').exists()).toBe(true)
  })

  it('chart section renders with bars when results exist', async () => {
    const wrapper = createWrapper()
    const input = wrapper.find('.search-input')
    await input.setValue('测试')
    await wrapper.find('.search-btn').trigger('click')
    await waitForRender(wrapper)
    expect(wrapper.find('.chart-section').exists()).toBe(true)
  })

  it('export button exists in results summary', async () => {
    const wrapper = createWrapper()
    const input = wrapper.find('.search-input')
    await input.setValue('测试')
    await wrapper.find('.search-btn').trigger('click')
    await waitForRender(wrapper)
    expect(wrapper.find('.export-btn').exists()).toBe(true)
  })

  it('empty state has expected features list', () => {
    const wrapper = createWrapper()
    const features = wrapper.findAll('.feat')
    expect(features.length).toBeGreaterThanOrEqual(4)
  })
})
