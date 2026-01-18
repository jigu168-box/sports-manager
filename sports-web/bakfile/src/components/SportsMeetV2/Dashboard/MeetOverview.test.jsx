import { describe, it, expect, vi, beforeEach } from 'vitest'
import { screen } from '@testing-library/react'
import { renderWithProviders, mockSportsMeetData } from '../../../test/test-utils'
import MeetOverview from './MeetOverview'

describe('MeetOverview', () => {
  const mockCurrentSportsMeet = {
    id: 1,
    name: '2024年春季运动会',
    description: '学校春季运动会',
    startDate: '2024-04-15',
    endDate: '2024-04-17',
    status: 'registration',
    registrationStart: '2024-03-01T00:00:00Z',
    registrationEnd: '2024-04-01T23:59:59Z',
    venue: '学校操场',
    organizer: '体育组',
    rules: { maxEventsPerStudent: 3 }
  }

  beforeEach(() => {
    vi.clearAllMocks()
  })

  it('renders meet overview with current sports meet data', () => {
    const preloadedState = {
      sportsMeetV2: {
        sportsMeets: {
          items: [mockCurrentSportsMeet],
          current: mockCurrentSportsMeet
        },
        events: {
          items: mockSportsMeetData.events
        },
        registrations: {
          items: mockSportsMeetData.registrations,
          total: mockSportsMeetData.registrations.items?.length || 0
        }
      }
    }

    renderWithProviders(<MeetOverview />, { preloadedState })
    
    expect(screen.getByText('2024年春季运动会')).toBeInTheDocument()
    expect(screen.getByText('学校春季运动会')).toBeInTheDocument()
    expect(screen.getByText('学校操场')).toBeInTheDocument()
    expect(screen.getByText('体育组')).toBeInTheDocument()
  })

  it('displays meet dates correctly', () => {
    const preloadedState = {
      sportsMeetV2: {
        sportsMeets: {
          items: [mockCurrentSportsMeet],
          current: mockCurrentSportsMeet
        },
        events: { items: [] },
        registrations: { items: [], total: 0 }
      }
    }

    renderWithProviders(<MeetOverview />, { preloadedState })
    
    expect(screen.getByText('2024-04-15')).toBeInTheDocument()
    expect(screen.getByText('2024-04-17')).toBeInTheDocument()
  })

  it('displays registration period correctly', () => {
    const preloadedState = {
      sportsMeetV2: {
        sportsMeets: {
          items: [mockCurrentSportsMeet],
          current: mockCurrentSportsMeet
        },
        events: { items: [] },
        registrations: { items: [], total: 0 }
      }
    }

    renderWithProviders(<MeetOverview />, { preloadedState })
    
    // Registration dates should be displayed
    expect(screen.getByText(/2024-03-01/)).toBeInTheDocument()
    expect(screen.getByText(/2024-04-01/)).toBeInTheDocument()
  })

  it('displays status tag with correct color', () => {
    const preloadedState = {
      sportsMeetV2: {
        sportsMeets: {
          items: [mockCurrentSportsMeet],
          current: mockCurrentSportsMeet
        },
        events: { items: [] },
        registrations: { items: [], total: 0 }
      }
    }

    renderWithProviders(<MeetOverview />, { preloadedState })
    
    expect(screen.getByText('报名中')).toBeInTheDocument()
  })

  it('displays event statistics', () => {
    const preloadedState = {
      sportsMeetV2: {
        sportsMeets: {
          items: [mockCurrentSportsMeet],
          current: mockCurrentSportsMeet
        },
        events: {
          items: mockSportsMeetData.events
        },
        registrations: { items: [], total: 0 }
      }
    }

    renderWithProviders(<MeetOverview />, { preloadedState })
    
    // Should show event count
    expect(screen.getByText('2')).toBeInTheDocument() // 2 events in mock data
  })

  it('displays registration statistics', () => {
    const preloadedState = {
      sportsMeetV2: {
        sportsMeets: {
          items: [mockCurrentSportsMeet],
          current: mockCurrentSportsMeet
        },
        events: { items: [] },
        registrations: {
          items: mockSportsMeetData.registrations,
          total: mockSportsMeetData.registrations.items?.length || 0
        }
      }
    }

    renderWithProviders(<MeetOverview />, { preloadedState })
    
    // Should show registration count
    expect(screen.getByText('2')).toBeInTheDocument() // 2 registrations in mock data
  })

  it('handles no current sports meet gracefully', () => {
    const preloadedState = {
      sportsMeetV2: {
        sportsMeets: {
          items: [],
          current: null
        },
        events: { items: [] },
        registrations: { items: [], total: 0 }
      }
    }

    renderWithProviders(<MeetOverview />, { preloadedState })
    
    // Should show placeholder or empty state
    expect(screen.getByText('暂无运动会')).toBeInTheDocument()
  })

  it('displays different status colors correctly', () => {
    const sportsMeetWithDifferentStatus = {
      ...mockCurrentSportsMeet,
      status: 'ongoing'
    }

    const preloadedState = {
      sportsMeetV2: {
        sportsMeets: {
          items: [sportsMeetWithDifferentStatus],
          current: sportsMeetWithDifferentStatus
        },
        events: { items: [] },
        registrations: { items: [], total: 0 }
      }
    }

    renderWithProviders(<MeetOverview />, { preloadedState })
    
    expect(screen.getByText('进行中')).toBeInTheDocument()
  })

  it('displays rules information', () => {
    const preloadedState = {
      sportsMeetV2: {
        sportsMeets: {
          items: [mockCurrentSportsMeet],
          current: mockCurrentSportsMeet
        },
        events: { items: [] },
        registrations: { items: [], total: 0 }
      }
    }

    renderWithProviders(<MeetOverview />, { preloadedState })
    
    // Should show max events per student rule
    expect(screen.getByText(/3/)).toBeInTheDocument()
  })

  it('handles missing optional fields gracefully', () => {
    const sportsMeetWithMissingFields = {
      id: 1,
      name: '简单运动会',
      status: 'planning',
      startDate: '2024-05-01',
      endDate: '2024-05-03'
      // Missing description, venue, organizer, rules
    }

    const preloadedState = {
      sportsMeetV2: {
        sportsMeets: {
          items: [sportsMeetWithMissingFields],
          current: sportsMeetWithMissingFields
        },
        events: { items: [] },
        registrations: { items: [], total: 0 }
      }
    }

    renderWithProviders(<MeetOverview />, { preloadedState })
    
    expect(screen.getByText('简单运动会')).toBeInTheDocument()
    expect(screen.getByText('筹备中')).toBeInTheDocument()
  })

  it('displays progress indicators correctly', () => {
    const registrationsWithMixedStatus = [
      { ...mockSportsMeetData.registrations[0], status: 'approved' },
      { ...mockSportsMeetData.registrations[1], status: 'pending' },
      { id: 3, status: 'approved' },
      { id: 4, status: 'rejected' }
    ]

    const preloadedState = {
      sportsMeetV2: {
        sportsMeets: {
          items: [mockCurrentSportsMeet],
          current: mockCurrentSportsMeet
        },
        events: { items: [] },
        registrations: {
          items: registrationsWithMixedStatus,
          total: registrationsWithMixedStatus.length
        }
      }
    }

    renderWithProviders(<MeetOverview />, { preloadedState })
    
    // Should show registration progress
    expect(screen.getByText('4')).toBeInTheDocument() // Total registrations
  })

  it('displays event categories breakdown', () => {
    const eventsWithCategories = [
      { ...mockSportsMeetData.events[0], category: '田径' },
      { ...mockSportsMeetData.events[1], category: '田径' },
      { id: 3, category: '球类', name: '篮球' }
    ]

    const preloadedState = {
      sportsMeetV2: {
        sportsMeets: {
          items: [mockCurrentSportsMeet],
          current: mockCurrentSportsMeet
        },
        events: {
          items: eventsWithCategories
        },
        registrations: { items: [], total: 0 }
      }
    }

    renderWithProviders(<MeetOverview />, { preloadedState })
    
    // Should show event count
    expect(screen.getByText('3')).toBeInTheDocument() // 3 events total
  })
;})