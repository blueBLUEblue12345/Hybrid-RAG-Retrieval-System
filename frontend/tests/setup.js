import { vi } from 'vitest'

globalThis.localStorage = {
  getItem: vi.fn(() => null),
  setItem: vi.fn(),
  removeItem: vi.fn(),
  clear: vi.fn(),
}

globalThis.URL.createObjectURL = vi.fn(() => 'blob:test')
