import { describe, it, expect } from 'vitest'
import { formatFileSize, formatTime, truncate, parseError } from '../src/utils/format'
import { DOC_ICON_MAP, API_TIMEOUT } from '../src/utils/constants'

describe('formatFileSize', () => {
  it('formats bytes', () => {
    expect(formatFileSize(500)).toBe('500 B')
  })

  it('formats kilobytes', () => {
    expect(formatFileSize(2048)).toBe('2.0 KB')
  })

  it('formats megabytes', () => {
    expect(formatFileSize(1048576 * 2)).toBe('2.0 MB')
  })

  it('handles zero', () => {
    expect(formatFileSize(0)).toBe('0 B')
  })

  it('handles null/undefined', () => {
    expect(formatFileSize(null)).toBe('0 B')
    expect(formatFileSize(undefined)).toBe('0 B')
  })
})

describe('truncate', () => {
  it('truncates long strings', () => {
    const long = 'a'.repeat(100)
    expect(truncate(long, 10)).toBe('a'.repeat(10) + '...')
  })

  it('keeps short strings', () => {
    expect(truncate('hello', 10)).toBe('hello')
  })

  it('handles empty string', () => {
    expect(truncate('')).toBe('')
  })
})

describe('parseError', () => {
  it('extracts detail from axios error', () => {
    const err = { response: { data: { detail: '用户名已存在' } } }
    expect(parseError(err)).toBe('用户名已存在')
  })

  it('falls back to message', () => {
    const err = { message: 'Network Error' }
    expect(parseError(err)).toBe('Network Error')
  })

  it('provides default message', () => {
    expect(parseError({})).toBe('操作失败，请重试')
  })
})

describe('constants', () => {
  it('has doc icon mappings', () => {
    expect(DOC_ICON_MAP.pdf).toBe('document')
    expect(DOC_ICON_MAP.csv).toBe('grid')
    expect(DOC_ICON_MAP.txt).toBe('document')
  })

  it('has API timeout', () => {
    expect(API_TIMEOUT).toBe(30000)
  })
})

describe('formatTime', () => {
  it('formats recent time as today', () => {
    const now = new Date()
    const result = formatTime(now.toISOString())
    expect(result).toContain('今天')
  })
})
