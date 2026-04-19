import { describe, it, expect, vi, beforeEach } from 'vitest'
import { render, screen, waitFor } from '@testing-library/react'

vi.mock('next/link', () => ({
  default: ({ children, href }: any) => <a href={href}>{children}</a>
}))

// Mock fetch globally
const mockFetch = vi.fn()
global.fetch = mockFetch

// We need to import after mocking
import SMSPage from '@/app/sms/page'

describe('SMS Notifications Page', () => {
  beforeEach(() => {
    mockFetch.mockReset()
  })

  it('renders loading state initially', () => {
    // Never resolve fetches so loading stays
    mockFetch.mockImplementation(() => new Promise(() => {}))
    render(<SMSPage />)
    expect(screen.getByText('SMS Notifications')).toBeInTheDocument()
  })

  it('renders page heading and tabs after load', async () => {
    mockFetch.mockImplementation((url: string) => {
      if (url.includes('/notifications')) return Promise.resolve({ ok: true, json: () => Promise.resolve([]) })
      if (url.includes('/templates')) return Promise.resolve({ ok: true, json: () => Promise.resolve([]) })
      if (url.includes('/preferences')) return Promise.resolve({ ok: true, json: () => Promise.resolve(null) })
      if (url.includes('/stats')) return Promise.resolve({ ok: true, json: () => Promise.resolve({ total_sent: 10, total_delivered: 8, total_failed: 1, total_pending: 1 }) })
      return Promise.resolve({ ok: true, json: () => Promise.resolve({}) })
    })

    render(<SMSPage />)

    await waitFor(() => {
      expect(screen.getByText('History')).toBeInTheDocument()
    })

    expect(screen.getByText('Send SMS')).toBeInTheDocument()
    expect(screen.getByText('Templates')).toBeInTheDocument()
    expect(screen.getByText('My Preferences')).toBeInTheDocument()
  })

  it('displays stats cards', async () => {
    mockFetch.mockImplementation((url: string) => {
      if (url.includes('/notifications')) return Promise.resolve({ ok: true, json: () => Promise.resolve([]) })
      if (url.includes('/templates')) return Promise.resolve({ ok: true, json: () => Promise.resolve([]) })
      if (url.includes('/preferences')) return Promise.resolve({ ok: true, json: () => Promise.resolve(null) })
      if (url.includes('/stats')) return Promise.resolve({ ok: true, json: () => Promise.resolve({ total_sent: 25, total_delivered: 20, total_failed: 3, total_pending: 2 }) })
      return Promise.resolve({ ok: true, json: () => Promise.resolve({}) })
    })

    render(<SMSPage />)

    await waitFor(() => {
      expect(screen.getByText('25')).toBeInTheDocument()
    })
    expect(screen.getByText('20')).toBeInTheDocument()
    expect(screen.getByText('Total Sent')).toBeInTheDocument()
    expect(screen.getByText('Delivered')).toBeInTheDocument()
  })

  it('shows empty notification state', async () => {
    mockFetch.mockImplementation((url: string) => {
      if (url.includes('/notifications')) return Promise.resolve({ ok: true, json: () => Promise.resolve([]) })
      if (url.includes('/templates')) return Promise.resolve({ ok: true, json: () => Promise.resolve([]) })
      if (url.includes('/preferences')) return Promise.resolve({ ok: true, json: () => Promise.resolve(null) })
      if (url.includes('/stats')) return Promise.resolve({ ok: true, json: () => Promise.resolve({ total_sent: 0, total_delivered: 0, total_failed: 0, total_pending: 0 }) })
      return Promise.resolve({ ok: true, json: () => Promise.resolve({}) })
    })

    render(<SMSPage />)

    await waitFor(() => {
      expect(screen.getByText('No SMS notifications yet.')).toBeInTheDocument()
    })
  })

  it('renders notification rows when data exists', async () => {
    const notifications = [
      {
        id: 1, user_id: 1, phone_number: '+1234567890', message: 'Test message',
        status: 'delivered', category: 'general', provider_message_id: 'abc',
        error_message: null, sent_at: '2026-04-08T10:00:00Z', created_at: '2026-04-08T10:00:00Z',
      },
    ]
    mockFetch.mockImplementation((url: string) => {
      if (url.includes('/notifications')) return Promise.resolve({ ok: true, json: () => Promise.resolve(notifications) })
      if (url.includes('/templates')) return Promise.resolve({ ok: true, json: () => Promise.resolve([]) })
      if (url.includes('/preferences')) return Promise.resolve({ ok: true, json: () => Promise.resolve(null) })
      if (url.includes('/stats')) return Promise.resolve({ ok: true, json: () => Promise.resolve({ total_sent: 1, total_delivered: 1, total_failed: 0, total_pending: 0 }) })
      return Promise.resolve({ ok: true, json: () => Promise.resolve({}) })
    })

    render(<SMSPage />)

    await waitFor(() => {
      expect(screen.getByText('+1234567890')).toBeInTheDocument()
    })
    expect(screen.getByText('Test message')).toBeInTheDocument()
    expect(screen.getByText('delivered')).toBeInTheDocument()
  })
})
