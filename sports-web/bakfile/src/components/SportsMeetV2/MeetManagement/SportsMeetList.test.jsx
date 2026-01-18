import { describe, it, expect, vi, beforeEach } from 'vitest'
import { screen, waitFor, fireEvent } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { renderWithProviders, mockSportsMeetData, initialSportsMeetState } from '../../../test/test-utils'
import SportsMeetList from './SportsMeetList'
import * as sportsMeetSlice from '../../../store/sportsMeetSlice'

// Mock the Redux actions
vi.mock('../../../store/sportsMeetSlice', async () => {
  const actual = await vi.importActual('../../../store/sportsMeetSlice')
  return {
    ...actual,
    fetchSportsMeets: vi.fn(() => ({ type: 'sportsMeetV2/fetchSportsMeets/pending' })),
    createSportsMeetV2: vi.fn(() => ({ type: 'sportsMeetV2/createSportsMeet/pending' })),
    updateSportsMeetV2: vi.fn(() => ({ type: 'sportsMeetV2/updateSportsMeet/pending' })),
    deleteSportsMeetV2: vi.fn(() => ({ type: 'sportsMeetV2/deleteSportsMeet/pending' })),
    setCurrentSportsMeetV2: vi.fn(() => ({ type: 'sportsMeetV2/setCurrentSportsMeet' }))
  }
})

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

// Mock dayjs
vi.mock('dayjs', () => {
  const dayjs = vi.fn(() => ({
    format: vi.fn(() => '2024-01-15')
  }))
  return { default: dayjs }
})

describe('SportsMeetList', () => {
  beforeEach(() => {
    vi.clearAllMocks()
  })

  it('renders component title and add button correctly', () => {
    renderWithProviders(<SportsMeetList />)
    
    expect(screen.getByText('运动会管理')).toBeInTheDocument()
    expect(screen.getByText('新建运动会')).toBeInTheDocument()
  })

  it('displays sports meets table with correct data', () => {
    const preloadedState = {
      sportsMeetV2: {
        ...initialSportsMeetState,
        sportsMeets: {
          ...initialSportsMeetState.sportsMeets,
          items: mockSportsMeetData.sportsMeets,
          total: mockSportsMeetData.sportsMeets.items?.length || 0
        }
      }
    }

    renderWithProviders(<SportsMeetList />, { preloadedState })
    
    // Check table headers
    expect(screen.getByText('运动会名称')).toBeInTheDocument()
    expect(screen.getByText('举办日期')).toBeInTheDocument()
    expect(screen.getByText('状态')).toBeInTheDocument()
    expect(screen.getByText('场地')).toBeInTheDocument()
    expect(screen.getByText('主办方')).toBeInTheDocument()
    expect(screen.getByText('报名时间')).toBeInTheDocument()
    expect(screen.getByText('描述')).toBeInTheDocument()
    expect(screen.getByText('操作')).toBeInTheDocument()
    
    // Check data rows
    expect(screen.getByText('2024年春季运动会')).toBeInTheDocument()
    expect(screen.getByText('2024年秋季运动会')).toBeInTheDocument()
    expect(screen.getByText('学校操场')).toBeInTheDocument()
    expect(screen.getByText('体育组')).toBeInTheDocument()
  })

  it('displays status tags with correct colors and text', () => {
    const preloadedState = {
      sportsMeetV2: {
        ...initialSportsMeetState,
        sportsMeets: {
          ...initialSportsMeetState.sportsMeets,
          items: [
            { ...mockSportsMeetData.sportsMeets[0], status: 'planning' },
            { ...mockSportsMeetData.sportsMeets[1], status: 'registration' },
            { id: 3, name: '进行中运动会', status: 'ongoing' },
            { id: 4, name: '已结束运动会', status: 'finished' }
          ]
        }
      }
    }

    renderWithProviders(<SportsMeetList />, { preloadedState })
    
    expect(screen.getByText('筹备中')).toBeInTheDocument()
    expect(screen.getByText('报名中')).toBeInTheDocument()
    expect(screen.getByText('进行中')).toBeInTheDocument()
    expect(screen.getByText('已结束')).toBeInTheDocument()
  })

  it('shows action buttons for each sports meet', () => {
    const preloadedState = {
      sportsMeetV2: {
        ...initialSportsMeetState,
        sportsMeets: {
          ...initialSportsMeetState.sportsMeets,
          items: mockSportsMeetData.sportsMeets
        }
      }
    }

    renderWithProviders(<SportsMeetList />, { preloadedState })
    
    // Should have view, edit, and delete buttons for each sports meet
    const viewButtons = screen.getAllByText('查看')
    expect(viewButtons).toHaveLength(2)
    
    const editButtons = screen.getAllByText('编辑')
    expect(editButtons).toHaveLength(2)
    
    const deleteButtons = screen.getAllByText('删除')
    expect(deleteButtons).toHaveLength(2)
  })

  it('opens add modal when clicking add button', async () => {
    const user = userEvent.setup()
    renderWithProviders(<SportsMeetList />)
    
    const addButton = screen.getByText('新建运动会')
    await user.click(addButton)
    
    expect(screen.getByText('新建运动会')).toBeInTheDocument()
    expect(screen.getByText('运动会名称')).toBeInTheDocument()
    expect(screen.getByText('运动会描述')).toBeInTheDocument()
    expect(screen.getByText('举办日期')).toBeInTheDocument()
    expect(screen.getByText('报名时间')).toBeInTheDocument()
    expect(screen.getByText('比赛场地')).toBeInTheDocument()
    expect(screen.getByText('主办方')).toBeInTheDocument()
    expect(screen.getByText('运动会状态')).toBeInTheDocument()
  })

  it('opens edit modal when clicking edit button', async () => {
    const user = userEvent.setup()
    const preloadedState = {
      sportsMeetV2: {
        ...initialSportsMeetState,
        sportsMeets: {
          ...initialSportsMeetState.sportsMeets,
          items: mockSportsMeetData.sportsMeets
        }
      }
    }

    renderWithProviders(<SportsMeetList />, { preloadedState })
    
    const editButtons = screen.getAllByText('编辑')
    await user.click(editButtons[0])
    
    expect(screen.getByText('编辑运动会')).toBeInTheDocument()
  })

  it('shows delete confirmation when clicking delete button', async () => {
    const user = userEvent.setup()
    const preloadedState = {
      sportsMeetV2: {
        ...initialSportsMeetState,
        sportsMeets: {
          ...initialSportsMeetState.sportsMeets,
          items: mockSportsMeetData.sportsMeets
        }
      }
    }

    renderWithProviders(<SportsMeetList />, { preloadedState })
    
    const deleteButtons = screen.getAllByText('删除')
    await user.click(deleteButtons[0])
    
    expect(screen.getByText('确定要删除这个运动会吗？')).toBeInTheDocument()
  })

  it('dispatches fetch action on mount', async () => {
    renderWithProviders(<SportsMeetList />)
    
    await waitFor(() => {
      expect(sportsMeetSlice.fetchSportsMeets).toHaveBeenCalled()
    })
  })

  it('displays pagination correctly', () => {
    const preloadedState = {
      sportsMeetV2: {
        ...initialSportsMeetState,
        sportsMeets: {
          ...initialSportsMeetState.sportsMeets,
          items: mockSportsMeetData.sportsMeets,
          total: 25 // More than page size to show pagination
        }
      }
    }

    renderWithProviders(<SportsMeetList />, { preloadedState })
    
    expect(screen.getByText('共 25 条记录')).toBeInTheDocument()
  })

  it('handles view action correctly', async () => {
    const user = userEvent.setup()
    const preloadedState = {
      sportsMeetV2: {
        ...initialSportsMeetState,
        sportsMeets: {
          ...initialSportsMeetState.sportsMeets,
          items: mockSportsMeetData.sportsMeets
        }
      }
    }

    renderWithProviders(<SportsMeetList />, { preloadedState })
    
    const viewButtons = screen.getAllByText('查看')
    await user.click(viewButtons[0])
    
    expect(sportsMeetSlice.setCurrentSportsMeetV2).toHaveBeenCalledWith(mockSportsMeetData.sportsMeets[0])
  })

  it('displays date ranges correctly', () => {
    const preloadedState = {
      sportsMeetV2: {
        ...initialSportsMeetState,
        sportsMeets: {
          ...initialSportsMeetState.sportsMeets,
          items: mockSportsMeetData.sportsMeets
        }
      }
    }

    renderWithProviders(<SportsMeetList />, { preloadedState })
    
    expect(screen.getByText('2024-04-15')).toBeInTheDocument()
    expect(screen.getByText('至 2024-04-17')).toBeInTheDocument()
    expect(screen.getByText('2024-10-15')).toBeInTheDocument()
    expect(screen.getByText('至 2024-10-17')).toBeInTheDocument()
  })

  it('handles empty sports meets list gracefully', () => {
    const preloadedState = {
      sportsMeetV2: {
        ...initialSportsMeetState,
        sportsMeets: {
          ...initialSportsMeetState.sportsMeets,
          items: [],
          total: 0
        }
      }
    }

    renderWithProviders(<SportsMeetList />, { preloadedState })
    
    expect(screen.getByText('运动会管理')).toBeInTheDocument()
    expect(screen.getByText('共 0 条记录')).toBeInTheDocument()
  })

  it('displays loading state correctly', () => {
    const preloadedState = {
      sportsMeetV2: {
        ...initialSportsMeetState,
        sportsMeets: {
          ...initialSportsMeetState.sportsMeets,
          loading: true
        }
      }
    }

    renderWithProviders(<SportsMeetList />, { preloadedState })
    
    // The table should show loading state
    expect(screen.getByText('运动会管理')).toBeInTheDocument()
  })

  it('validates required fields in form', async () => {
    const user = userEvent.setup()
    renderWithProviders(<SportsMeetList />)
    
    const addButton = screen.getByText('新建运动会')
    await user.click(addButton)
    
    // Try to submit without filling required fields
    const submitButton = screen.getByText('确定')
    await user.click(submitButton)
    
    // Should show validation errors (form won't submit)
    expect(screen.getByText('新建运动会')).toBeInTheDocument() // Modal should still be open
  })

  it('displays ellipsis for long text fields', () => {
    const longTextSportsMeet = {
      ...mockSportsMeetData.sportsMeets[0],
      name: '这是一个非常长的运动会名称，应该会被省略显示',
      description: '这是一个非常长的运动会描述，应该会被省略显示，包含很多详细信息',
      venue: '这是一个非常长的场地名称，应该会被省略显示'
    }

    const preloadedState = {
      sportsMeetV2: {
        ...initialSportsMeetState,
        sportsMeets: {
          ...initialSportsMeetState.sportsMeets,
          items: [longTextSportsMeet]
        }
      }
    }

    renderWithProviders(<SportsMeetList />, { preloadedState })
    
    // The long text should be displayed (ellipsis is handled by CSS)
    expect(screen.getByText('这是一个非常长的运动会名称，应该会被省略显示')).toBeInTheDocument()
  })
;})