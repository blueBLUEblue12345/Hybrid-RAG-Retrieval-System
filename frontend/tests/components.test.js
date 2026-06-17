import { describe, it, expect } from 'vitest'
import { mount } from '@vue/test-utils'
import PageHeader from '../src/components/PageHeader.vue'
import SvgIcon from '../src/components/SvgIcon.vue'

describe('PageHeader', () => {
  it('renders title', () => {
    const wrapper = mount(PageHeader, {
      props: { title: '测试标题', subtitle: '测试描述' },
    })
    expect(wrapper.text()).toContain('测试标题')
    expect(wrapper.text()).toContain('测试描述')
  })

  it('renders without subtitle', () => {
    const wrapper = mount(PageHeader, {
      props: { title: '仅标题' },
    })
    expect(wrapper.text()).toContain('仅标题')
    expect(wrapper.find('.page-subtitle').exists()).toBe(false)
  })

  it('does not render actions slot by default', () => {
    const wrapper = mount(PageHeader, {
      props: { title: '测试' },
    })
    expect(wrapper.find('.page-header-actions').exists()).toBe(false)
  })
})

describe('SvgIcon', () => {
  it('renders placeholder when icon not found', () => {
    const wrapper = mount(SvgIcon, {
      props: { name: 'nonexistent-icon' },
    })
    expect(wrapper.find('.svg-icon').exists()).toBe(true)
  })
})
