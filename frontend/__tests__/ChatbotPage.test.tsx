import { describe, it, expect, vi, beforeEach } from 'vitest'
import { render, screen, waitFor } from '@testing-library/react'

vi.mock('next/link', () => ({
  default: ({ children, href }: any) => <a href={href}>{children}</a>
}))

const mockFetch = vi.fn()
global.fetch = mockFetch

import ChatbotPage from '@/app/chatbot/page'

describe('Chatbot Page', () => {
  beforeEach(() => {
    mockFetch.mockReset()
  })

  it('renders loading state initially', () => {
    mockFetch.mockImplementation(() => new Promise(() => {}))
    render(<ChatbotPage />)
    expect(screen.getByText('Chatbot Assistant')).toBeInTheDocument()
  })

  it('renders empty chat state after load', async () => {
    mockFetch.mockImplementation((url: string) => {
      if (url.includes('/sessions')) return Promise.resolve({ ok: true, json: () => Promise.resolve([]) })
      return Promise.resolve({ ok: true, json: () => Promise.resolve({}) })
    })

    render(<ChatbotPage />)

    await waitFor(() => {
      expect(screen.getByText('Start a Conversation')).toBeInTheDocument()
    })
  })

  it('renders New Chat button', async () => {
    mockFetch.mockImplementation((url: string) => {
      if (url.includes('/sessions')) return Promise.resolve({ ok: true, json: () => Promise.resolve([]) })
      return Promise.resolve({ ok: true, json: () => Promise.resolve({}) })
    })

    render(<ChatbotPage />)

    await waitFor(() => {
      expect(screen.getByText('New Chat')).toBeInTheDocument()
    })
  })

  it('renders message input and send button', async () => {
    mockFetch.mockImplementation((url: string) => {
      if (url.includes('/sessions')) return Promise.resolve({ ok: true, json: () => Promise.resolve([]) })
      return Promise.resolve({ ok: true, json: () => Promise.resolve({}) })
    })

    render(<ChatbotPage />)

    await waitFor(() => {
      expect(screen.getByPlaceholderText('Type your message...')).toBeInTheDocument()
    })
    expect(screen.getByText('Send')).toBeInTheDocument()
  })

  it('renders chat history sidebar', async () => {
    mockFetch.mockImplementation((url: string) => {
      if (url.includes('/sessions')) return Promise.resolve({ ok: true, json: () => Promise.resolve([]) })
      return Promise.resolve({ ok: true, json: () => Promise.resolve({}) })
    })

    render(<ChatbotPage />)

    await waitFor(() => {
      expect(screen.getByText('Chat History')).toBeInTheDocument()
    })
    expect(screen.getByText('No conversations yet.')).toBeInTheDocument()
  })

  it('renders sessions in sidebar when data exists', async () => {
    const sessions = [
      { id: 1, user_id: 1, title: 'My first chat', is_active: true, created_at: '2026-04-08T10:00:00Z', updated_at: null },
    ]
    mockFetch.mockImplementation((url: string) => {
      if (url.includes('/sessions')) return Promise.resolve({ ok: true, json: () => Promise.resolve(sessions) })
      return Promise.resolve({ ok: true, json: () => Promise.resolve({}) })
    })

    render(<ChatbotPage />)

    await waitFor(() => {
      expect(screen.getByText('My first chat')).toBeInTheDocument()
    })
  })

  it('shows suggested prompt text', async () => {
    mockFetch.mockImplementation((url: string) => {
      if (url.includes('/sessions')) return Promise.resolve({ ok: true, json: () => Promise.resolve([]) })
      return Promise.resolve({ ok: true, json: () => Promise.resolve({}) })
    })

    render(<ChatbotPage />)

    await waitFor(() => {
      expect(screen.getByText(/What is my attendance/)).toBeInTheDocument()
    })
  })

  it('has hide/show history toggle', async () => {
    mockFetch.mockImplementation((url: string) => {
      if (url.includes('/sessions')) return Promise.resolve({ ok: true, json: () => Promise.resolve([]) })
      return Promise.resolve({ ok: true, json: () => Promise.resolve({}) })
    })

    render(<ChatbotPage />)

    await waitFor(() => {
      expect(screen.getByText('Hide History')).toBeInTheDocument()
    })
  })
})
