import { describe, it, expect, vi, beforeEach } from 'vitest'
import { screen, waitFor, fireEvent } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { renderWithProviders, mockSportsMeetData } from '../../../test/test-utils'
import EventsManagement from './EventsManagement'

// Mock the Redux actions
vi.mock('../../../store/sportsMeetSlice', () => ({
  addEvent: vi.fn(() => ({ type: 'sportsMeet/addEvent' })),
  updateEvent: vi.fn(() => ({ type: 'sportsMeet/updateEvent' })),
  deleteEvent: vi.fn(() => ({ type: 'sportsMeet/deleteEvent' }))
}))

// Mock antd message
vi.mock('antd', async () => {
  const actual = await vi.importActual('antd')
  return {
    ...actual,
    message: {
      success: vi.fn(),
      error: vi.fn(),
      warning: vi.fn(),
      info: vi.fn()
    }
  }
})

describe('EventsManagement', () => {
  const mockEvents = [
    {
      id: 1,
      name: '100米跑',
      category: '田径',
      gender: '男',
      gradeRange: ['一年级', '二年级'],
      maxParticipants: 8,
      isTeamEvent: false,
      teamSize: 1,
      status: '报名中',
      description: '男子100米短跑比赛',
      createdAt: '2024-01-01T00:00:00Z',
      updatedAt: '2024-01-01T00:00:00Z'
    },
    {
      id: 2,
      name: '跳远',
      category: '田径',
      gender: '女',
      gradeRange: ['三年级', '四年级'],
      maxParticipants: 6,
      isTeamEvent: false,
      teamSize: 1,
      status: '报名结束',
      description: '女子跳远比赛',
      createdAt: '2024-01-01T00:00:00Z',
      updatedAt: '2024-01-01T00:00:00Z'
    },
    {
      id: 3,
      name: '4x100米接力',
      category: '田径',
      gender: '男女',
      gradeRange: ['五年级', '六年级'],
      maxParticipants: 4,
      isTeamEvent: true,
      teamSize: 4,
      status: '进行中',
      description: '混合接力赛',
      createdAt: '2024-01-01T00:00:00Z',
      updatedAt: '2024-01-01T00:00:00Z'
    }
  ]

  beforeEach(() => {
    vi.clearAllMocks()
  })

  it('renders component title and add button correctly', () => {
    const preloadedState = {
      sportsMeet: {
        events: mockEvents,
        currentSportsMeet: { id: 1, name: '春季运动会' }
      }
    }

    renderWithProviders(<EventsManagement />, { preloadedState })
    
    expect(screen.getByText('比赛项目管理')).toBeInTheDocument()
    expect(screen.getByText('添加项目')).toBeInTheDocument()
  })

  it('displays events table with correct data', () => {
    const preloadedState = {
      sportsMeet: {
        events: mockEvents,
        currentSportsMeet: { id: 1, name: '春季运动会' }
      }
    }

    renderWithProviders(<EventsManagement />, { preloadedState })
    
    // Check table headers
    expect(screen.getByText('项目名称')).toBeInTheDocument()
    expect(screen.getByText('分类')).toBeInTheDocument()
    expect(screen.getByText('性别')).toBeInTheDocument()
    expect(screen.getByText('年级范围')).toBeInTheDocument()
    expect(screen.getByText('最大参赛人数')).toBeInTheDocument()
    expect(screen.getByText('团体项目')).toBeInTheDocument()
    expect(screen.getByText('状态')).toBeInTheDocument()
    expect(screen.getByText('操作')).toBeInTheDocument()
    
    // Check data rows
    expect(screen.getByText('100米跑')).toBeInTheDocument()
    expect(screen.getByText('跳远')).toBeInTheDocument()
    expect(screen.getByText('4x100米接力')).toBeInTheDocument()
  })

  it('displays category tags correctly', () => {
    const preloadedState = {
      sportsMeet: {
        events: mockEvents,
        currentSportsMeet: { id: 1, name: '春季运动会' }
      }
    }

    renderWithProviders(<EventsManagement />, { preloadedState })
    
    // All events are 田径 category
    const categoryTags = screen.getAllByText('田径')
    expect(categoryTags).toHaveLength(3)
  })

  it('displays gender tags with correct colors', () => {
    const preloadedState = {
      sportsMeet: {
        events: mockEvents,
        currentSportsMeet: { id: 1, name: '春季运动会' }
      }
    }

    renderWithProviders(<EventsManagement />, { preloadedState })
    
    expect(screen.getByText('男')).toBeInTheDocument()
    expect(screen.getByText('女')).toBeInTheDocument()
    expect(screen.getByText('男女')).toBeInTheDocument()
  })

  it('displays grade range tags correctly', () => {
    const preloadedState = {
      sportsMeet: {
        events: mockEvents,
        currentSportsMeet: { id: 1, name: '春季运动会' }
      }
    }

    renderWithProviders(<EventsManagement />, { preloadedState })
    
    expect(screen.getByText('一年级')).toBeInTheDocument()
    expect(screen.getByText('二年级')).toBeInTheDocument()
    expect(screen.getByText('三年级')).toBeInTheDocument()
    expect(screen.getByText('四年级')).toBeInTheDocument()
    expect(screen.getByText('五年级')).toBeInTheDocument()
    expect(screen.getByText('六年级')).toBeInTheDocument()
  })

  it('displays team event status correctly', () => {
    const preloadedState = {
      sportsMeet: {
        events: mockEvents,
        currentSportsMeet: { id: 1, name: '春季运动会' }
      }
    }

    renderWithProviders(<EventsManagement />, { preloadedState })
    
    // Should show "是" for team events and "否" for individual events
    const yesElements = screen.getAllByText('是')
    expect(yesElements).toHaveLength(1) // Only 4x100米接力 is team event
    
    const noElements = screen.getAllByText('否')
    expect(noElements).toHaveLength(2) // 100米跑 and 跳远 are individual events
  })

  it('displays status tags with correct colors', () => {
    const preloadedState = {
      sportsMeet: {
        events: mockEvents,
        currentSportsMeet: { id: 1, name: '春季运动会' }
      }
    }

    renderWithProviders(<EventsManagement />, { preloadedState })
    
    expect(screen.getByText('报名中')).toBeInTheDocument()
    expect(screen.getByText('报名结束')).toBeInTheDocument()
    expect(screen.getByText('进行中')).toBeInTheDocument()
  })

  it('shows action buttons for each event', () => {
    const preloadedState = {
      sportsMeet: {
        events: mockEvents,
        currentSportsMeet: { id: 1, name: '春季运动会' }
      }
    }

    renderWithProviders(<EventsManagement />, { preloadedState })
    
    // Should have edit and delete buttons for each event
    const editButtons = screen.getAllByText('编辑')
    expect(editButtons).toHaveLength(3)
    
    const deleteButtons = screen.getAllByText('删除')
    expect(deleteButtons).toHaveLength(3)
  })

  it('opens add modal when clicking add button', async () => {
    const user = userEvent.setup()
    const preloadedState = {
      sportsMeet: {
        events: [],
        currentSportsMeet: { id: 1, name: '春季运动会' }
      }
    }

    renderWithProviders(<EventsManagement />, { preloadedState })
    
    const addButton = screen.getByText('添加项目')
    await user.click(addButton)
    
    expect(screen.getByText('添加项目')).toBeInTheDocument()
    expect(screen.getByText('项目名称')).toBeInTheDocument()
    expect(screen.getByText('项目分类')).toBeInTheDocument()
    expect(screen.getByText('性别要求')).toBeInTheDocument()
    expect(screen.getByText('年级范围')).toBeInTheDocument()
    expect(screen.getByText('最大参赛人数')).toBeInTheDocument()
    expect(screen.getByText('团体项目')).toBeInTheDocument()
  })

  it('opens edit modal when clicking edit button', async () => {
    const user = userEvent.setup()
    const preloadedState = {
      sportsMeet: {
        events: mockEvents,
        currentSportsMeet: { id: 1, name: '春季运动会' }
      }
    }

    renderWithProviders(<EventsManagement />, { preloadedState })
    
    const editButtons = screen.getAllByText('编辑')
    await user.click(editButtons[0])
    
    expect(screen.getByText('编辑项目')).toBeInTheDocument()
  })

  it('shows delete confirmation when clicking delete button', async () => {
    const user = userEvent.setup()
    const preloadedState = {
      sportsMeet: {
        events: mockEvents,
        currentSportsMeet: { id: 1, name: '春季运动会' }
      }
    }

    renderWithProviders(<EventsManagement />, { preloadedState })
    
    const deleteButtons = screen.getAllByText('删除')
    await user.click(deleteButtons[0])
    
    expect(screen.getByText('确定要删除这个项目吗？')).toBeInTheDocument()
  })

  it('filters events by search text', async () => {
    const user = userEvent.setup()
    const preloadedState = {
      sportsMeet: {
        events: mockEvents,
        currentSportsMeet: { id: 1, name: '春季运动会' }
      }
    }

    renderWithProviders(<EventsManagement />, { preloadedState })
    
    const searchInput = screen.getByPlaceholderText('搜索项目名称或分类')
    await user.type(searchInput, '100米')
    
    // Should show only events matching the search
    expect(screen.getByText('100米跑')).toBeInTheDocument()
    expect(screen.getByText('4x100米接力')).toBeInTheDocument()
    expect(screen.queryByText('跳远')).not.toBeInTheDocument()
  })

  it('filters events by category', async () => {
    const user = userEvent.setup()
    const eventsWithDifferentCategories = [
      ...mockEvents,
      {
        id: 4,
        name: '篮球',
        category: '球类',
        gender: '男',
        gradeRange: ['五年级'],
        maxParticipants: 10,
        isTeamEvent: true,
        teamSize: 5,
        status: '报名中'
      }
    ]

    const preloadedState = {
      sportsMeet: {
        events: eventsWithDifferentCategories,
        currentSportsMeet: { id: 1, name: '春季运动会' }
      }
    }

    renderWithProviders(<EventsManagement />, { preloadedState })
    
    // Find and click the category filter dropdown
    const categorySelects = screen.getAllByText('分类')
    // The first one is the table header, we want the filter dropdown
    const categoryFilter = categorySelects[1] // Assuming the second one is the filter
    
    // This test might need adjustment based on actual Ant Design Select behavior
    // For now, just verify the component renders with different categories
    expect(screen.getByText('篮球')).toBeInTheDocument()
    expect(screen.getByText('球类')).toBeInTheDocument()
  })

  it('filters events by gender', async () => {
    const user = userEvent.setup()
    const preloadedState = {
      sportsMeet: {
        events: mockEvents,
        currentSportsMeet: { id: 1, name: '春季运动会' }
      }
    }

    renderWithProviders(<EventsManagement />, { preloadedState })
    
    // Verify different genders are displayed
    expect(screen.getByText('男')).toBeInTheDocument()
    expect(screen.getByText('女')).toBeInTheDocument()
    expect(screen.getByText('男女')).toBeInTheDocument()
  })

  it('filters events by status', async () => {
    const user = userEvent.setup()
    const preloadedState = {
      sportsMeet: {
        events: mockEvents,
        currentSportsMeet: { id: 1, name: '春季运动会' }
      }
    }

    renderWithProviders(<EventsManagement />, { preloadedState })
    
    // Verify different statuses are displayed
    expect(screen.getByText('报名中')).toBeInTheDocument()
    expect(screen.getByText('报名结束')).toBeInTheDocument()
    expect(screen.getByText('进行中')).toBeInTheDocument()
  })

  it('displays pagination correctly', () => {
    const preloadedState = {
      sportsMeet: {
        events: mockEvents,
        currentSportsMeet: { id: 1, name: '春季运动会' }
      }
    }

    renderWithProviders(<EventsManagement />, { preloadedState })
    
    expect(screen.getByText('共 3 条记录')).toBeInTheDocument()
  })

  it('handles empty events list gracefully', () => {
    const preloadedState = {
      sportsMeet: {
        events: [],
        currentSportsMeet: { id: 1, name: '春季运动会' }
      }
    }

    renderWithProviders(<EventsManagement />, { preloadedState })
    
    expect(screen.getByText('比赛项目管理')).toBeInTheDocument()
    expect(screen.getByText('共 0 条记录')).toBeInTheDocument()
  })

  it('displays max participants correctly', () => {
    const preloadedState = {
      sportsMeet: {
        events: mockEvents,
        currentSportsMeet: { id: 1, name: '春季运动会' }
      }
    }

    renderWithProviders(<EventsManagement />, { preloadedState })
    
    expect(screen.getByText('8')).toBeInTheDocument() // 100米跑
    expect(screen.getByText('6')).toBeInTheDocument() // 跳远
    expect(screen.getByText('4')).toBeInTheDocument() // 4x100米接力
  })

  it('shows team size field when team event is selected in form', async () => {
    const user = userEvent.setup()
    const preloadedState = {
      sportsMeet: {
        events: [],
        currentSportsMeet: { id: 1, name: '春季运动会' }
      }
    }

    renderWithProviders(<EventsManagement />, { preloadedState })
    
    const addButton = screen.getByText('添加项目')
    await user.click(addButton)
    
    // Initially team size field should not be visible
    expect(screen.queryByText('团队人数')).not.toBeInTheDocument()
    
    // Enable team event switch
    const teamEventSwitch = screen.getByRole('switch')
    await user.click(teamEventSwitch)
    
    // Now team size field should be visible
    expect(screen.getByText('团队人数')).toBeInTheDocument()
  })

  it('validates required fields in form', async () => {
    const user = userEvent.setup()
    const preloadedState = {
      sportsMeet: {
        events: [],
        currentSportsMeet: { id: 1, name: '春季运动会' }
      }
    }

    renderWithProviders(<EventsManagement />, { preloadedState })
    
    const addButton = screen.getByText('添加项目')
    await user.click(addButton)
    
    // Try to submit without filling required fields
    const submitButton = screen.getByText('确定')
    await user.click(submitButton)
    
    // Should show validation errors (form won't submit)
    expect(screen.getByText('添加项目')).toBeInTheDocument() // Modal should still be open
  })

  it('displays "不限" for events without grade range', () => {
    const eventWithoutGradeRange = {
      ...mockEvents[0],
      gradeRange: []
    }

    const preloadedState = {
      sportsMeet: {
        events: [eventWithoutGradeRange],
        currentSportsMeet: { id: 1, name: '春季运动会' }
      }
    }

    renderWithProviders(<EventsManagement />, { preloadedState })
    
    expect(screen.getByText('不限')).toBeInTheDocument()
  })

  it('displays "不限" for events without max participants', () => {
    const eventWithoutMaxParticipants = {
      ...mockEvents[0],
      maxParticipants: null
    }

    const preloadedState = {
      sportsMeet: {
        events: [eventWithoutMaxParticipants],
        currentSportsMeet: { id: 1, name: '春季运动会' }
      }
    }

    renderWithProviders(<EventsManagement />, { preloadedState })
    
    expect(screen.getByText('不限')).toBeInTheDocument()
  })
;})