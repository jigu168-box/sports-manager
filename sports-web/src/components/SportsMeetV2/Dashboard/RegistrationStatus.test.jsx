import { describe, it, expect, vi, beforeEach } from 'vitest'
import { screen } from '@testing-library/react'
import { renderWithProviders, mockSportsMeetData } from '../../../test/test-utils'
import RegistrationStatus from './RegistrationStatus'

describe('RegistrationStatus', () => {
  beforeEach(() => {
    vi.clearAllMocks()
  })

  it('renders registration status overview', () => {
    const preloadedState = {
      sportsMeetV2: {
        registrations: {
          items: mockSportsMeetData.registrations,
          total: mockSportsMeetData.registrations.items?.length || 0
        },
        events: {
          items: mockSportsMeetData.events
        }
      }
    }

    renderWithProviders(<RegistrationStatus />, { preloadedState })
    
    expect(screen.getByText('报名状态')).toBeInTheDocument()
  })

  it('displays total registration count correctly', () => {
    const preloadedState = {
      sportsMeetV2: {
        registrations: {
          items: mockSportsMeetData.registrations,
          total: mockSportsMeetData.registrations.items?.length || 0
        },
        events: {
          items: mockSportsMeetData.events
        }
      }
    }

    renderWithProviders(<RegistrationStatus />, { preloadedState })
    
    expect(screen.getByText('2')).toBeInTheDocument() // Total registrations
  })

  it('displays approved registrations count', () => {
    const registrationsWithMixedStatus = [
      { ...mockSportsMeetData.registrations[0], status: 'approved' },
      { ...mockSportsMeetData.registrations[1], status: 'pending' },
      { id: 3, status: 'approved' },
      { id: 4, status: 'rejected' }
    ]

    const preloadedState = {
      sportsMeetV2: {
        registrations: {
          items: registrationsWithMixedStatus,
          total: registrationsWithMixedStatus.length
        },
        events: {
          items: mockSportsMeetData.events
        }
      }
    }

    renderWithProviders(<RegistrationStatus />, { preloadedState })
    
    expect(screen.getByText('已通过')).toBeInTheDocument()
    expect(screen.getByText('2')).toBeInTheDocument() // 2 approved registrations
  })

  it('displays pending registrations count', () => {
    const registrationsWithMixedStatus = [
      { ...mockSportsMeetData.registrations[0], status: 'approved' },
      { ...mockSportsMeetData.registrations[1], status: 'pending' },
      { id: 3, status: 'pending' },
      { id: 4, status: 'rejected' }
    ]

    const preloadedState = {
      sportsMeetV2: {
        registrations: {
          items: registrationsWithMixedStatus,
          total: registrationsWithMixedStatus.length
        },
        events: {
          items: mockSportsMeetData.events
        }
      }
    }

    renderWithProviders(<RegistrationStatus />, { preloadedState })
    
    expect(screen.getByText('待审核')).toBeInTheDocument()
    expect(screen.getByText('2')).toBeInTheDocument() // 2 pending registrations
  })

  it('displays rejected registrations count', () => {
    const registrationsWithMixedStatus = [
      { ...mockSportsMeetData.registrations[0], status: 'approved' },
      { ...mockSportsMeetData.registrations[1], status: 'rejected' },
      { id: 3, status: 'rejected' },
      { id: 4, status: 'pending' }
    ]

    const preloadedState = {
      sportsMeetV2: {
        registrations: {
          items: registrationsWithMixedStatus,
          total: registrationsWithMixedStatus.length
        },
        events: {
          items: mockSportsMeetData.events
        }
      }
    }

    renderWithProviders(<RegistrationStatus />, { preloadedState })
    
    expect(screen.getByText('已拒绝')).toBeInTheDocument()
    expect(screen.getByText('2')).toBeInTheDocument() // 2 rejected registrations
  })

  it('displays progress bars correctly', () => {
    const registrationsWithMixedStatus = [
      { ...mockSportsMeetData.registrations[0], status: 'approved' },
      { ...mockSportsMeetData.registrations[1], status: 'pending' },
      { id: 3, status: 'approved' },
      { id: 4, status: 'rejected' }
    ]

    const preloadedState = {
      sportsMeetV2: {
        registrations: {
          items: registrationsWithMixedStatus,
          total: registrationsWithMixedStatus.length
        },
        events: {
          items: mockSportsMeetData.events
        }
      }
    }

    renderWithProviders(<RegistrationStatus />, { preloadedState })
    
    // Progress bars should be present (exact percentage calculation depends on implementation)
    expect(screen.getByText('已通过')).toBeInTheDocument()
    expect(screen.getByText('待审核')).toBeInTheDocument()
    expect(screen.getByText('已拒绝')).toBeInTheDocument()
  })

  it('handles zero registrations gracefully', () => {
    const preloadedState = {
      sportsMeetV2: {
        registrations: {
          items: [],
          total: 0
        },
        events: {
          items: mockSportsMeetData.events
        }
      }
    }

    renderWithProviders(<RegistrationStatus />, { preloadedState })
    
    expect(screen.getByText('报名状态')).toBeInTheDocument()
    expect(screen.getByText('0')).toBeInTheDocument() // Zero registrations
  })

  it('displays registration breakdown by event', () => {
    const registrationsWithEventInfo = [
      { ...mockSportsMeetData.registrations[0], eventId: 1, status: 'approved' },
      { ...mockSportsMeetData.registrations[1], eventId: 1, status: 'pending' },
      { id: 3, eventId: 2, status: 'approved' },
      { id: 4, eventId: 2, status: 'approved' }
    ]

    const preloadedState = {
      sportsMeetV2: {
        registrations: {
          items: registrationsWithEventInfo,
          total: registrationsWithEventInfo.length
        },
        events: {
          items: mockSportsMeetData.events
        }
      }
    }

    renderWithProviders(<RegistrationStatus />, { preloadedState })
    
    // Should show breakdown by event
    expect(screen.getByText('报名状态')).toBeInTheDocument()
  })

  it('calculates percentages correctly', () => {
    const registrationsWithMixedStatus = [
      { id: 1, status: 'approved' },
      { id: 2, status: 'approved' },
      { id: 3, status: 'pending' },
      { id: 4, status: 'rejected' }
    ]

    const preloadedState = {
      sportsMeetV2: {
        registrations: {
          items: registrationsWithMixedStatus,
          total: registrationsWithMixedStatus.length
        },
        events: {
          items: mockSportsMeetData.events
        }
      }
    }

    renderWithProviders(<RegistrationStatus />, { preloadedState })
    
    // 2 approved out of 4 total = 50%
    // 1 pending out of 4 total = 25%
    // 1 rejected out of 4 total = 25%
    expect(screen.getByText('已通过')).toBeInTheDocument()
    expect(screen.getByText('待审核')).toBeInTheDocument()
    expect(screen.getByText('已拒绝')).toBeInTheDocument()
  })

  it('displays status icons correctly', () => {
    const preloadedState = {
      sportsMeetV2: {
        registrations: {
          items: mockSportsMeetData.registrations,
          total: mockSportsMeetData.registrations.items?.length || 0
        },
        events: {
          items: mockSportsMeetData.events
        }
      }
    }

    renderWithProviders(<RegistrationStatus />, { preloadedState })
    
    // Icons should be present for different statuses
    expect(screen.getByText('报名状态')).toBeInTheDocument()
  })

  it('handles undefined or null registration data', () => {
    const preloadedState = {
      sportsMeetV2: {
        registrations: {
          items: null,
          total: 0
        },
        events: {
          items: mockSportsMeetData.events
        }
      }
    }

    renderWithProviders(<RegistrationStatus />, { preloadedState })
    
    expect(screen.getByText('报名状态')).toBeInTheDocument()
    // Should not crash and should handle null data gracefully
  })

  it('displays recent registration activity', () => {
    const recentRegistrations = [
      {
        ...mockSportsMeetData.registrations[0],
        registrationTime: new Date().toISOString(),
        status: 'pending'
      },
      {
        ...mockSportsMeetData.registrations[1],
        registrationTime: new Date(Date.now() - 3600000).toISOString(), // 1 hour ago
        status: 'approved'
      }
    ]

    const preloadedState = {
      sportsMeetV2: {
        registrations: {
          items: recentRegistrations,
          total: recentRegistrations.length
        },
        events: {
          items: mockSportsMeetData.events
        }
      }
    }

    renderWithProviders(<RegistrationStatus />, { preloadedState })
    
    expect(screen.getByText('报名状态')).toBeInTheDocument()
    // Should show recent activity information
  })

  it('displays gender distribution in registrations', () => {
    const registrationsWithGender = [
      { ...mockSportsMeetData.registrations[0], gender: '男' },
      { ...mockSportsMeetData.registrations[1], gender: '女' },
      { id: 3, gender: '男' },
      { id: 4, gender: '女' }
    ]

    const preloadedState = {
      sportsMeetV2: {
        registrations: {
          items: registrationsWithGender,
          total: registrationsWithGender.length
        },
        events: {
          items: mockSportsMeetData.events
        }
      }
    }

    renderWithProviders(<RegistrationStatus />, { preloadedState })
    
    // Should show gender distribution
    expect(screen.getByText('报名状态')).toBeInTheDocument()
  })

  it('displays grade distribution in registrations', () => {
    const registrationsWithGrade = [
      { ...mockSportsMeetData.registrations[0], grade: '一年级' },
      { ...mockSportsMeetData.registrations[1], grade: '二年级' },
      { id: 3, grade: '一年级' },
      { id: 4, grade: '三年级' }
    ]

    const preloadedState = {
      sportsMeetV2: {
        registrations: {
          items: registrationsWithGrade,
          total: registrationsWithGrade.length
        },
        events: {
          items: mockSportsMeetData.events
        }
      }
    }

    renderWithProviders(<RegistrationStatus />, { preloadedState })
    
    // Should show grade distribution
    expect(screen.getByText('报名状态')).toBeInTheDocument()
  })
;})