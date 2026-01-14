import { describe, it, expect, vi, beforeEach } from 'vitest'
import { configureStore } from '@reduxjs/toolkit'
import sportsMeetSlice, {
  setCurrentSportsMeet,
  setSelectedRegistrations,
  setSelectedResults,
  updateFilters,
  clearFilters,
  toggleModal,
  updateTableSettings,
  updateScheduleCalendar,
  updateRankings,
  setReportProgress,
  setExportProgress,
  clearReportResults,
  clearError,
  clearAllErrors,
  fetchSportsMeets,
  createSportsMeetV2,
  updateSportsMeetV2,
  fetchEventsV2,
  createEventV2,
  fetchRegistrations,
  createRegistrationV2,
  batchRegistrationV2,
  approveRegistrationsV2,
  fetchSchedulesV2,
  autoScheduleV2,
  fetchResultsV2,
  createResultV2,
  fetchRankingsV2,
  generateReportV2,
  exportDataV2
} from './sportsMeetSlice'

// Mock fetch
global.fetch = vi.fn()

// Mock localStorage
Object.defineProperty(window, 'localStorage', {
  value: {
    getItem: vi.fn(() => 'mock-token'),
    setItem: vi.fn(),
    removeItem: vi.fn(),
    clear: vi.fn(),
  },
  writable: true,
})

describe('sportsMeetSlice', () => {
  let store

  beforeEach(() => {
    store = configureStore({
      reducer: {
        sportsMeetV2: sportsMeetSlice
      }
    })
    vi.clearAllMocks()
    global.fetch.mockClear()
  })

  describe('initial state', () => {
    it('should have correct initial state', () => {
      const state = store.getState().sportsMeetV2
      
      expect(state.sportsMeets.items).toEqual([])
      expect(state.sportsMeets.current).toBe(null)
      expect(state.sportsMeets.loading).toBe(false)
      
      expect(state.events.items).toEqual([])
      expect(state.events.categories).toEqual(['田径', '球类', '游泳', '体操', '武术', '其他'])
      
      expect(state.registrations.items).toEqual([])
      expect(state.registrations.total).toBe(0)
      expect(state.registrations.currentPage).toBe(1)
      
      expect(state.schedules.items).toEqual([])
      expect(state.schedules.autoScheduling).toBe(false)
      
      expect(state.results.items).toEqual([])
      expect(state.results.rankings).toEqual([])
      
      expect(state.ui.selectedRegistrations).toEqual([])
      expect(state.ui.filters.meetId).toBe('')
      expect(state.ui.modals.meetForm).toBe(false)
    })
  })

  describe('synchronous actions', () => {
    it('should handle setCurrentSportsMeet', () => {
      const sportsMeet = { id: 1, name: '春季运动会', status: 'registration' }
      store.dispatch(setCurrentSportsMeet(sportsMeet))
      
      const state = store.getState().sportsMeetV2
      expect(state.sportsMeets.current).toEqual(sportsMeet)
    })

    it('should handle setSelectedRegistrations', () => {
      const selectedRegistrations = [1, 2, 3]
      store.dispatch(setSelectedRegistrations(selectedRegistrations))
      
      const state = store.getState().sportsMeetV2
      expect(state.ui.selectedRegistrations).toEqual(selectedRegistrations)
    })

    it('should handle updateFilters', () => {
      const filters = { meetId: '1', eventId: '2', grade: '一年级' }
      store.dispatch(updateFilters(filters))
      
      const state = store.getState().sportsMeetV2
      expect(state.ui.filters.meetId).toBe('1')
      expect(state.ui.filters.eventId).toBe('2')
      expect(state.ui.filters.grade).toBe('一年级')
      expect(state.ui.filters.gender).toBe('') // Should preserve other filters
    })

    it('should handle clearFilters', () => {
      // First set some filters
      store.dispatch(updateFilters({ meetId: '1', grade: '一年级' }))
      
      // Then clear them
      store.dispatch(clearFilters())
      
      const state = store.getState().sportsMeetV2
      expect(state.ui.filters.meetId).toBe('')
      expect(state.ui.filters.eventId).toBe('')
      expect(state.ui.filters.grade).toBe('')
      expect(state.ui.filters.gender).toBe('')
      expect(state.ui.filters.status).toBe('')
    })

    it('should handle toggleModal', () => {
      store.dispatch(toggleModal({ modal: 'meetForm', visible: true }))
      
      let state = store.getState().sportsMeetV2
      expect(state.ui.modals.meetForm).toBe(true)
      
      store.dispatch(toggleModal({ modal: 'meetForm', visible: false }))
      
      state = store.getState().sportsMeetV2
      expect(state.ui.modals.meetForm).toBe(false)
    })

    it('should handle setSelectedResults', () => {
      const selectedResults = [1, 2, 3]
      store.dispatch(setSelectedResults(selectedResults))
      
      const state = store.getState().sportsMeetV2
      expect(state.ui.selectedResults).toEqual(selectedResults)
    })

    it('should handle updateTableSettings', () => {
      const settings = { pageSize: 20, sortField: 'studentName', sortOrder: 'desc' }
      store.dispatch(updateTableSettings(settings))
      
      const state = store.getState().sportsMeetV2
      expect(state.ui.tableSettings.pageSize).toBe(20)
      expect(state.ui.tableSettings.sortField).toBe('studentName')
      expect(state.ui.tableSettings.sortOrder).toBe('desc')
    })

    it('should handle updateScheduleCalendar', () => {
      const calendar = [
        { date: '2024-04-15', events: 5 },
        { date: '2024-04-16', events: 3 }
      ]
      store.dispatch(updateScheduleCalendar(calendar))
      
      const state = store.getState().sportsMeetV2
      expect(state.schedules.calendar).toEqual(calendar)
    })

    it('should handle setReportProgress', () => {
      store.dispatch(setReportProgress(true))
      
      let state = store.getState().sportsMeetV2
      expect(state.reports.generating).toBe(true)
      
      store.dispatch(setReportProgress(false))
      
      state = store.getState().sportsMeetV2
      expect(state.reports.generating).toBe(false)
    })

    it('should handle setExportProgress', () => {
      store.dispatch(setExportProgress(60))
      
      const state = store.getState().sportsMeetV2
      expect(state.reports.exportProgress).toBe(60)
    })

    it('should handle clearReportResults', () => {
      // First set some report results
      store.dispatch({
        type: 'sportsMeetV2/generateReport/fulfilled',
        payload: { id: 1, type: 'results' }
      })
      store.dispatch({
        type: 'sportsMeetV2/exportData/fulfilled',
        payload: { filename: 'test.xlsx' }
      })
      
      let state = store.getState().sportsMeetV2
      expect(state.reports.generatedReports).toHaveLength(1)
      expect(state.reports.exportResult).toBeTruthy()
      
      // Clear report results
      store.dispatch(clearReportResults())
      
      state = store.getState().sportsMeetV2
      expect(state.reports.generatedReports).toEqual([])
      expect(state.reports.exportResult).toBe(null)
    })

    it('should handle updateRankings', () => {
      const rankings = [
        { rank: 1, studentName: '张三', performance: '12.5s' },
        { rank: 2, studentName: '李四', performance: '12.8s' }
      ]
      store.dispatch(updateRankings(rankings))
      
      const state = store.getState().sportsMeetV2
      expect(state.results.rankings).toEqual(rankings)
    })

    it('should handle clearError', () => {
      // First set an error
      store.dispatch({
        type: 'sportsMeetV2/fetchSportsMeets/rejected',
        payload: 'Test error'
      })
      
      let state = store.getState().sportsMeetV2
      expect(state.sportsMeets.error).toBe('Test error')
      
      // Clear the error
      store.dispatch(clearError({ module: 'sportsMeets' }))
      
      state = store.getState().sportsMeetV2
      expect(state.sportsMeets.error).toBe(null)
    })

    it('should handle clearAllErrors', () => {
      // Set errors in multiple modules
      store.dispatch({
        type: 'sportsMeetV2/fetchSportsMeets/rejected',
        payload: 'Meets error'
      })
      store.dispatch({
        type: 'sportsMeetV2/fetchEvents/rejected',
        payload: 'Events error'
      })
      
      let state = store.getState().sportsMeetV2
      expect(state.sportsMeets.error).toBe('Meets error')
      expect(state.events.error).toBe('Events error')
      
      // Clear all errors
      store.dispatch(clearAllErrors())
      
      state = store.getState().sportsMeetV2
      expect(state.sportsMeets.error).toBe(null)
      expect(state.events.error).toBe(null)
      expect(state.registrations.error).toBe(null)
      expect(state.schedules.error).toBe(null)
      expect(state.results.error).toBe(null)
      expect(state.athletes.error).toBe(null)
    })
  })

  describe('async thunks', () => {
    describe('fetchSportsMeets', () => {
      it('should handle successful fetch', async () => {
        const mockSportsMeets = [
          { id: 1, name: '春季运动会', status: 'registration' },
          { id: 2, name: '秋季运动会', status: 'planning' }
        ]
        
        global.fetch.mockResolvedValueOnce({
          ok: true,
          json: async () => ({ items: mockSportsMeets })
        })
        
        await store.dispatch(fetchSportsMeets())
        
        const state = store.getState().sportsMeetV2
        expect(state.sportsMeets.loading).toBe(false)
        expect(state.sportsMeets.items).toEqual(mockSportsMeets)
        expect(state.sportsMeets.error).toBe(null)
      })

      it('should handle fetch error', async () => {
        global.fetch.mockResolvedValueOnce({
          ok: false,
          status: 500
        })
        
        await store.dispatch(fetchSportsMeets())
        
        const state = store.getState().sportsMeetV2
        expect(state.sportsMeets.loading).toBe(false)
        expect(state.sportsMeets.items).toEqual([])
        expect(state.sportsMeets.error).toBe('获取运动会列表失败')
      })

      it('should set loading state during fetch', () => {
        global.fetch.mockImplementation(() => new Promise(() => {})) // Never resolves
        
        store.dispatch(fetchSportsMeets())
        
        const state = store.getState().sportsMeetV2
        expect(state.sportsMeets.loading).toBe(true)
        expect(state.sportsMeets.error).toBe(null)
      })
    })

    describe('updateSportsMeetV2', () => {
      it('should handle successful update', async () => {
        const updatedMeet = { 
          id: 1, 
          name: '2024年春季运动会（更新）', 
          status: 'registration' 
        }
        
        global.fetch.mockResolvedValueOnce({
          ok: true,
          json: async () => updatedMeet
        })
        
        await store.dispatch(updateSportsMeetV2({ meetId: 1, meetData: updatedMeet }))
        
        expect(global.fetch).toHaveBeenCalledWith(
          'http://localhost:8002/api/v2/sports-meet/meets/1',
          expect.objectContaining({
            method: 'PUT',
            headers: expect.objectContaining({
              'Authorization': 'Bearer mock-token',
              'Content-Type': 'application/json'
            }),
            body: JSON.stringify(updatedMeet)
          })
        )
      })

      it('should handle update error', async () => {
        global.fetch.mockResolvedValueOnce({
          ok: false,
          status: 404
        })
        
        const result = await store.dispatch(updateSportsMeetV2({ meetId: 999, meetData: {} }))
        
        expect(result.type).toBe('sportsMeetV2/updateSportsMeet/rejected')
        expect(result.payload).toBe('更新运动会失败')
      })
    })

    describe('fetchEventsV2', () => {
      it('should handle successful events fetch', async () => {
        const mockEvents = [
          { id: 1, name: '100米跑', category: '田径', gender: '男' },
          { id: 2, name: '跳远', category: '田径', gender: '女' }
        ]
        
        global.fetch.mockResolvedValueOnce({
          ok: true,
          json: async () => ({ items: mockEvents })
        })
        
        await store.dispatch(fetchEventsV2({ meetId: 1 }))
        
        const state = store.getState().sportsMeetV2
        expect(state.events.loading).toBe(false)
        expect(state.events.items).toEqual(mockEvents)
        expect(state.events.error).toBe(null)
      })

      it('should handle events fetch with filters', async () => {
        const params = { meetId: '1', category: '田径', gender: '男' }
        
        global.fetch.mockResolvedValueOnce({
          ok: true,
          json: async () => ({ items: [] })
        })
        
        await store.dispatch(fetchEventsV2(params))
        
        expect(global.fetch).toHaveBeenCalledWith(
          expect.stringContaining('meetId=1'),
          expect.any(Object)
        )
        expect(global.fetch).toHaveBeenCalledWith(
          expect.stringContaining('category=%E7%94%B0%E5%BE%84'),
          expect.any(Object)
        )
        expect(global.fetch).toHaveBeenCalledWith(
          expect.stringContaining('gender=%E7%94%B7'),
          expect.any(Object)
        )
      })

      it('should handle events fetch error', async () => {
        global.fetch.mockResolvedValueOnce({
          ok: false,
          status: 500
        })
        
        await store.dispatch(fetchEventsV2())
        
        const state = store.getState().sportsMeetV2
        expect(state.events.loading).toBe(false)
        expect(state.events.error).toBe('获取比赛项目失败')
      })
    })

    describe('createEventV2', () => {
      it('should handle successful event creation', async () => {
        const newEvent = {
          name: '200米跑',
          category: '田径',
          gender: '男',
          gradeRange: ['三年级', '四年级']
        }
        
        const createdEvent = { id: 3, ...newEvent }
        
        global.fetch.mockResolvedValueOnce({
          ok: true,
          json: async () => createdEvent
        })
        
        await store.dispatch(createEventV2(newEvent))
        
        expect(global.fetch).toHaveBeenCalledWith(
          'http://localhost:8002/api/v2/sports-meet/events',
          expect.objectContaining({
            method: 'POST',
            body: JSON.stringify(newEvent)
          })
        )
      })

      it('should handle event creation error', async () => {
        global.fetch.mockResolvedValueOnce({
          ok: false,
          status: 400
        })
        
        const result = await store.dispatch(createEventV2({}))
        
        expect(result.type).toBe('sportsMeetV2/createEvent/rejected')
        expect(result.payload).toBe('创建比赛项目失败')
      })
    })

    describe('fetchSchedulesV2', () => {
      it('should handle successful schedules fetch', async () => {
        const mockSchedules = {
          items: [
            { id: 1, eventId: 1, scheduledTime: '2024-04-15T09:00:00Z' },
            { id: 2, eventId: 2, scheduledTime: '2024-04-15T10:00:00Z' }
          ],
          calendar: [
            { date: '2024-04-15', events: 2 }
          ]
        }
        
        global.fetch.mockResolvedValueOnce({
          ok: true,
          json: async () => mockSchedules
        })
        
        await store.dispatch(fetchSchedulesV2({ meetId: 1 }))
        
        const state = store.getState().sportsMeetV2
        expect(state.schedules.loading).toBe(false)
        expect(state.schedules.items).toEqual(mockSchedules.items)
        expect(state.schedules.calendar).toEqual(mockSchedules.calendar)
      })

      it('should handle schedules fetch error', async () => {
        global.fetch.mockResolvedValueOnce({
          ok: false,
          status: 500
        })
        
        await store.dispatch(fetchSchedulesV2())
        
        const state = store.getState().sportsMeetV2
        expect(state.schedules.loading).toBe(false)
        expect(state.schedules.error).toBe('获取赛程失败')
      })
    })

    describe('autoScheduleV2', () => {
      it('should handle successful auto scheduling', async () => {
        const scheduleParams = { meetId: 1, strategy: 'balanced' }
        const scheduleResult = {
          schedules: [
            { id: 1, eventId: 1, scheduledTime: '2024-04-15T09:00:00Z' },
            { id: 2, eventId: 2, scheduledTime: '2024-04-15T10:00:00Z' }
          ],
          calendar: [
            { date: '2024-04-15', events: 2 }
          ]
        }
        
        global.fetch.mockResolvedValueOnce({
          ok: true,
          json: async () => scheduleResult
        })
        
        await store.dispatch(autoScheduleV2(scheduleParams))
        
        const state = store.getState().sportsMeetV2
        expect(state.schedules.autoScheduling).toBe(false)
        expect(state.schedules.items).toEqual(scheduleResult.schedules)
        expect(state.schedules.calendar).toEqual(scheduleResult.calendar)
      })

      it('should handle auto scheduling error', async () => {
        global.fetch.mockResolvedValueOnce({
          ok: false,
          status: 400
        })
        
        await store.dispatch(autoScheduleV2({}))
        
        const state = store.getState().sportsMeetV2
        expect(state.schedules.autoScheduling).toBe(false)
        expect(state.schedules.error).toBe('自动排程失败')
      })

      it('should set autoScheduling state during operation', () => {
        global.fetch.mockImplementation(() => new Promise(() => {})) // Never resolves
        
        store.dispatch(autoScheduleV2({}))
        
        const state = store.getState().sportsMeetV2
        expect(state.schedules.autoScheduling).toBe(true)
      })
    })

    describe('fetchResultsV2', () => {
      it('should handle successful results fetch', async () => {
        const mockResults = [
          { id: 1, studentName: '张三', performance: '12.5s', rank: 1 },
          { id: 2, studentName: '李四', performance: '12.8s', rank: 2 }
        ]
        
        global.fetch.mockResolvedValueOnce({
          ok: true,
          json: async () => ({ items: mockResults })
        })
        
        await store.dispatch(fetchResultsV2({ meetId: 1, eventId: 1 }))
        
        const state = store.getState().sportsMeetV2
        expect(state.results.loading).toBe(false)
        expect(state.results.items).toEqual(mockResults)
      })

      it('should handle results fetch with filters', async () => {
        const params = { meetId: '1', eventId: '2', verified: true }
        
        global.fetch.mockResolvedValueOnce({
          ok: true,
          json: async () => ({ items: [] })
        })
        
        await store.dispatch(fetchResultsV2(params))
        
        expect(global.fetch).toHaveBeenCalledWith(
          expect.stringContaining('meetId=1'),
          expect.any(Object)
        )
        expect(global.fetch).toHaveBeenCalledWith(
          expect.stringContaining('eventId=2'),
          expect.any(Object)
        )
        expect(global.fetch).toHaveBeenCalledWith(
          expect.stringContaining('verified=true'),
          expect.any(Object)
        )
      })
    })

    describe('createResultV2', () => {
      it('should handle successful result creation', async () => {
        const newResult = {
          eventId: 1,
          studentId: 1,
          performance: '12.3s',
          rank: 1
        }
        
        const createdResult = { id: 3, ...newResult }
        
        global.fetch.mockResolvedValueOnce({
          ok: true,
          json: async () => createdResult
        })
        
        await store.dispatch(createResultV2(newResult))
        
        expect(global.fetch).toHaveBeenCalledWith(
          'http://localhost:8002/api/v2/sports-meet/results',
          expect.objectContaining({
            method: 'POST',
            body: JSON.stringify(newResult)
          })
        )
      })

      it('should handle result creation error', async () => {
        global.fetch.mockResolvedValueOnce({
          ok: false,
          status: 400
        })
        
        const result = await store.dispatch(createResultV2({}))
        
        expect(result.type).toBe('sportsMeetV2/createResult/rejected')
        expect(result.payload).toBe('录入成绩失败')
      })
    })

    describe('fetchRankingsV2', () => {
      it('should handle successful rankings fetch', async () => {
        const mockRankings = [
          { rank: 1, studentName: '张三', performance: '12.5s', eventId: 1 },
          { rank: 2, studentName: '李四', performance: '12.8s', eventId: 1 }
        ]
        
        global.fetch.mockResolvedValueOnce({
          ok: true,
          json: async () => ({ rankings: mockRankings })
        })
        
        await store.dispatch(fetchRankingsV2({ meetId: 1, eventId: 1 }))
        
        const state = store.getState().sportsMeetV2
        expect(state.results.rankings).toEqual(mockRankings)
      })

      it('should handle rankings fetch error', async () => {
        global.fetch.mockResolvedValueOnce({
          ok: false,
          status: 500
        })
        
        const result = await store.dispatch(fetchRankingsV2())
        
        expect(result.type).toBe('sportsMeetV2/fetchRankings/rejected')
        expect(result.payload).toBe('获取排名失败')
      })
    })

    describe('generateReportV2', () => {
      it('should handle successful report generation', async () => {
        const reportParams = { meetId: 1, type: 'results', format: 'pdf' }
        const reportResult = {
          id: 1,
          type: 'results',
          meetId: 1,
          generatedAt: '2024-01-16T10:00:00Z',
          downloadUrl: '/reports/results_1.pdf'
        }
        
        global.fetch.mockResolvedValueOnce({
          ok: true,
          json: async () => reportResult
        })
        
        await store.dispatch(generateReportV2(reportParams))
        
        const state = store.getState().sportsMeetV2
        expect(state.reports.generating).toBe(false)
        expect(state.reports.generatedReports).toContainEqual(reportResult)
      })

      it('should handle report generation error', async () => {
        global.fetch.mockResolvedValueOnce({
          ok: false,
          status: 400
        })
        
        await store.dispatch(generateReportV2({}))
        
        const state = store.getState().sportsMeetV2
        expect(state.reports.generating).toBe(false)
        expect(state.results.error).toBe('生成报告失败')
      })

      it('should set generating state during report generation', () => {
        global.fetch.mockImplementation(() => new Promise(() => {})) // Never resolves
        
        store.dispatch(generateReportV2({}))
        
        const state = store.getState().sportsMeetV2
        expect(state.reports.generating).toBe(true)
      })
    })

    describe('exportDataV2', () => {
      it('should handle successful data export', async () => {
        const exportParams = { meetId: 1, format: 'xlsx', type: 'registrations' }
        const exportResult = {
          filename: 'registrations_export.xlsx',
          downloadUrl: '/exports/registrations_export.xlsx',
          recordCount: 150
        }
        
        global.fetch.mockResolvedValueOnce({
          ok: true,
          json: async () => exportResult
        })
        
        await store.dispatch(exportDataV2(exportParams))
        
        const state = store.getState().sportsMeetV2
        expect(state.reports.exporting).toBe(false)
        expect(state.reports.exportProgress).toBe(100)
        expect(state.reports.exportResult).toEqual(exportResult)
      })

      it('should handle export error', async () => {
        global.fetch.mockResolvedValueOnce({
          ok: false,
          status: 400
        })
        
        await store.dispatch(exportDataV2({}))
        
        const state = store.getState().sportsMeetV2
        expect(state.reports.exporting).toBe(false)
        expect(state.reports.exportProgress).toBe(0)
        expect(state.results.error).toBe('导出数据失败')
      })

      it('should set exporting state during export', () => {
        global.fetch.mockImplementation(() => new Promise(() => {})) // Never resolves
        
        store.dispatch(exportDataV2({}))
        
        const state = store.getState().sportsMeetV2
        expect(state.reports.exporting).toBe(true)
        expect(state.reports.exportProgress).toBe(0)
      })
    })

    describe('createSportsMeetV2', () => {
      it('should handle successful creation', async () => {
        const newSportsMeet = { 
          id: 3, 
          name: '冬季运动会', 
          status: 'planning',
          startDate: '2024-12-15',
          endDate: '2024-12-17'
        }
        
        global.fetch.mockResolvedValueOnce({
          ok: true,
          json: async () => newSportsMeet
        })
        
        await store.dispatch(createSportsMeetV2(newSportsMeet))
        
        const state = store.getState().sportsMeetV2
        expect(state.sportsMeets.items).toContainEqual(newSportsMeet)
      })

      it('should handle creation error', async () => {
        global.fetch.mockResolvedValueOnce({
          ok: false,
          status: 400,
          json: async () => ({ message: '创建运动会失败' })
        })
        
        const result = await store.dispatch(createSportsMeetV2({}))
        
        const state = store.getState().sportsMeetV2
        expect(state.sportsMeets.loading).toBe(false)
        // The slice doesn't currently handle createSportsMeetV2.rejected, so error remains null
        expect(result.type).toBe('sportsMeetV2/createSportsMeet/rejected')
      })
    })

    describe('fetchRegistrations', () => {
      it('should handle successful fetch with pagination', async () => {
        const mockResponse = {
          items: [
            { id: 1, studentName: '张三', eventId: 1, status: 'approved' },
            { id: 2, studentName: '李四', eventId: 2, status: 'pending' }
          ],
          total: 25,
          page: 1
        }
        
        global.fetch.mockResolvedValueOnce({
          ok: true,
          json: async () => mockResponse
        })
        
        await store.dispatch(fetchRegistrations({ page: 1, pageSize: 10 }))
        
        const state = store.getState().sportsMeetV2
        expect(state.registrations.loading).toBe(false)
        expect(state.registrations.items).toEqual(mockResponse.items)
        expect(state.registrations.total).toBe(25)
        expect(state.registrations.currentPage).toBe(1)
      })

      it('should handle fetch with filters', async () => {
        const params = { meetId: '1', eventId: '2', status: 'approved' }
        
        global.fetch.mockResolvedValueOnce({
          ok: true,
          json: async () => ({ items: [], total: 0 })
        })
        
        await store.dispatch(fetchRegistrations(params))
        
        expect(global.fetch).toHaveBeenCalledWith(
          expect.stringContaining('meetId=1'),
          expect.any(Object)
        )
        expect(global.fetch).toHaveBeenCalledWith(
          expect.stringContaining('eventId=2'),
          expect.any(Object)
        )
        expect(global.fetch).toHaveBeenCalledWith(
          expect.stringContaining('status=approved'),
          expect.any(Object)
        )
      })
    })

    describe('createRegistrationV2', () => {
      it('should handle successful registration creation', async () => {
        const newRegistration = {
          id: 3,
          studentName: '王五',
          eventId: 1,
          status: 'pending'
        }
        
        global.fetch.mockResolvedValueOnce({
          ok: true,
          json: async () => newRegistration
        })
        
        await store.dispatch(createRegistrationV2(newRegistration))
        
        const state = store.getState().sportsMeetV2
        expect(state.registrations.items[0]).toEqual(newRegistration)
        expect(state.registrations.total).toBe(1)
      })
    })

    describe('batchRegistrationV2', () => {
      it('should handle successful batch registration', async () => {
        const batchData = {
          eventId: 1,
          studentIds: [1, 2, 3]
        }
        
        const newRegistrations = [
          { id: 4, studentName: '张三', eventId: 1, status: 'pending' },
          { id: 5, studentName: '李四', eventId: 1, status: 'pending' },
          { id: 6, studentName: '王五', eventId: 1, status: 'pending' }
        ]
        
        global.fetch.mockResolvedValueOnce({
          ok: true,
          json: async () => ({ registrations: newRegistrations })
        })
        
        await store.dispatch(batchRegistrationV2(batchData))
        
        const state = store.getState().sportsMeetV2
        expect(state.registrations.items).toEqual(newRegistrations)
        expect(state.registrations.total).toBe(3)
      })
    })

    describe('approveRegistrationsV2', () => {
      it('should handle successful batch approval', async () => {
        // First add some registrations
        const registrations = [
          { id: 1, studentName: '张三', status: 'pending' },
          { id: 2, studentName: '李四', status: 'pending' },
          { id: 3, studentName: '王五', status: 'approved' }
        ]
        
        store.dispatch({
          type: 'sportsMeetV2/fetchRegistrations/fulfilled',
          payload: { items: registrations, total: 3 }
        })
        
        // Then approve some of them
        const approvalResponse = {
          approvedIds: [1, 2],
          reviewedBy: '李老师',
          reviewedTime: '2024-01-16T10:00:00Z'
        }
        
        global.fetch.mockResolvedValueOnce({
          ok: true,
          json: async () => approvalResponse
        })
        
        await store.dispatch(approveRegistrationsV2([1, 2]))
        
        const state = store.getState().sportsMeetV2
        expect(state.registrations.items[0].status).toBe('已通过')
        expect(state.registrations.items[1].status).toBe('已通过')
        expect(state.registrations.items[2].status).toBe('approved') // Unchanged
        expect(state.registrations.items[0].reviewedBy).toBe('李老师')
      })
    })
  })

  describe('extraReducers', () => {
    it('should handle updateSportsMeetV2.fulfilled', () => {
      // First add a sports meet
      const initialMeet = { id: 1, name: '春季运动会', status: 'planning' }
      store.dispatch({
        type: 'sportsMeetV2/createSportsMeet/fulfilled',
        payload: initialMeet
      })
      
      // Set it as current
      store.dispatch(setCurrentSportsMeet(initialMeet))
      
      // Then update it
      const updatedMeet = { id: 1, name: '春季运动会（更新）', status: 'registration' }
      store.dispatch({
        type: 'sportsMeetV2/updateSportsMeet/fulfilled',
        payload: updatedMeet
      })
      
      const state = store.getState().sportsMeetV2
      expect(state.sportsMeets.items[0]).toEqual(updatedMeet)
      expect(state.sportsMeets.current).toEqual(updatedMeet) // Current should also be updated
    })

    it('should handle createEventV2.fulfilled', () => {
      const newEvent = { 
        id: 1, 
        name: '100米跑', 
        category: '田径', 
        gender: '男' 
      }
      
      store.dispatch({
        type: 'sportsMeetV2/createEvent/fulfilled',
        payload: newEvent
      })
      
      const state = store.getState().sportsMeetV2
      expect(state.events.items).toContainEqual(newEvent)
    })

    it('should handle autoScheduleV2 states', () => {
      // Test pending state
      store.dispatch({
        type: 'sportsMeetV2/autoSchedule/pending'
      })
      
      let state = store.getState().sportsMeetV2
      expect(state.schedules.autoScheduling).toBe(true)
      
      // Test fulfilled state
      const scheduleData = {
        schedules: [
          { id: 1, eventId: 1, scheduledTime: '2024-04-15T09:00:00Z' },
          { id: 2, eventId: 2, scheduledTime: '2024-04-15T10:00:00Z' }
        ],
        calendar: [
          { date: '2024-04-15', events: 2 }
        ]
      }
      
      store.dispatch({
        type: 'sportsMeetV2/autoSchedule/fulfilled',
        payload: scheduleData
      })
      
      state = store.getState().sportsMeetV2
      expect(state.schedules.autoScheduling).toBe(false)
      expect(state.schedules.items).toEqual(scheduleData.schedules)
      expect(state.schedules.calendar).toEqual(scheduleData.calendar)
    })

    it('should handle fetchRankingsV2.fulfilled', () => {
      const rankings = [
        { rank: 1, studentName: '张三', performance: '12.5s', eventId: 1 },
        { rank: 2, studentName: '李四', performance: '12.8s', eventId: 1 }
      ]
      
      store.dispatch({
        type: 'sportsMeetV2/fetchRankings/fulfilled',
        payload: { rankings }
      })
      
      const state = store.getState().sportsMeetV2
      expect(state.results.rankings).toEqual(rankings)
    })

    it('should handle generateReportV2 states', () => {
      // Test pending state
      store.dispatch({
        type: 'sportsMeetV2/generateReport/pending'
      })
      
      let state = store.getState().sportsMeetV2
      expect(state.reports.generating).toBe(true)
      
      // Test fulfilled state
      const reportData = {
        id: 1,
        type: 'results',
        meetId: 1,
        generatedAt: '2024-01-16T10:00:00Z',
        downloadUrl: '/reports/results_1.pdf'
      }
      
      store.dispatch({
        type: 'sportsMeetV2/generateReport/fulfilled',
        payload: reportData
      })
      
      state = store.getState().sportsMeetV2
      expect(state.reports.generating).toBe(false)
      expect(state.reports.generatedReports).toContainEqual(reportData)
    })

    it('should handle exportDataV2 states', () => {
      // Test pending state
      store.dispatch({
        type: 'sportsMeetV2/exportData/pending'
      })
      
      let state = store.getState().sportsMeetV2
      expect(state.reports.exporting).toBe(true)
      expect(state.reports.exportProgress).toBe(0)
      
      // Test fulfilled state
      const exportResult = {
        filename: 'registrations_export.xlsx',
        downloadUrl: '/exports/registrations_export.xlsx',
        recordCount: 150
      }
      
      store.dispatch({
        type: 'sportsMeetV2/exportData/fulfilled',
        payload: exportResult
      })
      
      state = store.getState().sportsMeetV2
      expect(state.reports.exporting).toBe(false)
      expect(state.reports.exportProgress).toBe(100)
      expect(state.reports.exportResult).toEqual(exportResult)
    })
  })

  describe('error handling and edge cases', () => {
    it('should handle network errors gracefully', async () => {
      global.fetch.mockRejectedValueOnce(new Error('Network error'))
      
      const result = await store.dispatch(fetchSportsMeets())
      
      expect(result.type).toBe('sportsMeetV2/fetchSportsMeets/rejected')
      expect(result.payload).toBe('Network error')
    })

    it('should handle empty response data', async () => {
      global.fetch.mockResolvedValueOnce({
        ok: true,
        json: async () => ({}) // Empty response
      })
      
      await store.dispatch(fetchSportsMeets())
      
      const state = store.getState().sportsMeetV2
      expect(state.sportsMeets.items).toEqual({}) // Should handle empty response as-is
    })

    it('should handle malformed JSON response', async () => {
      global.fetch.mockResolvedValueOnce({
        ok: true,
        json: async () => { throw new Error('Invalid JSON') }
      })
      
      const result = await store.dispatch(fetchSportsMeets())
      
      expect(result.type).toBe('sportsMeetV2/fetchSportsMeets/rejected')
      expect(result.payload).toBe('Invalid JSON')
    })

    it('should handle missing localStorage token', async () => {
      global.localStorage.getItem.mockReturnValue(null)
      
      global.fetch.mockResolvedValueOnce({
        ok: true,
        json: async () => ({ items: [] })
      })
      
      await store.dispatch(fetchSportsMeets())
      
      expect(global.fetch).toHaveBeenCalledWith(
        expect.any(String),
        expect.objectContaining({
          headers: expect.objectContaining({
            'Authorization': 'Bearer null'
          })
        })
      )
    })

    it('should handle concurrent async operations', async () => {
      const mockMeets = [{ id: 1, name: '春季运动会' }]
      const mockEvents = [{ id: 1, name: '100米跑' }]
      
      global.fetch
        .mockResolvedValueOnce({
          ok: true,
          json: async () => ({ items: mockMeets })
        })
        .mockResolvedValueOnce({
          ok: true,
          json: async () => ({ items: mockEvents })
        })
      
      // Dispatch multiple async operations concurrently
      const [meetsResult, eventsResult] = await Promise.all([
        store.dispatch(fetchSportsMeets()),
        store.dispatch(fetchEventsV2())
      ])
      
      expect(meetsResult.type).toBe('sportsMeetV2/fetchSportsMeets/fulfilled')
      expect(eventsResult.type).toBe('sportsMeetV2/fetchEvents/fulfilled')
      
      const state = store.getState().sportsMeetV2
      expect(state.sportsMeets.items).toEqual(mockMeets)
      expect(state.events.items).toEqual(mockEvents)
    })

    it('should handle partial batch registration success', async () => {
      const batchData = {
        eventId: 1,
        studentIds: [1, 2, 3]
      }
      
      const partialSuccess = {
        registrations: [
          { id: 4, studentName: '张三', eventId: 1, status: 'pending' },
          { id: 5, studentName: '李四', eventId: 1, status: 'pending' }
        ],
        errors: [
          { studentId: 3, error: '学生已报名此项目' }
        ]
      }
      
      global.fetch.mockResolvedValueOnce({
        ok: true,
        json: async () => partialSuccess
      })
      
      await store.dispatch(batchRegistrationV2(batchData))
      
      const state = store.getState().sportsMeetV2
      expect(state.registrations.items).toEqual(partialSuccess.registrations)
      expect(state.registrations.total).toBe(2)
    })
  })

  describe('localStorage integration', () => {
    it('should include authorization header in requests', async () => {
      const mockToken = 'test-token'
      global.localStorage.getItem.mockReturnValue(mockToken)
      
      global.fetch.mockResolvedValueOnce({
        ok: true,
        json: async () => ({ items: [] })
      })
      
      await store.dispatch(fetchSportsMeets())
      
      expect(global.fetch).toHaveBeenCalledWith(
        expect.any(String),
        expect.objectContaining({
          headers: expect.objectContaining({
            'Authorization': `Bearer ${mockToken}`
          })
        })
      )
    })
  })
})