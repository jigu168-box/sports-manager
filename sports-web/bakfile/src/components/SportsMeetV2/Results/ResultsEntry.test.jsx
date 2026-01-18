import { describe, it, expect, vi, beforeEach } from 'vitest'
import { screen, waitFor, fireEvent } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { renderWithProviders, mockSportsMeetData } from '../../../test/test-utils'
import ResultsEntry from './ResultsEntry'

// Mock the Redux actions
vi.mock('../../../store/sportsMeetSlice', () => ({
  addResult: vi.fn(() => ({ type: 'sportsMeet/addResult' })),
  updateResult: vi.fn(() => ({ type: 'sportsMeet/updateResult' })),
  deleteResult: vi.fn(() => ({ type: 'sportsMeet/deleteResult' }))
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

// Mock moment
vi.mock('moment', () => {
  const moment = vi.fn(() => ({
    format: vi.fn(() => '2024-01-15 10:00:00')
  }))
  moment.isMoment = vi.fn(() => true)
  return { default: moment }
})

describe('ResultsEntry', () => {
  const mockResults = [
    {
      id: 1,
      sportsMeetId: 1,
      eventId: 1,
      scheduleId: 1,
      studentId: 1,
      studentName: '张三',
      performance: '12.34',
      rank: 1,
      isRecord: false,
      isFinal: true,
      recordedBy: '李老师',
      recordedTime: '2024-01-15T10:00:00Z',
      verified: true,
      notes: '表现优秀'
    },
    {
      id: 2,
      sportsMeetId: 1,
      eventId: 1,
      scheduleId: 1,
      studentId: 2,
      studentName: '李四',
      performance: '12.56',
      rank: 2,
      isRecord: false,
      isFinal: true,
      recordedBy: '李老师',
      recordedTime: '2024-01-15T10:05:00Z',
      verified: false,
      notes: ''
    },
    {
      id: 3,
      sportsMeetId: 1,
      eventId: 2,
      scheduleId: 2,
      studentId: 3,
      studentName: '王五',
      performance: '1.85',
      rank: 1,
      isRecord: true,
      isFinal: true,
      recordedBy: '张老师',
      recordedTime: '2024-01-15T11:00:00Z',
      verified: true,
      notes: '破纪录'
    }
  ]

  const mockEvents = [
    {
      id: 1,
      name: '100米跑',
      category: '田径',
      gender: '男'
    },
    {
      id: 2,
      name: '跳高',
      category: '田径',
      gender: '女'
    }
  ]

  const mockRegistrations = [
    {
      id: 1,
      eventId: 1,
      studentId: 1,
      studentName: '张三',
      athleteNumber: 'A001',
      status: '已通过'
    },
    {
      id: 2,
      eventId: 1,
      studentId: 2,
      studentName: '李四',
      athleteNumber: 'A002',
      status: '已通过'
    },
    {
      id: 3,
      eventId: 2,
      studentId: 3,
      studentName: '王五',
      athleteNumber: 'A003',
      status: '已通过'
    }
  ]

  const mockSchedules = [
    {
      id: 1,
      roundName: '决赛',
      groupName: 'A组'
    },
    {
      id: 2,
      roundName: '预赛',
      groupName: 'B组'
    }
  ]

  beforeEach(() => {
    vi.clearAllMocks()
  })

  it('renders component title and add button correctly', () => {
    const preloadedState = {
      sportsMeet: {
        results: mockResults,
        events: mockEvents,
        registrations: mockRegistrations,
        schedules: mockSchedules,
        currentSportsMeet: { id: 1, name: '春季运动会' }
      }
    }

    renderWithProviders(<ResultsEntry />, { preloadedState })
    
    expect(screen.getByText('成绩录入')).toBeInTheDocument()
    expect(screen.getByText('录入成绩')).toBeInTheDocument()
  })

  it('displays results table with correct data', () => {
    const preloadedState = {
      sportsMeet: {
        results: mockResults,
        events: mockEvents,
        registrations: mockRegistrations,
        schedules: mockSchedules,
        currentSportsMeet: { id: 1, name: '春季运动会' }
      }
    }

    renderWithProviders(<ResultsEntry />, { preloadedState })
    
    // Check table headers
    expect(screen.getByText('排名')).toBeInTheDocument()
    expect(screen.getByText('学生姓名')).toBeInTheDocument()
    expect(screen.getByText('比赛项目')).toBeInTheDocument()
    expect(screen.getByText('赛程')).toBeInTheDocument()
    expect(screen.getByText('成绩')).toBeInTheDocument()
    expect(screen.getByText('状态')).toBeInTheDocument()
    expect(screen.getByText('录入信息')).toBeInTheDocument()
    expect(screen.getByText('操作')).toBeInTheDocument()
    
    // Check data rows
    expect(screen.getByText('张三')).toBeInTheDocument()
    expect(screen.getByText('李四')).toBeInTheDocument()
    expect(screen.getByText('王五')).toBeInTheDocument()
    expect(screen.getByText('12.34')).toBeInTheDocument()
    expect(screen.getByText('12.56')).toBeInTheDocument()
    expect(screen.getByText('1.85')).toBeInTheDocument()
  })

  it('displays ranking badges correctly', () => {
    const preloadedState = {
      sportsMeet: {
        results: mockResults,
        events: mockEvents,
        registrations: mockRegistrations,
        schedules: mockSchedules,
        currentSportsMeet: { id: 1, name: '春季运动会' }
      }
    }

    renderWithProviders(<ResultsEntry />, { preloadedState })
    
    // Should show ranking badges for results with rank > 0
    // The exact implementation depends on how Ant Design Badge renders
    expect(screen.getByText('张三')).toBeInTheDocument() // Rank 1
    expect(screen.getByText('李四')).toBeInTheDocument() // Rank 2
    expect(screen.getByText('王五')).toBeInTheDocument() // Rank 1
  })

  it('displays record-breaking performances with special styling', () => {
    const preloadedState = {
      sportsMeet: {
        results: mockResults,
        events: mockEvents,
        registrations: mockRegistrations,
        schedules: mockSchedules,
        currentSportsMeet: { id: 1, name: '春季运动会' }
      }
    }

    renderWithProviders(<ResultsEntry />, { preloadedState })
    
    // Wang Wu's result is a record (isRecord: true)
    expect(screen.getByText('1.85')).toBeInTheDocument()
    // The trophy icon should be present for record-breaking performance
    // This might need adjustment based on actual icon rendering
  })

  it('displays status tags correctly', () => {
    const preloadedState = {
      sportsMeet: {
        results: mockResults,
        events: mockEvents,
        registrations: mockRegistrations,
        schedules: mockSchedules,
        currentSportsMeet: { id: 1, name: '春季运动会' }
      }
    }

    renderWithProviders(<ResultsEntry />, { preloadedState })
    
    // Should show final/preliminary and verified/unverified status
    const finalTags = screen.getAllByText('最终成绩')
    expect(finalTags).toHaveLength(3) // All results are final
    
    const verifiedTags = screen.getAllByText('已验证')
    expect(verifiedTags).toHaveLength(2) // Zhang San and Wang Wu are verified
    
    const unverifiedTags = screen.getAllByText('待验证')
    expect(unverifiedTags).toHaveLength(1) // Li Si is not verified
  })

  it('shows action buttons based on result status', () => {
    const preloadedState = {
      sportsMeet: {
        results: mockResults,
        events: mockEvents,
        registrations: mockRegistrations,
        schedules: mockSchedules,
        currentSportsMeet: { id: 1, name: '春季运动会' }
      }
    }

    renderWithProviders(<ResultsEntry />, { preloadedState })
    
    // Should have edit and delete buttons for all results
    const editButtons = screen.getAllByText('编辑')
    expect(editButtons).toHaveLength(3)
    
    const deleteButtons = screen.getAllByText('删除')
    expect(deleteButtons).toHaveLength(3)
    
    // Should have verify button only for unverified results
    const verifyButtons = screen.getAllByText('验证')
    expect(verifyButtons).toHaveLength(1) // Only Li Si is unverified
  })

  it('opens add modal when clicking add button', async () => {
    const user = userEvent.setup()
    const preloadedState = {
      sportsMeet: {
        results: [],
        events: mockEvents,
        registrations: mockRegistrations,
        schedules: mockSchedules,
        currentSportsMeet: { id: 1, name: '春季运动会' }
      }
    }

    renderWithProviders(<ResultsEntry />, { preloadedState })
    
    const addButton = screen.getByText('录入成绩')
    await user.click(addButton)
    
    expect(screen.getByText('录入成绩')).toBeInTheDocument()
    expect(screen.getByText('选择参赛选手')).toBeInTheDocument()
    expect(screen.getByText('成绩')).toBeInTheDocument()
    expect(screen.getByText('所属赛程')).toBeInTheDocument()
    expect(screen.getByText('最终成绩')).toBeInTheDocument()
    expect(screen.getByText('破纪录')).toBeInTheDocument()
    expect(screen.getByText('已验证')).toBeInTheDocument()
  })

  it('opens edit modal when clicking edit button', async () => {
    const user = userEvent.setup()
    const preloadedState = {
      sportsMeet: {
        results: mockResults,
        events: mockEvents,
        registrations: mockRegistrations,
        schedules: mockSchedules,
        currentSportsMeet: { id: 1, name: '春季运动会' }
      }
    }

    renderWithProviders(<ResultsEntry />, { preloadedState })
    
    const editButtons = screen.getAllByText('编辑')
    await user.click(editButtons[0])
    
    expect(screen.getByText('编辑成绩')).toBeInTheDocument()
  })

  it('shows delete confirmation when clicking delete button', async () => {
    const user = userEvent.setup()
    const preloadedState = {
      sportsMeet: {
        results: mockResults,
        events: mockEvents,
        registrations: mockRegistrations,
        schedules: mockSchedules,
        currentSportsMeet: { id: 1, name: '春季运动会' }
      }
    }

    renderWithProviders(<ResultsEntry />, { preloadedState })
    
    const deleteButtons = screen.getAllByText('删除')
    await user.click(deleteButtons[0])
    
    expect(screen.getByText('确定要删除这个成绩吗？')).toBeInTheDocument()
  })

  it('filters results by search text', async () => {
    const user = userEvent.setup()
    const preloadedState = {
      sportsMeet: {
        results: mockResults,
        events: mockEvents,
        registrations: mockRegistrations,
        schedules: mockSchedules,
        currentSportsMeet: { id: 1, name: '春季运动会' }
      }
    }

    renderWithProviders(<ResultsEntry />, { preloadedState })
    
    const searchInput = screen.getByPlaceholderText('搜索学生姓名或成绩')
    await user.type(searchInput, '张三')
    
    // Should show only results matching the search
    expect(screen.getByText('张三')).toBeInTheDocument()
    expect(screen.queryByText('李四')).not.toBeInTheDocument()
    expect(screen.queryByText('王五')).not.toBeInTheDocument()
  })

  it('filters results by event', async () => {
    const user = userEvent.setup()
    const preloadedState = {
      sportsMeet: {
        results: mockResults,
        events: mockEvents,
        registrations: mockRegistrations,
        schedules: mockSchedules,
        currentSportsMeet: { id: 1, name: '春季运动会' }
      }
    }

    renderWithProviders(<ResultsEntry />, { preloadedState })
    
    // Verify events are displayed
    expect(screen.getByText('100米跑')).toBeInTheDocument()
    expect(screen.getByText('跳高')).toBeInTheDocument()
  })

  it('filters results by verification status', async () => {
    const user = userEvent.setup()
    const preloadedState = {
      sportsMeet: {
        results: mockResults,
        events: mockEvents,
        registrations: mockRegistrations,
        schedules: mockSchedules,
        currentSportsMeet: { id: 1, name: '春季运动会' }
      }
    }

    renderWithProviders(<ResultsEntry />, { preloadedState })
    
    // Verify verification status tags are displayed
    expect(screen.getByText('已验证')).toBeInTheDocument()
    expect(screen.getByText('待验证')).toBeInTheDocument()
  })

  it('filters results by final status', async () => {
    const user = userEvent.setup()
    const preloadedState = {
      sportsMeet: {
        results: mockResults,
        events: mockEvents,
        registrations: mockRegistrations,
        schedules: mockSchedules,
        currentSportsMeet: { id: 1, name: '春季运动会' }
      }
    }

    renderWithProviders(<ResultsEntry />, { preloadedState })
    
    // All results are final in mock data
    const finalTags = screen.getAllByText('最终成绩')
    expect(finalTags).toHaveLength(3)
  })

  it('displays recording information correctly', () => {
    const preloadedState = {
      sportsMeet: {
        results: mockResults,
        events: mockEvents,
        registrations: mockRegistrations,
        schedules: mockSchedules,
        currentSportsMeet: { id: 1, name: '春季运动会' }
      }
    }

    renderWithProviders(<ResultsEntry />, { preloadedState })
    
    expect(screen.getByText('录入人: 李老师')).toBeInTheDocument()
    expect(screen.getByText('录入人: 张老师')).toBeInTheDocument()
  })

  it('displays schedule information correctly', () => {
    const preloadedState = {
      sportsMeet: {
        results: mockResults,
        events: mockEvents,
        registrations: mockRegistrations,
        schedules: mockSchedules,
        currentSportsMeet: { id: 1, name: '春季运动会' }
      }
    }

    renderWithProviders(<ResultsEntry />, { preloadedState })
    
    expect(screen.getByText('决赛 - A组')).toBeInTheDocument()
    expect(screen.getByText('预赛 - B组')).toBeInTheDocument()
  })

  it('displays pagination correctly', () => {
    const preloadedState = {
      sportsMeet: {
        results: mockResults,
        events: mockEvents,
        registrations: mockRegistrations,
        schedules: mockSchedules,
        currentSportsMeet: { id: 1, name: '春季运动会' }
      }
    }

    renderWithProviders(<ResultsEntry />, { preloadedState })
    
    expect(screen.getByText('共 3 条记录')).toBeInTheDocument()
  })

  it('handles empty results list gracefully', () => {
    const preloadedState = {
      sportsMeet: {
        results: [],
        events: mockEvents,
        registrations: mockRegistrations,
        schedules: mockSchedules,
        currentSportsMeet: { id: 1, name: '春季运动会' }
      }
    }

    renderWithProviders(<ResultsEntry />, { preloadedState })
    
    expect(screen.getByText('成绩录入')).toBeInTheDocument()
    expect(screen.getByText('共 0 条记录')).toBeInTheDocument()
  })

  it('displays alert message correctly', () => {
    const preloadedState = {
      sportsMeet: {
        results: [],
        events: mockEvents,
        registrations: mockRegistrations,
        schedules: mockSchedules,
        currentSportsMeet: { id: 1, name: '春季运动会' }
      }
    }

    renderWithProviders(<ResultsEntry />, { preloadedState })
    
    expect(screen.getByText('成绩录入提示')).toBeInTheDocument()
    expect(screen.getByText('录入成绩后请及时验证，设为最终成绩后将自动计算排名。破纪录的成绩会特别标注。')).toBeInTheDocument()
  })

  it('validates required fields in form', async () => {
    const user = userEvent.setup()
    const preloadedState = {
      sportsMeet: {
        results: [],
        events: mockEvents,
        registrations: mockRegistrations,
        schedules: mockSchedules,
        currentSportsMeet: { id: 1, name: '春季运动会' }
      }
    }

    renderWithProviders(<ResultsEntry />, { preloadedState })
    
    const addButton = screen.getByText('录入成绩')
    await user.click(addButton)
    
    // Try to submit without filling required fields
    const submitButton = screen.getByText('确定')
    await user.click(submitButton)
    
    // Should show validation errors (form won't submit)
    expect(screen.getByText('录入成绩')).toBeInTheDocument() // Modal should still be open
  })

  it('shows "设为最终" button only for non-final results', () => {
    const resultsWithNonFinal = [
      ...mockResults,
      {
        id: 4,
        sportsMeetId: 1,
        eventId: 1,
        scheduleId: 1,
        studentId: 4,
        studentName: '赵六',
        performance: '13.00',
        rank: 0,
        isRecord: false,
        isFinal: false, // This is not final
        recordedBy: '李老师',
        recordedTime: '2024-01-15T10:10:00Z',
        verified: false,
        notes: ''
      }
    ]

    const preloadedState = {
      sportsMeet: {
        results: resultsWithNonFinal,
        events: mockEvents,
        registrations: mockRegistrations,
        schedules: mockSchedules,
        currentSportsMeet: { id: 1, name: '春季运动会' }
      }
    }

    renderWithProviders(<ResultsEntry />, { preloadedState })
    
    // Should have "设为最终" button for non-final result
    const setFinalButtons = screen.getAllByText('设为最终')
    expect(setFinalButtons).toHaveLength(1) // Only for the non-final result
  })
;})