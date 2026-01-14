import { describe, it, expect, vi, beforeEach } from 'vitest'
import { configureStore } from '@reduxjs/toolkit'
import physicalTestSlice, {
  setSelectedRecords,
  updateFilters,
  clearFilters,
  toggleModal,
  updateTableSettings,
  setBatchImportProgress,
  setBatchExportProgress,
  clearBatchResults,
  clearError,
  clearAllErrors,
  fetchTestItemsV2,
  createTestItemV2,
  updateTestItemV2,
  deleteTestItemV2,
  fetchTestRecordsV2,
  createTestRecordV2,
  batchImportRecordsV2,
  approveRecordsV2,
  fetchStatisticsV2,
  fetchNationalStandardsV2,
  exportDataV2
} from './physicalTestSlice'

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

describe('physicalTestSlice', () => {
  let store

  beforeEach(() => {
    store = configureStore({
      reducer: {
        physicalTestV2: physicalTestSlice
      }
    })
    vi.clearAllMocks()
    global.fetch.mockClear()
  })

  describe('initial state', () => {
    it('should have correct initial state', () => {
      const state = store.getState().physicalTestV2
      
      expect(state.testItems.items).toEqual([])
      expect(state.testItems.loading).toBe(false)
      expect(state.testItems.error).toBe(null)
      
      expect(state.testRecords.items).toEqual([])
      expect(state.testRecords.total).toBe(0)
      expect(state.testRecords.currentPage).toBe(1)
      expect(state.testRecords.pageSize).toBe(10)
      
      expect(state.statistics.summary.totalStudents).toBe(0)
      expect(state.statistics.summary.testedStudents).toBe(0)
      expect(state.statistics.summary.averageScore).toBe(0)
      
      expect(state.ui.selectedRecords).toEqual([])
      expect(state.ui.filters.grade).toBe('')
      expect(state.ui.filters.className).toBe('')
      expect(state.ui.modals.recordForm).toBe(false)
    })
  })

  describe('synchronous actions', () => {
    it('should handle setSelectedRecords', () => {
      const selectedRecords = [1, 2, 3]
      store.dispatch(setSelectedRecords(selectedRecords))
      
      const state = store.getState().physicalTestV2
      expect(state.ui.selectedRecords).toEqual(selectedRecords)
    })

    it('should handle updateFilters', () => {
      const filters = { grade: '一年级', className: '一班' }
      store.dispatch(updateFilters(filters))
      
      const state = store.getState().physicalTestV2
      expect(state.ui.filters.grade).toBe('一年级')
      expect(state.ui.filters.className).toBe('一班')
      expect(state.ui.filters.gender).toBe('') // Should preserve other filters
    })

    it('should handle clearFilters', () => {
      // First set some filters
      store.dispatch(updateFilters({ grade: '一年级', className: '一班' }))
      
      // Then clear them
      store.dispatch(clearFilters())
      
      const state = store.getState().physicalTestV2
      expect(state.ui.filters.grade).toBe('')
      expect(state.ui.filters.className).toBe('')
      expect(state.ui.filters.gender).toBe('')
      expect(state.ui.filters.approved).toBe(null)
    })

    it('should handle toggleModal', () => {
      store.dispatch(toggleModal({ modal: 'recordForm', visible: true }))
      
      let state = store.getState().physicalTestV2
      expect(state.ui.modals.recordForm).toBe(true)
      
      store.dispatch(toggleModal({ modal: 'recordForm', visible: false }))
      
      state = store.getState().physicalTestV2
      expect(state.ui.modals.recordForm).toBe(false)
    })

    it('should handle updateTableSettings', () => {
      const settings = { pageSize: 20, sortField: 'name', sortOrder: 'asc' }
      store.dispatch(updateTableSettings(settings))
      
      const state = store.getState().physicalTestV2
      expect(state.ui.tableSettings.pageSize).toBe(20)
      expect(state.ui.tableSettings.sortField).toBe('name')
      expect(state.ui.tableSettings.sortOrder).toBe('asc')
    })

    it('should handle clearError', () => {
      // First set an error by dispatching a rejected action
      store.dispatch({
        type: 'physicalTestV2/fetchTestItems/rejected',
        payload: 'Test error'
      })
      
      let state = store.getState().physicalTestV2
      expect(state.testItems.error).toBe('Test error')
      
      // Clear the error
      store.dispatch(clearError({ module: 'testItems' }))
      
      state = store.getState().physicalTestV2
      expect(state.testItems.error).toBe(null)
    })

    it('should handle setBatchImportProgress', () => {
      store.dispatch(setBatchImportProgress(50))
      
      const state = store.getState().physicalTestV2
      expect(state.batchOperations.importProgress).toBe(50)
    })

    it('should handle setBatchExportProgress', () => {
      store.dispatch(setBatchExportProgress(75))
      
      const state = store.getState().physicalTestV2
      expect(state.batchOperations.exportProgress).toBe(75)
    })

    it('should handle clearBatchResults', () => {
      // First set some batch results
      store.dispatch({
        type: 'physicalTestV2/batchImportRecords/fulfilled',
        payload: { success: true, imported: 10 }
      })
      store.dispatch({
        type: 'physicalTestV2/exportData/fulfilled',
        payload: { filename: 'test.xlsx' }
      })
      
      let state = store.getState().physicalTestV2
      expect(state.batchOperations.importResult).toBeTruthy()
      expect(state.batchOperations.exportResult).toBeTruthy()
      
      // Clear batch results
      store.dispatch(clearBatchResults())
      
      state = store.getState().physicalTestV2
      expect(state.batchOperations.importResult).toBe(null)
      expect(state.batchOperations.exportResult).toBe(null)
    })

    it('should handle clearAllErrors', () => {
      // Set errors in multiple modules
      store.dispatch({
        type: 'physicalTestV2/fetchTestItems/rejected',
        payload: 'Items error'
      })
      store.dispatch({
        type: 'physicalTestV2/fetchTestRecords/rejected',
        payload: 'Records error'
      })
      
      let state = store.getState().physicalTestV2
      expect(state.testItems.error).toBe('Items error')
      expect(state.testRecords.error).toBe('Records error')
      
      // Clear all errors
      store.dispatch(clearAllErrors())
      
      state = store.getState().physicalTestV2
      expect(state.testItems.error).toBe(null)
      expect(state.testRecords.error).toBe(null)
      expect(state.statistics.error).toBe(null)
      expect(state.nationalStandards.error).toBe(null)
    })
  })

  describe('async thunks', () => {
    describe('fetchTestItemsV2', () => {
      it('should handle successful fetch', async () => {
        const mockItems = [
          { id: 1, itemName: '身高', itemCode: 'height' },
          { id: 2, itemName: '体重', itemCode: 'weight' }
        ]
        
        global.fetch.mockResolvedValueOnce({
          ok: true,
          json: async () => ({ items: mockItems })
        })
        
        await store.dispatch(fetchTestItemsV2())
        
        const state = store.getState().physicalTestV2
        expect(state.testItems.loading).toBe(false)
        expect(state.testItems.items).toEqual(mockItems)
        expect(state.testItems.error).toBe(null)
      })

      it('should handle fetch error', async () => {
        global.fetch.mockResolvedValueOnce({
          ok: false,
          status: 500
        })
        
        await store.dispatch(fetchTestItemsV2())
        
        const state = store.getState().physicalTestV2
        expect(state.testItems.loading).toBe(false)
        expect(state.testItems.items).toEqual([])
        expect(state.testItems.error).toBe('获取测试项目失败')
      })

      it('should set loading state during fetch', () => {
        global.fetch.mockImplementation(() => new Promise(() => {})) // Never resolves
        
        store.dispatch(fetchTestItemsV2())
        
        const state = store.getState().physicalTestV2
        expect(state.testItems.loading).toBe(true)
        expect(state.testItems.error).toBe(null)
      })
    })

    describe('createTestItemV2', () => {
      it('should handle successful creation', async () => {
        const newItem = { id: 3, itemName: '肺活量', itemCode: 'lung_capacity' }
        
        global.fetch.mockResolvedValueOnce({
          ok: true,
          json: async () => newItem
        })
        
        await store.dispatch(createTestItemV2(newItem))
        
        const state = store.getState().physicalTestV2
        expect(state.testItems.loading).toBe(false)
        expect(state.testItems.items).toContainEqual(newItem)
      })

      it('should handle creation error', async () => {
        global.fetch.mockResolvedValueOnce({
          ok: false,
          status: 400
        })
        
        await store.dispatch(createTestItemV2({}))
        
        const state = store.getState().physicalTestV2
        expect(state.testItems.loading).toBe(false)
        expect(state.testItems.error).toBe('创建测试项目失败')
      })
    })

    describe('fetchTestRecordsV2', () => {
      it('should handle successful fetch with pagination', async () => {
        const mockResponse = {
          items: [
            { id: 1, studentName: '张三', totalScore: 85 },
            { id: 2, studentName: '李四', totalScore: 90 }
          ],
          total: 25,
          page: 1
        }
        
        global.fetch.mockResolvedValueOnce({
          ok: true,
          json: async () => mockResponse
        })
        
        await store.dispatch(fetchTestRecordsV2({ page: 1, pageSize: 10 }))
        
        const state = store.getState().physicalTestV2
        expect(state.testRecords.loading).toBe(false)
        expect(state.testRecords.items).toEqual(mockResponse.items)
        expect(state.testRecords.total).toBe(25)
        expect(state.testRecords.currentPage).toBe(1)
      })

      it('should handle fetch with filters', async () => {
        const params = { grade: '一年级', className: '一班', approved: true }
        
        global.fetch.mockResolvedValueOnce({
          ok: true,
          json: async () => ({ items: [], total: 0 })
        })
        
        await store.dispatch(fetchTestRecordsV2(params))
        
        expect(global.fetch).toHaveBeenCalledWith(
          expect.stringContaining('grade=%E4%B8%80%E5%B9%B4%E7%BA%A7'), // URL encoded
          expect.any(Object)
        )
      })
    })

    describe('updateTestItemV2', () => {
      it('should handle successful update', async () => {
        const updatedItem = { id: 1, itemName: '身高测试', itemCode: 'height' }
        
        global.fetch.mockResolvedValueOnce({
          ok: true,
          json: async () => updatedItem
        })
        
        await store.dispatch(updateTestItemV2({ itemId: 1, itemData: updatedItem }))
        
        expect(global.fetch).toHaveBeenCalledWith(
          'http://localhost:8002/api/v2/physical-test/items/1',
          expect.objectContaining({
            method: 'PUT',
            headers: expect.objectContaining({
              'Authorization': 'Bearer mock-token',
              'Content-Type': 'application/json'
            }),
            body: JSON.stringify(updatedItem)
          })
        )
      })

      it('should handle update error', async () => {
        global.fetch.mockResolvedValueOnce({
          ok: false,
          status: 404
        })
        
        const result = await store.dispatch(updateTestItemV2({ itemId: 999, itemData: {} }))
        
        expect(result.type).toBe('physicalTestV2/updateTestItem/rejected')
        expect(result.payload).toBe('更新测试项目失败')
      })
    })

    describe('deleteTestItemV2', () => {
      it('should handle successful deletion', async () => {
        global.fetch.mockResolvedValueOnce({
          ok: true
        })
        
        await store.dispatch(deleteTestItemV2(1))
        
        expect(global.fetch).toHaveBeenCalledWith(
          'http://localhost:8002/api/v2/physical-test/items/1',
          expect.objectContaining({
            method: 'DELETE',
            headers: expect.objectContaining({
              'Authorization': 'Bearer mock-token'
            })
          })
        )
      })

      it('should handle deletion error', async () => {
        global.fetch.mockResolvedValueOnce({
          ok: false,
          status: 403
        })
        
        const result = await store.dispatch(deleteTestItemV2(1))
        
        expect(result.type).toBe('physicalTestV2/deleteTestItem/rejected')
        expect(result.payload).toBe('删除测试项目失败')
      })
    })

    describe('createTestRecordV2', () => {
      it('should handle successful record creation', async () => {
        const newRecord = {
          studentId: 1,
          testItems: { height: 120, weight: 25 },
          testDate: '2024-01-15'
        }
        
        const createdRecord = {
          id: 1,
          ...newRecord,
          totalScore: 85,
          gradeLevel: '良好'
        }
        
        global.fetch.mockResolvedValueOnce({
          ok: true,
          json: async () => createdRecord
        })
        
        await store.dispatch(createTestRecordV2(newRecord))
        
        expect(global.fetch).toHaveBeenCalledWith(
          'http://localhost:8002/api/v2/physical-test/records',
          expect.objectContaining({
            method: 'POST',
            body: JSON.stringify(newRecord)
          })
        )
      })
    })

    describe('batchImportRecordsV2', () => {
      it('should handle successful batch import', async () => {
        const importData = {
          records: [
            { studentId: 1, testItems: { height: 120 } },
            { studentId: 2, testItems: { height: 118 } }
          ]
        }
        
        const importResult = {
          success: true,
          imported: 2,
          failed: 0,
          errors: []
        }
        
        global.fetch.mockResolvedValueOnce({
          ok: true,
          json: async () => importResult
        })
        
        await store.dispatch(batchImportRecordsV2(importData))
        
        const state = store.getState().physicalTestV2
        expect(state.batchOperations.importing).toBe(false)
        expect(state.batchOperations.importProgress).toBe(100)
        expect(state.batchOperations.importResult).toEqual(importResult)
      })

      it('should handle batch import error', async () => {
        global.fetch.mockResolvedValueOnce({
          ok: false,
          status: 400
        })
        
        await store.dispatch(batchImportRecordsV2({}))
        
        const state = store.getState().physicalTestV2
        expect(state.batchOperations.importing).toBe(false)
        expect(state.batchOperations.importProgress).toBe(0)
        expect(state.testRecords.error).toBe('批量导入失败')
      })

      it('should set importing state during batch import', () => {
        global.fetch.mockImplementation(() => new Promise(() => {})) // Never resolves
        
        store.dispatch(batchImportRecordsV2({}))
        
        const state = store.getState().physicalTestV2
        expect(state.batchOperations.importing).toBe(true)
        expect(state.batchOperations.importProgress).toBe(0)
      })
    })

    describe('approveRecordsV2', () => {
      it('should handle successful batch approval', async () => {
        const recordIds = [1, 2, 3]
        const approvalResult = {
          approvedIds: recordIds,
          approvedBy: '李老师',
          approvedTime: '2024-01-16T10:00:00Z'
        }
        
        global.fetch.mockResolvedValueOnce({
          ok: true,
          json: async () => approvalResult
        })
        
        await store.dispatch(approveRecordsV2(recordIds))
        
        expect(global.fetch).toHaveBeenCalledWith(
          'http://localhost:8002/api/v2/physical-test/records/approve',
          expect.objectContaining({
            method: 'PUT',
            body: JSON.stringify({ recordIds })
          })
        )
      })

      it('should handle approval error', async () => {
        global.fetch.mockResolvedValueOnce({
          ok: false,
          status: 403
        })
        
        const result = await store.dispatch(approveRecordsV2([1, 2]))
        
        expect(result.type).toBe('physicalTestV2/approveRecords/rejected')
        expect(result.payload).toBe('批量审核失败')
      })
    })

    describe('fetchNationalStandardsV2', () => {
      it('should handle successful standards fetch', async () => {
        const mockStandards = {
          standards: [
            { id: 1, version: '2021', grade: '一年级', gender: '男', itemCode: 'height' },
            { id: 2, version: '2021', grade: '一年级', gender: '女', itemCode: 'height' }
          ],
          currentVersion: '2021',
          versions: ['2021', '2020', '2019']
        }
        
        global.fetch.mockResolvedValueOnce({
          ok: true,
          json: async () => mockStandards
        })
        
        await store.dispatch(fetchNationalStandardsV2({ version: '2021' }))
        
        const state = store.getState().physicalTestV2
        expect(state.nationalStandards.loading).toBe(false)
        expect(state.nationalStandards.standards).toEqual(mockStandards.standards)
        expect(state.nationalStandards.currentVersion).toBe('2021')
        expect(state.nationalStandards.versions).toEqual(mockStandards.versions)
      })

      it('should handle standards fetch error', async () => {
        global.fetch.mockResolvedValueOnce({
          ok: false,
          status: 500
        })
        
        await store.dispatch(fetchNationalStandardsV2())
        
        const state = store.getState().physicalTestV2
        expect(state.nationalStandards.loading).toBe(false)
        expect(state.nationalStandards.error).toBe('获取国家标准失败')
      })

      it('should include query parameters in request', async () => {
        global.fetch.mockResolvedValueOnce({
          ok: true,
          json: async () => ({ standards: [], currentVersion: '', versions: [] })
        })
        
        await store.dispatch(fetchNationalStandardsV2({ version: '2021', grade: '一年级' }))
        
        expect(global.fetch).toHaveBeenCalledWith(
          expect.stringContaining('version=2021'),
          expect.any(Object)
        )
        expect(global.fetch).toHaveBeenCalledWith(
          expect.stringContaining('grade=%E4%B8%80%E5%B9%B4%E7%BA%A7'),
          expect.any(Object)
        )
      })
    })

    describe('exportDataV2', () => {
      it('should handle successful data export', async () => {
        const exportParams = {
          format: 'xlsx',
          filters: { grade: '一年级' },
          fields: ['studentName', 'totalScore']
        }
        
        const exportResult = {
          filename: 'physical_test_export.xlsx',
          downloadUrl: '/exports/physical_test_export.xlsx',
          recordCount: 50
        }
        
        global.fetch.mockResolvedValueOnce({
          ok: true,
          json: async () => exportResult
        })
        
        await store.dispatch(exportDataV2(exportParams))
        
        const state = store.getState().physicalTestV2
        expect(state.batchOperations.exporting).toBe(false)
        expect(state.batchOperations.exportProgress).toBe(100)
        expect(state.batchOperations.exportResult).toEqual(exportResult)
      })

      it('should handle export error', async () => {
        global.fetch.mockResolvedValueOnce({
          ok: false,
          status: 400
        })
        
        await store.dispatch(exportDataV2({}))
        
        const state = store.getState().physicalTestV2
        expect(state.batchOperations.exporting).toBe(false)
        expect(state.batchOperations.exportProgress).toBe(0)
        expect(state.statistics.error).toBe('导出数据失败')
      })

      it('should set exporting state during export', () => {
        global.fetch.mockImplementation(() => new Promise(() => {})) // Never resolves
        
        store.dispatch(exportDataV2({}))
        
        const state = store.getState().physicalTestV2
        expect(state.batchOperations.exporting).toBe(true)
        expect(state.batchOperations.exportProgress).toBe(0)
      })
    })

    describe('fetchStatisticsV2', () => {
      it('should handle successful statistics fetch', async () => {
        const mockStats = {
          summary: {
            totalStudents: 100,
            testedStudents: 85,
            exemptStudents: 5,
            averageScore: 82.5,
            excellentRate: 25,
            goodRate: 40,
            passRate: 30,
            failRate: 5
          },
          charts: {
            scoreDistribution: [
              { range: '90-100', count: 25 },
              { range: '80-89', count: 40 }
            ],
            gradeComparison: [
              { grade: '一年级', average: 85 },
              { grade: '二年级', average: 83 }
            ],
            genderComparison: [
              { gender: '男', average: 84 },
              { gender: '女', average: 81 }
            ],
            itemAnalysis: [
              { item: '身高', average: 120 },
              { item: '体重', average: 25 }
            ],
            trendAnalysis: [
              { month: '2024-01', average: 80 },
              { month: '2024-02', average: 82 }
            ]
          }
        }
        
        global.fetch.mockResolvedValueOnce({
          ok: true,
          json: async () => mockStats
        })
        
        await store.dispatch(fetchStatisticsV2())
        
        const state = store.getState().physicalTestV2
        expect(state.statistics.loading).toBe(false)
        expect(state.statistics.summary).toEqual(mockStats.summary)
        expect(state.statistics.charts).toEqual(mockStats.charts)
      })

      it('should handle statistics fetch with filters', async () => {
        const params = {
          grade: '一年级',
          className: '一班',
          schoolYearId: '1',
          dateRange: ['2024-01-01', '2024-01-31']
        }
        
        global.fetch.mockResolvedValueOnce({
          ok: true,
          json: async () => ({ summary: {}, charts: {} })
        })
        
        await store.dispatch(fetchStatisticsV2(params))
        
        expect(global.fetch).toHaveBeenCalledWith(
          expect.stringContaining('grade=%E4%B8%80%E5%B9%B4%E7%BA%A7'),
          expect.any(Object)
        )
        expect(global.fetch).toHaveBeenCalledWith(
          expect.stringContaining('className=%E4%B8%80%E7%8F%AD'),
          expect.any(Object)
        )
        expect(global.fetch).toHaveBeenCalledWith(
          expect.stringContaining('schoolYearId=1'),
          expect.any(Object)
        )
        expect(global.fetch).toHaveBeenCalledWith(
          expect.stringContaining('startDate=2024-01-01'),
          expect.any(Object)
        )
        expect(global.fetch).toHaveBeenCalledWith(
          expect.stringContaining('endDate=2024-01-31'),
          expect.any(Object)
        )
      })

      it('should handle statistics fetch error', async () => {
        global.fetch.mockResolvedValueOnce({
          ok: false,
          status: 500
        })
        
        await store.dispatch(fetchStatisticsV2())
        
        const state = store.getState().physicalTestV2
        expect(state.statistics.loading).toBe(false)
        expect(state.statistics.error).toBe('获取统计数据失败')
      })
    })
  })

  describe('extraReducers', () => {
    it('should handle updateTestItemV2.fulfilled', () => {
      // First add an item
      const initialItem = { id: 1, itemName: '身高', itemCode: 'height' }
      store.dispatch({
        type: 'physicalTestV2/createTestItem/fulfilled',
        payload: initialItem
      })
      
      // Then update it
      const updatedItem = { id: 1, itemName: '身高测试', itemCode: 'height' }
      store.dispatch({
        type: 'physicalTestV2/updateTestItem/fulfilled',
        payload: updatedItem
      })
      
      const state = store.getState().physicalTestV2
      expect(state.testItems.items[0]).toEqual(updatedItem)
    })

    it('should handle deleteTestItemV2.fulfilled', () => {
      // First add items
      const items = [
        { id: 1, itemName: '身高', itemCode: 'height' },
        { id: 2, itemName: '体重', itemCode: 'weight' }
      ]
      
      items.forEach(item => {
        store.dispatch({
          type: 'physicalTestV2/createTestItem/fulfilled',
          payload: item
        })
      })
      
      // Then delete one
      store.dispatch({
        type: 'physicalTestV2/deleteTestItem/fulfilled',
        payload: 1
      })
      
      const state = store.getState().physicalTestV2
      expect(state.testItems.items).toHaveLength(1)
      expect(state.testItems.items[0].id).toBe(2)
    })

    it('should handle createTestRecordV2.fulfilled', () => {
      const newRecord = { id: 1, studentName: '张三', totalScore: 85 }
      
      store.dispatch({
        type: 'physicalTestV2/createTestRecord/fulfilled',
        payload: newRecord
      })
      
      const state = store.getState().physicalTestV2
      expect(state.testRecords.items[0]).toEqual(newRecord)
      expect(state.testRecords.total).toBe(1)
    })

    it('should handle approveRecordsV2.fulfilled', () => {
      // First add records
      const records = [
        { id: 1, studentName: '张三', isApproved: false },
        { id: 2, studentName: '李四', isApproved: false }
      ]
      
      store.dispatch({
        type: 'physicalTestV2/fetchTestRecords/fulfilled',
        payload: { items: records, total: 2 }
      })
      
      // Then approve them
      store.dispatch({
        type: 'physicalTestV2/approveRecords/fulfilled',
        payload: {
          approvedIds: [1, 2],
          approvedBy: '李老师',
          approvedTime: '2024-01-16T10:00:00Z'
        }
      })
      
      const state = store.getState().physicalTestV2
      expect(state.testRecords.items[0].isApproved).toBe(true)
      expect(state.testRecords.items[1].isApproved).toBe(true)
      expect(state.testRecords.items[0].approvedBy).toBe('李老师')
    })
  })

  describe('error handling and edge cases', () => {
    it('should handle network errors gracefully', async () => {
      global.fetch.mockRejectedValueOnce(new Error('Network error'))
      
      const result = await store.dispatch(fetchTestItemsV2())
      
      expect(result.type).toBe('physicalTestV2/fetchTestItems/rejected')
      expect(result.payload).toBe('Network error')
    })

    it('should handle empty response data', async () => {
      global.fetch.mockResolvedValueOnce({
        ok: true,
        json: async () => ({}) // Empty response
      })
      
      await store.dispatch(fetchTestItemsV2())
      
      const state = store.getState().physicalTestV2
      expect(state.testItems.items).toEqual({}) // Should handle empty response as-is
    })

    it('should handle malformed JSON response', async () => {
      global.fetch.mockResolvedValueOnce({
        ok: true,
        json: async () => { throw new Error('Invalid JSON') }
      })
      
      const result = await store.dispatch(fetchTestItemsV2())
      
      expect(result.type).toBe('physicalTestV2/fetchTestItems/rejected')
      expect(result.payload).toBe('Invalid JSON')
    })

    it('should handle missing localStorage token', async () => {
      global.localStorage.getItem.mockReturnValue(null)
      
      global.fetch.mockResolvedValueOnce({
        ok: true,
        json: async () => ({ items: [] })
      })
      
      await store.dispatch(fetchTestItemsV2())
      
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
      const mockItems = [{ id: 1, itemName: '身高' }]
      const mockRecords = [{ id: 1, studentName: '张三' }]
      
      global.fetch
        .mockResolvedValueOnce({
          ok: true,
          json: async () => ({ items: mockItems })
        })
        .mockResolvedValueOnce({
          ok: true,
          json: async () => ({ items: mockRecords, total: 1 })
        })
      
      // Dispatch multiple async operations concurrently
      const [itemsResult, recordsResult] = await Promise.all([
        store.dispatch(fetchTestItemsV2()),
        store.dispatch(fetchTestRecordsV2())
      ])
      
      expect(itemsResult.type).toBe('physicalTestV2/fetchTestItems/fulfilled')
      expect(recordsResult.type).toBe('physicalTestV2/fetchTestRecords/fulfilled')
      
      const state = store.getState().physicalTestV2
      expect(state.testItems.items).toEqual(mockItems)
      expect(state.testRecords.items).toEqual(mockRecords)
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
      
      await store.dispatch(fetchTestItemsV2())
      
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