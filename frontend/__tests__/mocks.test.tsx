import { describe, it, expect, vi } from 'vitest'

// Mock Zustand store
vi.mock('@/store/authStore', () => ({
  useAuthStore: () => ({
    user: null,
    token: null,
    login: vi.fn(),
    logout: vi.fn(),
    setUser: vi.fn()
  })
}))

// Mock Next.js router
vi.mock('next/navigation', () => ({
  useRouter: () => ({
    push: vi.fn(),
    replace: vi.fn(),
    back: vi.fn()
  }),
  usePathname: () => '/'
}))

describe('Store and Navigation Mocks', () => {
  it('provides auth store mock', () => {
    const { useAuthStore } = require('@/store/authStore')
    const store = useAuthStore()
    expect(store.user).toBeNull()
    expect(store.token).toBeNull()
    expect(typeof store.login).toBe('function')
    expect(typeof store.logout).toBe('function')
  })

  it('provides router mock', () => {
    const { useRouter } = require('next/navigation')
    const router = useRouter()
    expect(typeof router.push).toBe('function')
    expect(typeof router.replace).toBe('function')
  })
})
