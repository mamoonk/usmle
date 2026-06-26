import { describe, it, expect, vi, beforeEach } from 'vitest'
import { render, screen, fireEvent } from '@testing-library/react'
import PomodoroTimer from '@/components/pomodoro/PomodoroTimer'

// Mock the API module
vi.mock('@/lib/api', () => ({
  study: {
    pomodoro: {
      start: vi.fn().mockResolvedValue({ id: 'test-session-id' }),
      complete: vi.fn().mockResolvedValue({}),
      end: vi.fn().mockResolvedValue({}),
      stats: vi.fn().mockResolvedValue({
        streak: 3,
        weekly: {
          total_focus_minutes: 120,
          daily: {},
        },
      }),
    },
  },
}))

// Mock Notification
beforeEach(() => {
  vi.stubGlobal('Notification', {
    permission: 'denied',
    requestPermission: vi.fn(),
  })
  vi.stubGlobal('AudioContext', vi.fn(() => ({
    createOscillator: vi.fn(() => ({
      connect: vi.fn(),
      start: vi.fn(),
      stop: vi.fn(),
    })),
    createGain: vi.fn(() => ({
      connect: vi.fn(),
      gain: { value: 0 },
    })),
    destination: {},
    close: vi.fn(),
  })))
})

describe('PomodoroTimer', () => {
  beforeEach(() => {
    vi.clearAllMocks()
  })

  it('renders the timer with default values', () => {
    render(<PomodoroTimer />)

    // Should show 25:00 initially
    expect(screen.getByText('25:00')).toBeDefined()
    // Should have Start button
    expect(screen.getByText('Start')).toBeDefined()
    // Should show Focus phase
    expect(screen.getByText('Focus')).toBeDefined()
  })

  it('starts the timer when Start is clicked', () => {
    render(<PomodoroTimer />)

    const startButton = screen.getByText('Start')
    fireEvent.click(startButton)

    // After clicking start, button should show Pause
    expect(screen.getByText('Pause')).toBeDefined()
  })
})
