import { describe, it, expect, vi } from 'vitest'
import { render, screen } from '@testing-library/react'
import { LoadingSkeleton, TableSkeleton, CardSkeleton, GridSkeleton } from '@/components/LoadingSkeleton'

vi.mock('next/link', () => ({
  default: ({ children, href }: any) => <a href={href}>{children}</a>
}))

describe('LoadingSkeleton Components', () => {
  it('renders LoadingSkeleton', () => {
    const { container } = render(<LoadingSkeleton />)
    const skeleton = container.querySelector('.animate-pulse')
    expect(skeleton).toBeInTheDocument()
    expect(skeleton).toHaveClass('bg-zinc-200', 'dark:bg-zinc-700')
  })

  it('renders TableSkeleton with default rows and cols', () => {
    const { container } = render(<TableSkeleton />)
    const table = container.querySelector('table')
    expect(table).toBeInTheDocument()
    
    const headerCells = container.querySelectorAll('thead th')
    expect(headerCells.length).toBe(4) // default cols
    
    const bodyRows = container.querySelectorAll('tbody tr')
    expect(bodyRows.length).toBe(5) // default rows
  })

  it('renders CardSkeleton', () => {
    const { container } = render(<CardSkeleton />)
    const card = container.querySelector('.rounded-lg')
    expect(card).toBeInTheDocument()
    expect(card).toHaveClass('border', 'border-zinc-200')
  })

  it('renders GridSkeleton with specified count', () => {
    const { container } = render(<GridSkeleton count={3} />)
    const cards = container.querySelectorAll('.rounded-lg')
    expect(cards.length).toBe(3)
  })
})
