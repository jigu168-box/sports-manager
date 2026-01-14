import { createSlice, createAsyncThunk } from '@reduxjs/toolkit'

// API基础URL
const API_BASE_URL = 'http://localhost:8002/api/v2'

// 异步thunks - 运动会管理
export const fetchSportsMeets = createAsyncThunk(
  'sportsMeet/fetchSportsMeets',
  async (params = {}, { rejectWithValue }) => {
    try {
      const queryParams = new URLSearchParams()
      if (params.status) queryParams.append('status', params.status)
      if (params.year) queryParams.append('year', params.year)
      
      const response = await fetch(`${API_BASE_URL}/sports-meet/meets?${queryParams}`, {
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('v2_token')}`,
          'Content-Type': 'application/json'
        }
      })
      
      if (!response.ok) {
        throw new Error('获取运动会列表失败')
      }
      
      return await response.json()
    } catch (error) {
      return rejectWithValue(error.message)
    }
  }
)

export const createSportsMeet = createAsyncThunk(
  'sportsMeet/createSportsMeet',
  async (meetData, { rejectWithValue }) => {
    try {
      const response = await fetch(`${API_BASE_URL}/sports-meet/meets`, {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('v2_token')}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify(meetData)
      })
      
      if (!response.ok) {
        throw new Error('创建运动会失败')
      }
      
      return await response.json()
    } catch (error) {
      return rejectWithValue(error.message)
    }
  }
)

export const updateSportsMeet = createAsyncThunk(
  'sportsMeet/updateSportsMeet',
  async ({ meetId, meetData }, { rejectWithValue }) => {
    try {
      const response = await fetch(`${API_BASE_URL}/sports-meet/meets/${meetId}`, {
        method: 'PUT',
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('v2_token')}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify(meetData)
      })
      
      if (!response.ok) {
        throw new Error('更新运动会失败')
      }
      
      return await response.json()
    } catch (error) {
      return rejectWithValue(error.message)
    }
  }
)

// 异步thunks - 比赛项目管理
export const fetchEventsV2 = createAsyncThunk(
  'sportsMeet/fetchEvents',
  async (params = {}, { rejectWithValue }) => {
    try {
      const queryParams = new URLSearchParams()
      if (params.meetId) queryParams.append('meetId', params.meetId)
      if (params.category) queryParams.append('category', params.category)
      if (params.gender) queryParams.append('gender', params.gender)
      
      const response = await fetch(`${API_BASE_URL}/sports-meet/events?${queryParams}`, {
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('v2_token')}`,
          'Content-Type': 'application/json'
        }
      })
      
      if (!response.ok) {
        throw new Error('获取比赛项目失败')
      }
      
      return await response.json()
    } catch (error) {
      return rejectWithValue(error.message)
    }
  }
)

export const createEventV2 = createAsyncThunk(
  'sportsMeet/createEvent',
  async (eventData, { rejectWithValue }) => {
    try {
      const response = await fetch(`${API_BASE_URL}/sports-meet/events`, {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('v2_token')}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify(eventData)
      })
      
      if (!response.ok) {
        throw new Error('创建比赛项目失败')
      }
      
      return await response.json()
    } catch (error) {
      return rejectWithValue(error.message)
    }
  }
)

// 异步thunks - 报名管理
export const fetchRegistrations = createAsyncThunk(
  'sportsMeet/fetchRegistrations',
  async (params = {}, { rejectWithValue }) => {
    try {
      const queryParams = new URLSearchParams()
      queryParams.append('page', params.page || 1)
      queryParams.append('page_size', params.pageSize || 10)
      if (params.meetId) queryParams.append('meetId', params.meetId)
      if (params.eventId) queryParams.append('eventId', params.eventId)
      if (params.status) queryParams.append('status', params.status)
      if (params.grade) queryParams.append('grade', params.grade)
      
      const response = await fetch(`${API_BASE_URL}/sports-meet/registrations?${queryParams}`, {
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('v2_token')}`,
          'Content-Type': 'application/json'
        }
      })
      
      if (!response.ok) {
        throw new Error('获取报名信息失败')
      }
      
      return await response.json()
    } catch (error) {
      return rejectWithValue(error.message)
    }
  }
)

export const createRegistration = createAsyncThunk(
  'sportsMeet/createRegistration',
  async (registrationData, { rejectWithValue }) => {
    try {
      const response = await fetch(`${API_BASE_URL}/sports-meet/registrations`, {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('v2_token')}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify(registrationData)
      })
      
      if (!response.ok) {
        throw new Error('创建报名失败')
      }
      
      return await response.json()
    } catch (error) {
      return rejectWithValue(error.message)
    }
  }
)

export const batchRegistrationV2 = createAsyncThunk(
  'sportsMeet/batchRegistration',
  async (batchData, { rejectWithValue }) => {
    try {
      const response = await fetch(`${API_BASE_URL}/sports-meet/registrations/batch`, {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('v2_token')}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify(batchData)
      })
      
      if (!response.ok) {
        throw new Error('批量报名失败')
      }
      
      return await response.json()
    } catch (error) {
      return rejectWithValue(error.message)
    }
  }
)

export const approveRegistrationsV2 = createAsyncThunk(
  'sportsMeet/approveRegistrations',
  async (registrationIds, { rejectWithValue }) => {
    try {
      const response = await fetch(`${API_BASE_URL}/sports-meet/registrations/approve`, {
        method: 'PUT',
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('v2_token')}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({ registrationIds })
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

// 异步thunks - 赛程管理
export const fetchSchedulesV2 = createAsyncThunk(
  'sportsMeet/fetchSchedules',
  async (params = {}, { rejectWithValue }) => {
    try {
      const queryParams = new URLSearchParams()
      if (params.meetId) queryParams.append('meetId', params.meetId)
      if (params.eventId) queryParams.append('eventId', params.eventId)
      if (params.date) queryParams.append('date', params.date)
      
      const response = await fetch(`${API_BASE_URL}/sports-meet/schedules?${queryParams}`, {
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('v2_token')}`,
          'Content-Type': 'application/json'
        }
      })
      
      if (!response.ok) {
        throw new Error('获取赛程失败')
      }
      
      return await response.json()
    } catch (error) {
      return rejectWithValue(error.message)
    }
  }
)

export const autoScheduleV2 = createAsyncThunk(
  'sportsMeet/autoSchedule',
  async (scheduleParams, { rejectWithValue }) => {
    try {
      const response = await fetch(`${API_BASE_URL}/sports-meet/schedules/auto`, {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('v2_token')}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify(scheduleParams)
      })
      
      if (!response.ok) {
        throw new Error('自动排程失败')
      }
      
      return await response.json()
    } catch (error) {
      return rejectWithValue(error.message)
    }
  }
)

// 异步thunks - 成绩管理
export const fetchResultsV2 = createAsyncThunk(
  'sportsMeet/fetchResults',
  async (params = {}, { rejectWithValue }) => {
    try {
      const queryParams = new URLSearchParams()
      if (params.meetId) queryParams.append('meetId', params.meetId)
      if (params.eventId) queryParams.append('eventId', params.eventId)
      if (params.scheduleId) queryParams.append('scheduleId', params.scheduleId)
      if (params.verified !== undefined) queryParams.append('verified', params.verified)
      
      const response = await fetch(`${API_BASE_URL}/sports-meet/results?${queryParams}`, {
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('v2_token')}`,
          'Content-Type': 'application/json'
        }
      })
      
      if (!response.ok) {
        throw new Error('获取成绩失败')
      }
      
      return await response.json()
    } catch (error) {
      return rejectWithValue(error.message)
    }
  }
)

export const createResultV2 = createAsyncThunk(
  'sportsMeet/createResult',
  async (resultData, { rejectWithValue }) => {
    try {
      const response = await fetch(`${API_BASE_URL}/sports-meet/results`, {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('v2_token')}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify(resultData)
      })
      
      if (!response.ok) {
        throw new Error('录入成绩失败')
      }
      
      return await response.json()
    } catch (error) {
      return rejectWithValue(error.message)
    }
  }
)

export const fetchRankingsV2 = createAsyncThunk(
  'sportsMeet/fetchRankings',
  async (params = {}, { rejectWithValue }) => {
    try {
      const queryParams = new URLSearchParams()
      if (params.meetId) queryParams.append('meetId', params.meetId)
      if (params.eventId) queryParams.append('eventId', params.eventId)
      if (params.category) queryParams.append('category', params.category)
      
      const response = await fetch(`${API_BASE_URL}/sports-meet/results/rankings?${queryParams}`, {
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('v2_token')}`,
          'Content-Type': 'application/json'
        }
      })
      
      if (!response.ok) {
        throw new Error('获取排名失败')
      }
      
      return await response.json()
    } catch (error) {
      return rejectWithValue(error.message)
    }
  }
)

// 异步thunks - 报告和导出
export const generateReportV2 = createAsyncThunk(
  'sportsMeet/generateReport',
  async (reportParams, { rejectWithValue }) => {
    try {
      const response = await fetch(`${API_BASE_URL}/sports-meet/reports`, {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('v2_token')}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify(reportParams)
      })
      
      if (!response.ok) {
        throw new Error('生成报告失败')
      }
      
      return await response.json()
    } catch (error) {
      return rejectWithValue(error.message)
    }
  }
)

export const exportData = createAsyncThunk(
  'sportsMeet/exportData',
  async (exportParams, { rejectWithValue }) => {
    try {
      const response = await fetch(`${API_BASE_URL}/sports-meet/export`, {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('v2_token')}`,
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

//初始状态
const initialState = {
  // 运动会
  sportsMeets: {
    items: [],
    current: null,
    loading: false,
    error: null
  },
  
  // 比赛项目
  events: {
    items: [],
    categories: ['田径', '球类', '游泳', '体操', '武术', '其他'],
    loading: false,
    error: null
  },
  
  // 报名信息
  registrations: {
    items: [],
    total: 0,
    currentPage: 1,
    pageSize: 10,
    loading: false,
    error: null
  },
  
  // 赛程安排
  schedules: {
    items: [],
    calendar: [],
    autoScheduling: false,
    loading: false,
    error: null
  },
  
  // 比赛成绩
  results: {
    items: [],
    rankings: [],
    loading: false,
    error: null
  },
  
  // 运动员信息
  athletes: {
    items: [],
    statistics: {},
    loading: false,
    error: null
  },
  
  // 报告和导出
  reports: {
    generating: false,
    generatedReports: [],
    exporting: false,
    exportProgress: 0,
    exportResult: null
  },
  
  // UI状态
  ui: {
    selectedRegistrations: [],
    selectedResults: [],
    filters: {
      meetId: '',
      eventId: '',
      grade: '',
      gender: '',
      status: '',
      verified: null
    },
    modals: {
      meetForm: false,
      eventForm: false,
      registrationForm: false,
      scheduleForm: false,
      resultForm: false,
      batchRegistration: false,
      autoSchedule: false,
      reportGenerator: false,
      exportData: false
    },
    tableSettings: {
      pageSize: 10,
      sortField: '',
      sortOrder: ''
    }
  }
}

// 创建V2运动会slice
export const sportsMeetSlice = createSlice({
  name: 'sportsMeet',
  initialState,
  reducers: {
    // 运动会管理
    setCurrentSportsMeet: (state, action) => {
      state.sportsMeets.current = action.payload
    },
    
    // UI状态管理
    setSelectedRegistrations: (state, action) => {
      state.ui.selectedRegistrations = action.payload
    },
    setSelectedResults: (state, action) => {
      state.ui.selectedResults = action.payload
    },
    updateFilters: (state, action) => {
      state.ui.filters = { ...state.ui.filters, ...action.payload }
    },
    clearFilters: (state) => {
      state.ui.filters = {
        meetId: '',
        eventId: '',
        grade: '',
        gender: '',
        status: '',
        verified: null
      }
    },
    toggleModal: (state, action) => {
      const { modal, visible } = action.payload
      state.ui.modals[modal] = visible
    },
    updateTableSettings: (state, action) => {
      state.ui.tableSettings = { ...state.ui.tableSettings, ...action.payload }
    },
    
    // 赛程日历
    updateScheduleCalendar: (state, action) => {
      state.schedules.calendar = action.payload
    },
    
    // 排名更新
    updateRankings: (state, action) => {
      state.results.rankings = action.payload
    },
    
    // 报告状态
    setReportProgress: (state, action) => {
      state.reports.generating = action.payload
    },
    setExportProgress: (state, action) => {
      state.reports.exportProgress = action.payload
    },
    clearReportResults: (state) => {
      state.reports.generatedReports = []
      state.reports.exportResult = null
    },
    
    // 错误处理
    clearError: (state, action) => {
      const { module } = action.payload
      if (state[module]) {
        state[module].error = null
      }
    },
    clearAllErrors: (state) => {
      state.sportsMeets.error = null
      state.events.error = null
      state.registrations.error = null
      state.schedules.error = null
      state.results.error = null
      state.athletes.error = null
    }
  },
  
  // 处理异步thunks
  extraReducers: (builder) => {
    // 运动会相关
    builder
      .addCase(fetchSportsMeets.pending, (state) => {
        state.sportsMeets.loading = true
        state.sportsMeets.error = null
      })
      .addCase(fetchSportsMeets.fulfilled, (state, action) => {
        state.sportsMeets.loading = false
        state.sportsMeets.items = action.payload.items || action.payload
      })
      .addCase(fetchSportsMeets.rejected, (state, action) => {
        state.sportsMeets.loading = false
        state.sportsMeets.error = action.payload
      })
    
    // 创建运动会
    builder
      .addCase(createSportsMeet.fulfilled, (state, action) => {
        state.sportsMeets.items.push(action.payload)
      })
    
    // 更新运动会
    builder
      .addCase(updateSportsMeet.fulfilled, (state, action) => {
        const index = state.sportsMeets.items.findIndex(meet => meet.id === action.payload.id)
        if (index !== -1) {
          state.sportsMeets.items[index] = action.payload
        }
        if (state.sportsMeets.current?.id === action.payload.id) {
          state.sportsMeets.current = action.payload
        }
      })
    
    // 比赛项目相关
    builder
      .addCase(fetchEventsV2.pending, (state) => {
        state.events.loading = true
        state.events.error = null
      })
      .addCase(fetchEventsV2.fulfilled, (state, action) => {
        state.events.loading = false
        state.events.items = action.payload.items || action.payload
      })
      .addCase(fetchEventsV2.rejected, (state, action) => {
        state.events.loading = false
        state.events.error = action.payload
      })
    
    // 创建比赛项目
    builder
      .addCase(createEventV2.fulfilled, (state, action) => {
        state.events.items.push(action.payload)
      })
    
    // 报名相关
    builder
      .addCase(fetchRegistrations.pending, (state) => {
        state.registrations.loading = true
        state.registrations.error = null
      })
      .addCase(fetchRegistrations.fulfilled, (state, action) => {
        state.registrations.loading = false
        state.registrations.items = action.payload.items || action.payload.data || []
        state.registrations.total = action.payload.total || action.payload.items?.length || 0
        state.registrations.currentPage = action.payload.page || 1
      })
      .addCase(fetchRegistrations.rejected, (state, action) => {
        state.registrations.loading = false
        state.registrations.error = action.payload
      })
    
    // 创建报名
    builder
      .addCase(createRegistration.fulfilled, (state, action) => {
        state.registrations.items.unshift(action.payload)
        state.registrations.total += 1
      })
    
    // 批量报名
    builder
      .addCase(batchRegistrationV2.fulfilled, (state, action) => {
        const newRegistrations = action.payload.registrations || []
        state.registrations.items = [...newRegistrations, ...state.registrations.items]
        state.registrations.total += newRegistrations.length
      })
    
    // 批量审核报名
    builder
      .addCase(approveRegistrationsV2.fulfilled, (state, action) => {
        const approvedIds = action.payload.approvedIds || []
        state.registrations.items = state.registrations.items.map(reg => {
          if (approvedIds.includes(reg.id)) {
            return {
              ...reg,
              status: '已通过',
              reviewedBy: action.payload.reviewedBy,
              reviewedTime: action.payload.reviewedTime
            }
          }
          return reg
        })
      })
    
    // 赛程相关
    builder
      .addCase(fetchSchedulesV2.pending, (state) => {
        state.schedules.loading = true
        state.schedules.error = null
      })
      .addCase(fetchSchedulesV2.fulfilled, (state, action) => {
        state.schedules.loading = false
        state.schedules.items = action.payload.items || action.payload
        state.schedules.calendar = action.payload.calendar || []
      })
      .addCase(fetchSchedulesV2.rejected, (state, action) => {
        state.schedules.loading = false
        state.schedules.error = action.payload
      })
    
    // 自动排程
    builder
      .addCase(autoScheduleV2.pending, (state) => {
        state.schedules.autoScheduling = true
      })
      .addCase(autoScheduleV2.fulfilled, (state, action) => {
        state.schedules.autoScheduling = false
        state.schedules.items = action.payload.schedules || []
        state.schedules.calendar = action.payload.calendar || []
      })
      .addCase(autoScheduleV2.rejected, (state, action) => {
        state.schedules.autoScheduling = false
        state.schedules.error = action.payload
      })
    
    // 成绩相关
    builder
      .addCase(fetchResultsV2.pending, (state) => {
        state.results.loading = true
        state.results.error = null
      })
      .addCase(fetchResultsV2.fulfilled, (state, action) => {
        state.results.loading = false
        state.results.items = action.payload.items || action.payload
      })
      .addCase(fetchResultsV2.rejected, (state, action) => {
        state.results.loading = false
        state.results.error = action.payload
      })
    
    // 创建成绩
    builder
      .addCase(createResultV2.fulfilled, (state, action) => {
        state.results.items.unshift(action.payload)
      })
    
    // 获取排名
    builder
      .addCase(fetchRankingsV2.fulfilled, (state, action) => {
        state.results.rankings = action.payload.rankings || []
      })
    
    // 生成报告
    builder
      .addCase(generateReportV2.pending, (state) => {
        state.reports.generating = true
      })
      .addCase(generateReportV2.fulfilled, (state, action) => {
        state.reports.generating = false
        state.reports.generatedReports.push(action.payload)
      })
      .addCase(generateReportV2.rejected, (state, action) => {
        state.reports.generating = false
        state.results.error = action.payload
      })
    
    // 导出数据
    builder
      .addCase(exportData.pending, (state) => {
        state.reports.exporting = true
        state.reports.exportProgress = 0
      })
      .addCase(exportData.fulfilled, (state, action) => {
        state.reports.exporting = false
        state.reports.exportProgress = 100
        state.reports.exportResult = action.payload
      })
      .addCase(exportData.rejected, (state, action) => {
        state.reports.exporting = false
        state.reports.exportProgress = 0
        state.results.error = action.payload
      })
  }
})

// 导出action creators
export const {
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
  clearAllErrors
} = sportsMeetSlice.actions

// 函数别名导出（为了兼容性）
export const fetchSportsMeetsV2 = fetchSportsMeets
export const fetchRegistrationsV2 = fetchRegistrations
export const fetchEvents = fetchEventsV2
export const createEvent = createEventV2
export const fetchResults = fetchResultsV2
export const createResult = createResultV2
export const fetchSchedules = fetchSchedulesV2
export const autoSchedule = autoScheduleV2
export const batchRegistration = batchRegistrationV2
export const approveRegistrations = approveRegistrationsV2
export const fetchRankings = fetchRankingsV2
export const generateReport = generateReportV2

// 简化的同步action creators（为了兼容旧组件）
export const setSportsMeets = (payload) => ({ type: 'sportsMeet/setSportsMeets', payload })
export const addSportsMeet = (payload) => ({ type: 'sportsMeet/addSportsMeet', payload })
export const deleteSportsMeet = (payload) => ({ type: 'sportsMeet/deleteSportsMeet', payload })

export const setEvents = (payload) => ({ type: 'sportsMeet/setEvents', payload })
export const addEvent = (payload) => ({ type: 'sportsMeet/addEvent', payload })
export const updateEvent = (payload) => ({ type: 'sportsMeet/updateEvent', payload })
export const deleteEvent = (payload) => ({ type: 'sportsMeet/deleteEvent', payload })

export const setVenues = (payload) => ({ type: 'sportsMeet/setVenues', payload })
export const addVenue = (payload) => ({ type: 'sportsMeet/addVenue', payload })
export const updateVenue = (payload) => ({ type: 'sportsMeet/updateVenue', payload })
export const deleteVenue = (payload) => ({ type: 'sportsMeet/deleteVenue', payload })

export const setResults = (payload) => ({ type: 'sportsMeet/setResults', payload })
export const addResult = (payload) => ({ type: 'sportsMeet/addResult', payload })
export const updateResult = (payload) => ({ type: 'sportsMeet/updateResult', payload })
export const deleteResult = (payload) => ({ type: 'sportsMeet/deleteResult', payload })

export const setRegistrations = (payload) => ({ type: 'sportsMeet/setRegistrations', payload })
export const updateRegistration = (payload) => ({ type: 'sportsMeet/updateRegistration', payload })

export const setReferees = (payload) => ({ type: 'sportsMeet/setReferees', payload })
export const addReferee = (payload) => ({ type: 'sportsMeet/addReferee', payload })
export const updateReferee = (payload) => ({ type: 'sportsMeet/updateReferee', payload })
export const deleteReferee = (payload) => ({ type: 'sportsMeet/deleteReferee', payload })

export const setSchedules = (payload) => ({ type: 'sportsMeet/setSchedules', payload })
export const addSchedule = (payload) => ({ type: 'sportsMeet/addSchedule', payload })
export const updateSchedule = (payload) => ({ type: 'sportsMeet/updateSchedule', payload })
export const deleteSchedule = (payload) => ({ type: 'sportsMeet/deleteSchedule', payload })

// 导出reducer
export default sportsMeetSlice.reducer