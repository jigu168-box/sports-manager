import { createSlice, createAsyncThunk } from '@reduxjs/toolkit'

// API基础URL
const API_BASE_URL = '/api'

// 异步thunks - 体测项目管理
export const fetchTestItems = createAsyncThunk(
  'physicalTest/fetchTestItems',
  async (params = {}, { rejectWithValue }) => {
    try {
      const queryParams = new URLSearchParams()
      if (params.grade) queryParams.append('grade', params.grade)
      if (params.stage) queryParams.append('stage', params.stage)
      if (params.itemType) queryParams.append('itemType', params.itemType)

      const response = await fetch(`${API_BASE_URL}/sports/tests/items?${queryParams}`, {
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('access_token')}`,
          'Content-Type': 'application/json'
        }
      })

      if (!response.ok) {
        throw new Error('获取测试项目失败')
      }

      return await response.json()
    } catch (error) {
      return rejectWithValue(error.message)
    }
  }
)

export const createTestItem = createAsyncThunk(
  'physicalTest/createTestItem',
  async (itemData, { rejectWithValue }) => {
    try {
      const response = await fetch(`${API_BASE_URL}/sports/tests/items`, {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('access_token')}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify(itemData)
      })

      if (!response.ok) {
        throw new Error('创建测试项目失败')
      }

      return await response.json()
    } catch (error) {
      return rejectWithValue(error.message)
    }
  }
)

export const updateTestItem = createAsyncThunk(
  'physicalTest/updateTestItem',
  async ({ itemId, itemData }, { rejectWithValue }) => {
    try {
      const response = await fetch(`${API_BASE_URL}/sports/tests/items/${itemId}`, {
        method: 'PUT',
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('access_token')}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify(itemData)
      })

      if (!response.ok) {
        throw new Error('更新测试项目失败')
      }

      return await response.json()
    } catch (error) {
      return rejectWithValue(error.message)
    }
  }
)

export const deleteTestItem = createAsyncThunk(
  'physicalTest/deleteTestItem',
  async (itemId, { rejectWithValue }) => {
    try {
      const response = await fetch(`${API_BASE_URL}/sports/tests/items/${itemId}`, {
        method: 'DELETE',
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('access_token')}`
        }
      })

      if (!response.ok) {
        throw new Error('删除测试项目失败')
      }

      return itemId
    } catch (error) {
      return rejectWithValue(error.message)
    }
  }
)

// 异步thunks - 体测记录管理
export const fetchTestRecords = createAsyncThunk(
  'physicalTest/fetchTestRecords',
  async (params = {}, { rejectWithValue }) => {
    try {
      const queryParams = new URLSearchParams()
      // 后端使用 page 和 page_size（注意：page_size 最大值100）
      queryParams.append('page', params.page || 1)
      const pageSize = Math.min(params.page_size || params.pageSize || 20, 100) // 限制最大100
      queryParams.append('page_size', pageSize)

      if (params.student_id) queryParams.append('student_id', params.student_id)
      if (params.class_id) queryParams.append('class_id', params.class_id)
      if (params.grade) queryParams.append('grade', params.grade)
      if (params.test_type) queryParams.append('test_type', params.test_type)
      if (params.academic_year) queryParams.append('academic_year', params.academic_year)
      if (params.is_official !== undefined) queryParams.append('is_official', params.is_official)

      console.log('fetchTestRecords API调用:', `${API_BASE_URL}/sports/tests?${queryParams}`)

      const response = await fetch(`${API_BASE_URL}/sports/tests?${queryParams}`, {
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('access_token')}`,
          'Content-Type': 'application/json'
        }
      })

      if (!response.ok) {
        const errorText = await response.text()
        console.error('fetchTestRecords 失败:', response.status, response.statusText, errorText)
        throw new Error(`获取体测记录失败: ${response.status} ${response.statusText}`)
      }

      const data = await response.json()
      console.log('fetchTestRecords 返回数据:', data)
      return data
    } catch (error) {
      console.error('fetchTestRecords 错误:', error)
      return rejectWithValue(error.message)
    }
  }
)

export const createTestRecord = createAsyncThunk(
  'physicalTest/createTestRecord',
  async (recordData, { rejectWithValue }) => {
    try {
      const response = await fetch(`${API_BASE_URL}/sports/tests/records`, {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('access_token')}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify(recordData)
      })

      if (!response.ok) {
        throw new Error('创建体测记录失败')
      }

      return await response.json()
    } catch (error) {
      return rejectWithValue(error.message)
    }
  }
)

export const updateTestRecord = createAsyncThunk(
  'physicalTest/updateTestRecord',
  async (recordData, { rejectWithValue }) => {
    try {
      const response = await fetch(`${API_BASE_URL}/sports/tests/records/${recordData.id}`, {
        method: 'PUT',
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('access_token')}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify(recordData)
      })

      if (!response.ok) {
        throw new Error('更新体测记录失败')
      }

      return await response.json()
    } catch (error) {
      return rejectWithValue(error.message)
    }
  }
)

export const deleteTestRecord = createAsyncThunk(
  'physicalTest/deleteTestRecord',
  async (recordId, { rejectWithValue }) => {
    try {
      const response = await fetch(`${API_BASE_URL}/sports/tests/records/${recordId}`, {
        method: 'DELETE',
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('access_token')}`
        }
      })

      if (!response.ok) {
        throw new Error('删除体测记录失败')
      }

      return recordId
    } catch (error) {
      return rejectWithValue(error.message)
    }
  }
)

export const batchImportRecords = createAsyncThunk(
  'physicalTest/batchImportRecords',
  async (importData, { rejectWithValue }) => {
    try {
      console.log('batchImportRecords 开始，数据量:', importData.length)
      console.log('发送的数据:', JSON.stringify({ tests: importData }, null, 2))

      const response = await fetch(`${API_BASE_URL}/sports/tests/batch-import`, {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('access_token')}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({ tests: importData })
      })

      console.log('批量导入响应状态:', response.status, response.statusText)

      if (!response.ok) {
        const errorData = await response.json().catch(() => ({}))
        console.error('批量导入失败，错误数据:', errorData)
        throw new Error(errorData.detail || `批量导入失败: ${response.status}`)
      }

      const result = await response.json()
      console.log('批量导入成功，返回结果:', result)
      return result
    } catch (error) {
      console.error('batchImportRecords 异常:', error)
      return rejectWithValue(error.message)
    }
  }
)

export const approveRecords = createAsyncThunk(
  'physicalTest/approveRecords',
  async (recordIds, { rejectWithValue }) => {
    try {
      const response = await fetch(`${API_BASE_URL}/sports/tests/records/approve`, {
        method: 'PUT',
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('access_token')}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({ recordIds })
      })

      if (!response.ok) {
        throw new Error('批量审核失败')
      }

      return await response.json()
    } catch (error) {
      return rejectWithValue(error.message)
    }
  }
)

// 异步thunks - 统计分析
export const fetchStatistics = createAsyncThunk(
  'physicalTest/fetchStatistics',
  async (params = {}, { rejectWithValue }) => {
    try {
      const queryParams = new URLSearchParams()
      if (params.grade) queryParams.append('grade', params.grade)
      if (params.class_id) queryParams.append('class_id', params.class_id)
      if (params.className) queryParams.append('className', params.className)
      if (params.schoolYearId) queryParams.append('schoolYearId', params.schoolYearId)
      if (params.academic_year) queryParams.append('academic_year', params.academic_year)
      if (params.dateRange) {
        queryParams.append('startDate', params.dateRange[0])
        queryParams.append('endDate', params.dateRange[1])
      }

      const response = await fetch(`${API_BASE_URL}/sports/tests/statistics?${queryParams}`, {
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('access_token')}`,
          'Content-Type': 'application/json'
        }
      })

      if (!response.ok) {
        throw new Error('获取统计数据失败')
      }

      return await response.json()
    } catch (error) {
      return rejectWithValue(error.message)
    }
  }
)

export const fetchStatisticsTable = createAsyncThunk(
  'physicalTest/fetchStatisticsTable',
  async (params = {}, { rejectWithValue }) => {
    try {
      const queryParams = new URLSearchParams()
      if (params.grade) queryParams.append('grade', params.grade)
      if (params.className) queryParams.append('className', params.className)
      if (params.schoolYearId) queryParams.append('schoolYearId', params.schoolYearId)
      if (params.dateRange) {
        queryParams.append('startDate', params.dateRange[0])
        queryParams.append('endDate', params.dateRange[1])
      }

      // 使用v2端点获取统计表格数据
      const response = await fetch(`${API_BASE_URL}/sports/tests/statistics/table?${queryParams}`, {
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('access_token')}`,
          'Content-Type': 'application/json'
        }
      })

      if (!response.ok) {
        throw new Error('获取统计表格数据失败')
      }

      return await response.json()
    } catch (error) {
      return rejectWithValue(error.message)
    }
  }
)

export const fetchNationalStandards = createAsyncThunk(
  'physicalTest/fetchNationalStandards',
  async (params = {}, { rejectWithValue }) => {
    try {
      const queryParams = new URLSearchParams()
      if (params.version) queryParams.append('version', params.version)
      if (params.grade) queryParams.append('grade', params.grade)

      const response = await fetch(`${API_BASE_URL}/sports/tests/standards?${queryParams}`, {
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('access_token')}`,
          'Content-Type': 'application/json'
        }
      })

      if (!response.ok) {
        throw new Error('获取国家标准失败')
      }

      return await response.json()
    } catch (error) {
      return rejectWithValue(error.message)
    }
  }
)

export const exportData = createAsyncThunk(
  'physicalTest/exportData',
  async (exportParams, { rejectWithValue }) => {
    try {
      const response = await fetch(`${API_BASE_URL}/sports/tests/export`, {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('access_token')}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify(exportParams)
      })

      if (!response.ok) {
        throw new Error('导出数据失败')
      }

      return await response.json()
    } catch (error) {
      return rejectWithValue(error.message)
    }
  }
)

//初始状�?
const initialState = {
  // 测试项目
  testItems: {
    items: [],
    loading: false,
    error: null
  },

  // 测试记录
  testRecords: {
    items: [],
    total: 0,
    currentPage: 1,
    pageSize: 10,
    loading: false,
    error: null
  },

  // 统计数据
  statistics: {
    summary: {
      totalStudents: 0,
      testedStudents: 0,
      exemptStudents: 0,
      averageScore: 0,
      excellentRate: 0,
      goodRate: 0,
      passRate: 0,
      failRate: 0
    },
    charts: {
      scoreDistribution: [],
      gradeComparison: [],
      genderComparison: [],
      itemAnalysis: [],
      trendAnalysis: []
    },
    table: [],
    itemCompletion: [],
    classProgress: [],
    loading: false,
    error: null
  },

  // 国家标准配置
  nationalStandards: {
    standards: [],
    currentVersion: '',
    versions: [],
    loading: false,
    error: null
  },

  // 批量操作
  batchOperations: {
    importing: false,
    importProgress: 0,
    importResult: null,
    exporting: false,
    exportProgress: 0,
    exportResult: null
  },

  // UI状�?
  ui: {
    selectedRecords: [],
    filters: {
      grade: '',
      className: '',
      gender: '',
      approved: null,
      schoolYearId: '',
      dateRange: []
    },
    modals: {
      recordForm: false,
      batchImport: false,
      export: false,
      itemForm: false,
      standardConfig: false
    },
    tableSettings: {
      pageSize: 10,
      sortField: '',
      sortOrder: ''
    }
  }
}

// 创建V2体测slice
export const physicalTestSlice = createSlice({
  name: 'physicalTest',
  initialState,
  reducers: {
    // UI状态管�?
    setSelectedRecords: (state, action) => {
      state.ui.selectedRecords = action.payload
    },
    updateFilters: (state, action) => {
      state.ui.filters = { ...state.ui.filters, ...action.payload }
    },
    clearFilters: (state) => {
      state.ui.filters = {
        grade: '',
        className: '',
        gender: '',
        approved: null,
        schoolYearId: '',
        dateRange: []
      }
    },
    toggleModal: (state, action) => {
      const { modal, visible } = action.payload
      state.ui.modals[modal] = visible
    },
    updateTableSettings: (state, action) => {
      state.ui.tableSettings = { ...state.ui.tableSettings, ...action.payload }
    },

    // 测试记录管理
    setTestRecords: (state, action) => {
      state.testRecords.items = action.payload
      state.testRecords.total = action.payload.length
    },

    // 批量操作状�?
    setBatchImportProgress: (state, action) => {
      state.batchOperations.importProgress = action.payload
    },
    setBatchExportProgress: (state, action) => {
      state.batchOperations.exportProgress = action.payload
    },
    clearBatchResults: (state) => {
      state.batchOperations.importResult = null
      state.batchOperations.exportResult = null
    },

    // 错误处理
    clearError: (state, action) => {
      const { module } = action.payload
      if (state[module]) {
        state[module].error = null
      }
    },
    clearAllErrors: (state) => {
      state.testItems.error = null
      state.testRecords.error = null
      state.statistics.error = null
      state.nationalStandards.error = null
    }
  },

  // 处理异步thunks
  extraReducers: (builder) => {
    // 测试项目相关
    builder
      .addCase(fetchTestItems.pending, (state) => {
        state.testItems.loading = true
        state.testItems.error = null
      })
      .addCase(fetchTestItems.fulfilled, (state, action) => {
        state.testItems.loading = false
        state.testItems.items = action.payload.items || action.payload
      })
      .addCase(fetchTestItems.rejected, (state, action) => {
        state.testItems.loading = false
        state.testItems.error = action.payload
      })

    // 创建测试项目
    builder
      .addCase(createTestItem.pending, (state) => {
        state.testItems.loading = true
      })
      .addCase(createTestItem.fulfilled, (state, action) => {
        state.testItems.loading = false
        state.testItems.items.push(action.payload)
      })
      .addCase(createTestItem.rejected, (state, action) => {
        state.testItems.loading = false
        state.testItems.error = action.payload
      })

    // 更新测试项目
    builder
      .addCase(updateTestItem.fulfilled, (state, action) => {
        const index = state.testItems.items.findIndex(item => item.id === action.payload.id)
        if (index !== -1) {
          state.testItems.items[index] = action.payload
        }
      })

    // 删除测试项目
    builder
      .addCase(deleteTestItem.fulfilled, (state, action) => {
        state.testItems.items = state.testItems.items.filter(item => item.id !== action.payload)
      })

    // 测试记录相关
    builder
      .addCase(fetchTestRecords.pending, (state) => {
        state.testRecords.loading = true
        state.testRecords.error = null
      })
      .addCase(fetchTestRecords.fulfilled, (state, action) => {
        state.testRecords.loading = false
        state.testRecords.items = action.payload.items || action.payload.data || []
        state.testRecords.total = action.payload.total || action.payload.items?.length || 0
        state.testRecords.currentPage = action.payload.page || 1
      })
      .addCase(fetchTestRecords.rejected, (state, action) => {
        state.testRecords.loading = false
        state.testRecords.error = action.payload
      })

    // 创建测试记录
    builder
      .addCase(createTestRecord.fulfilled, (state, action) => {
        state.testRecords.items.unshift(action.payload)
        state.testRecords.total += 1
      })

    // 更新测试记录
    builder
      .addCase(updateTestRecord.fulfilled, (state, action) => {
        const index = state.testRecords.items.findIndex(item => item.id === action.payload.id)
        if (index !== -1) {
          state.testRecords.items[index] = action.payload
        }
      })

    // 删除测试记录
    builder
      .addCase(deleteTestRecord.fulfilled, (state, action) => {
        state.testRecords.items = state.testRecords.items.filter(item => item.id !== action.payload)
        state.testRecords.total -= 1
      })

    // 批量导入
    builder
      .addCase(batchImportRecords.pending, (state) => {
        state.batchOperations.importing = true
        state.batchOperations.importProgress = 0
      })
      .addCase(batchImportRecords.fulfilled, (state, action) => {
        state.batchOperations.importing = false
        state.batchOperations.importProgress = 100
        state.batchOperations.importResult = action.payload
      })
      .addCase(batchImportRecords.rejected, (state, action) => {
        state.batchOperations.importing = false
        state.batchOperations.importProgress = 0
        state.testRecords.error = action.payload
      })

    // 批量审核
    builder
      .addCase(approveRecords.fulfilled, (state, action) => {
        const approvedIds = action.payload.approvedIds || []
        state.testRecords.items = state.testRecords.items.map(record => {
          if (approvedIds.includes(record.id)) {
            return {
              ...record,
              isApproved: true,
              approvedBy: action.payload.approvedBy,
              approvedTime: action.payload.approvedTime
            }
          }
          return record
        })
      })

    // 统计数据相关
    builder
      .addCase(fetchStatistics.pending, (state) => {
        state.statistics.loading = true
        state.statistics.error = null
      })
      .addCase(fetchStatistics.fulfilled, (state, action) => {
        state.statistics.loading = false
        state.statistics.summary = action.payload.summary || {}
        state.statistics.charts = action.payload.charts || {}
        state.statistics.table = action.payload.table || []
        state.statistics.itemCompletion = action.payload.itemCompletion || []
        state.statistics.classProgress = action.payload.classProgress || []
        state.statistics.gradeProgress = action.payload.gradeProgress || []
      })
      .addCase(fetchStatistics.rejected, (state, action) => {
        state.statistics.loading = false
        state.statistics.error = action.payload
      })

    // 统计表格数据相关
    builder
      .addCase(fetchStatisticsTable.pending, (state) => {
        state.statistics.loading = true
        state.statistics.error = null
      })
      .addCase(fetchStatisticsTable.fulfilled, (state, action) => {
        state.statistics.loading = false
        state.statistics.table = action.payload.items || action.payload || []
      })
      .addCase(fetchStatisticsTable.rejected, (state, action) => {
        state.statistics.loading = false
        state.statistics.error = action.payload
      })

    // 国家标准相关
    builder
      .addCase(fetchNationalStandards.pending, (state) => {
        state.nationalStandards.loading = true
        state.nationalStandards.error = null
      })
      .addCase(fetchNationalStandards.fulfilled, (state, action) => {
        state.nationalStandards.loading = false
        state.nationalStandards.standards = action.payload.standards || []
        state.nationalStandards.currentVersion = action.payload.currentVersion || ''
        state.nationalStandards.versions = action.payload.versions || []
      })
      .addCase(fetchNationalStandards.rejected, (state, action) => {
        state.nationalStandards.loading = false
        state.nationalStandards.error = action.payload
      })

    // 导出数据
    builder
      .addCase(exportData.pending, (state) => {
        state.batchOperations.exporting = true
        state.batchOperations.exportProgress = 0
      })
      .addCase(exportData.fulfilled, (state, action) => {
        state.batchOperations.exporting = false
        state.batchOperations.exportProgress = 100
        state.batchOperations.exportResult = action.payload
      })
      .addCase(exportData.rejected, (state, action) => {
        state.batchOperations.exporting = false
        state.batchOperations.exportProgress = 0
        state.statistics.error = action.payload
      })
  }
})

// 导出action creators
export const {
  setSelectedRecords,
  updateFilters,
  clearFilters,
  toggleModal,
  updateTableSettings,
  setTestRecords,
  setBatchImportProgress,
  setBatchExportProgress,
  clearBatchResults,
  clearError,
  clearAllErrors
} = physicalTestSlice.actions

// 导出reducer

// 函数别名导出（为了兼容性）
export const fetchPhysicalTestStatistics = fetchStatistics
export const exportPhysicalTestData = exportData
export const addTestRecord = createTestRecord
export const addTestItem = createTestItem

export default physicalTestSlice.reducer
