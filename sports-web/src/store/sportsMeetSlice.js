import { createSlice, createAsyncThunk } from '@reduxjs/toolkit'

// API基础URL
const API_BASE_URL = '/api'

// 辅助函数：确保URL路径末尾有斜杠（避免307重定向导致Authorization头丢失）
const ensureTrailingSlash = (url) => {
  const [path, query] = url.split('?')
  const normalizedPath = path.endsWith('/') ? path : path + '/'
  return query ? `${normalizedPath}?${query}` : normalizedPath
}

// 封装的API请求函数 - 自动处理斜杠和Authorization
const apiFetch = async (url, options = {}) => {
  const token = localStorage.getItem('access_token')
  const normalizedUrl = options.skipSlash ? url : ensureTrailingSlash(url)

  // Remove skipSlash from options passed to fetch
  const { skipSlash, ...fetchOptions } = options

  return await fetch(normalizedUrl, {
    ...fetchOptions,
    headers: {
      'Authorization': `Bearer ${token}`,
      'Content-Type': 'application/json',
      ...fetchOptions.headers
    }
  })
}

// 异步thunks - 运动会管理
export const fetchSportsMeets = createAsyncThunk(
  'sportsMeet/fetchSportsMeets',
  async (params = {}, { rejectWithValue }) => {
    try {
      const queryParams = new URLSearchParams()
      if (params.status) queryParams.append('status', params.status)
      if (params.year) queryParams.append('year', params.year)
      if (params.search) queryParams.append('search', params.search)
      if (params.page) queryParams.append('page', params.page)
      if (params.pageSize) queryParams.append('page_size', params.pageSize)

      const response = await apiFetch(`${API_BASE_URL}/sports/meets/?${queryParams}`)
      if (!response.ok) throw new Error('获取运动会列表失败')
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
      const response = await apiFetch(`${API_BASE_URL}/sports/meets/`, {
        method: 'POST',
        body: JSON.stringify(meetData)
      })
      if (!response.ok) {
        const errorText = await response.text()
        throw new Error(`创建运动会失败: ${response.status} - ${errorText}`)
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
      const response = await apiFetch(`${API_BASE_URL}/sports/meets/${meetId}`, {
        method: 'PUT',
        body: JSON.stringify(meetData)
      })
      if (!response.ok) throw new Error('更新运动会失败')
      return await response.json()
    } catch (error) {
      return rejectWithValue(error.message)
    }
  }
)

export const deleteSportsMeet = createAsyncThunk(
  'sportsMeet/deleteSportsMeet',
  async (meetId, { rejectWithValue }) => {
    try {
      const response = await apiFetch(`${API_BASE_URL}/sports/meets/${meetId}`, {
        method: 'DELETE'
      })
      if (!response.ok) throw new Error('删除运动会失败')
      return meetId
    } catch (error) {
      return rejectWithValue(error.message)
    }
  }
)

export const cleanupOrphans = createAsyncThunk(
  'sportsMeet/cleanupOrphans',
  async (meetId, { rejectWithValue }) => {
    try {
      const response = await apiFetch(`${API_BASE_URL}/sports/meets/${meetId}/cleanup-orphans/`, {
        method: 'POST'
      })
      if (!response.ok) {
        const errorData = await response.json().catch(() => ({}));
        throw new Error(errorData.detail || errorData.error || '清理数据失败');
      }
      return await response.json()
    } catch (error) {
      return rejectWithValue(error.message)
    }
  }
)

// 异步thunks - 项目管理
export const fetchEvents = createAsyncThunk(
  'sportsMeet/fetchEvents',
  async (params = {}, { rejectWithValue }) => {
    try {
      const { meetId, ...rest } = params
      if (!meetId) throw new Error('未指定运动会ID')

      const queryParams = new URLSearchParams()
      Object.entries(rest).forEach(([key, value]) => {
        if (value !== undefined && value !== null) queryParams.append(key, value)
      })

      const response = await apiFetch(`${API_BASE_URL}/sports/meets/${meetId}/events/?${queryParams}`)
      if (!response.ok) throw new Error('获取项目列表失败')
      return await response.json()
    } catch (error) {
      return rejectWithValue(error.message)
    }
  }
)

export const createEvent = createAsyncThunk(
  'sportsMeet/createEvent',
  async (eventData, { rejectWithValue }) => {
    try {
      const meetId = eventData.sports_meet_id
      if (!meetId) throw new Error('未指定运动会ID')

      const response = await apiFetch(`${API_BASE_URL}/sports/meets/${meetId}/events/`, {
        method: 'POST',
        body: JSON.stringify(eventData)
      });

      if (!response.ok) {
        let errorMsg = '创建项目失败';
        try {
          const errorData = await response.json();
          errorMsg = errorData.detail || errorData.error || errorData.message || errorMsg;
          if (Array.isArray(errorMsg)) errorMsg = errorMsg.map(d => d.msg || JSON.stringify(d)).join(', ');
        } catch (e) {
          const text = await response.text().catch(() => '');
          if (text) errorMsg = text;
        }
        throw new Error(errorMsg);
      }
      return await response.json()
    } catch (error) {
      return rejectWithValue(error.message || String(error))
    }
  }
)

export const updateEvent = createAsyncThunk(
  'sportsMeet/updateEvent',
  async ({ meetId, eventId, eventData }, { rejectWithValue }) => {
    try {
      const response = await apiFetch(`${API_BASE_URL}/sports/meets/${meetId}/events/${eventId}`, {
        method: 'PUT',
        body: JSON.stringify(eventData)
      });

      if (!response.ok) {
        let errorMsg = '更新项目失败';
        try {
          const errorData = await response.json();
          errorMsg = errorData.detail || errorData.error || errorData.message || errorMsg;
          if (Array.isArray(errorMsg)) errorMsg = errorMsg.map(d => d.msg || JSON.stringify(d)).join(', ');
        } catch (e) {
          const text = await response.text().catch(() => '');
          if (text) errorMsg = text;
        }
        throw new Error(errorMsg);
      }
      return await response.json()
    } catch (error) {
      return rejectWithValue(error.message || String(error))
    }
  }
)

export const deleteEvent = createAsyncThunk(
  'sportsMeet/deleteEvent',
  async ({ meetId, eventId }, { rejectWithValue }) => {
    try {
      const response = await apiFetch(`${API_BASE_URL}/sports/meets/${meetId}/events/${eventId}`, {
        method: 'DELETE'
      });

      if (!response.ok) {
        let errorMsg = '删除项目失败';
        try {
          const errorData = await response.json();
          errorMsg = errorData.detail || errorData.error || errorData.message || errorMsg;
          if (Array.isArray(errorMsg)) errorMsg = errorMsg.map(d => d.msg || JSON.stringify(d)).join(', ');
        } catch (e) {
          const text = await response.text().catch(() => '');
          if (text) errorMsg = text;
        }
        throw new Error(errorMsg);
      }
      return eventId
    } catch (error) {
      return rejectWithValue(error.message || String(error))
    }
  }
)

export const batchDeleteEvents = createAsyncThunk(
  'sportsMeet/batchDeleteEvents',
  async ({ meetId, eventIds }, { rejectWithValue }) => {
    try {
      const response = await apiFetch(`${API_BASE_URL}/sports/meets/${meetId}/events/batch-delete/`, {
        method: 'POST',
        body: JSON.stringify({ event_ids: eventIds })
      });

      if (!response.ok) {
        let errorMsg = '批量删除失败';
        try {
          const errorData = await response.json();
          errorMsg = errorData.detail || errorData.error || errorData.message || errorMsg;
          if (Array.isArray(errorMsg)) errorMsg = errorMsg.map(d => d.msg || JSON.stringify(d)).join(', ');
        } catch (e) {
          const text = await response.text().catch(() => '');
          if (text) errorMsg = text;
        }
        throw new Error(errorMsg);
      }
      return eventIds
    } catch (error) {
      return rejectWithValue(error.message || String(error))
    }
  }
)

// 异步thunks - 场馆管理
export const fetchVenues = createAsyncThunk(
  'sportsMeet/fetchVenues',
  async (params = {}, { rejectWithValue }) => {
    try {
      const meetId = typeof params === 'object' ? params.meetId : params
      if (!meetId) throw new Error('未指定运动会ID')
      const response = await apiFetch(`${API_BASE_URL}/sports/meets/${meetId}/venues/`)
      if (!response.ok) throw new Error('获取场馆列表失败')
      return await response.json()
    } catch (error) {
      return rejectWithValue(error.message)
    }
  }
)

export const createVenue = createAsyncThunk(
  'sportsMeet/createVenue',
  async ({ meetId, venueData }, { rejectWithValue }) => {
    try {
      const response = await apiFetch(`${API_BASE_URL}/sports/meets/${meetId}/venues/`, {
        method: 'POST',
        body: JSON.stringify(venueData)
      })
      if (!response.ok) throw new Error('创建场馆失败')
      return await response.json()
    } catch (error) {
      return rejectWithValue(error.message)
    }
  }
)

export const updateVenue = createAsyncThunk(
  'sportsMeet/updateVenue',
  async ({ meetId, venueId, venueData }, { rejectWithValue }) => {
    try {
      const response = await apiFetch(`${API_BASE_URL}/sports/meets/${meetId}/venues/${venueId}`, {
        method: 'PUT',
        body: JSON.stringify(venueData)
      })
      if (!response.ok) throw new Error('更新场馆失败')
      return await response.json()
    } catch (error) {
      return rejectWithValue(error.message)
    }
  }
)

export const deleteVenue = createAsyncThunk(
  'sportsMeet/deleteVenue',
  async ({ meetId, venueId }, { rejectWithValue }) => {
    try {
      const response = await apiFetch(`${API_BASE_URL}/sports/meets/${meetId}/venues/${venueId}`, {
        method: 'DELETE'
      })
      if (!response.ok) throw new Error('删除场馆失败')
      return venueId
    } catch (error) {
      return rejectWithValue(error.message)
    }
  }
)

// 项目导入
export const importPresetEvents = createAsyncThunk(
  'sportsMeet/importPresetEvents',
  async ({ meetId, eventNames }, { rejectWithValue }) => {
    try {
      const response = await apiFetch(`${API_BASE_URL}/sports/meets/${meetId}/import-preset-events`, {
        method: 'POST',
        body: JSON.stringify({ event_names: eventNames })
      })
      if (!response.ok) {
        const error = await response.json().catch(() => ({}))
        throw new Error(error.detail || '导入预设项目失败')
      }
      return await response.json()
    } catch (error) {
      return rejectWithValue(error.message)
    }
  }
)

export const fetchPresetOptions = createAsyncThunk(
  'sportsMeet/fetchPresetOptions',
  async (_, { rejectWithValue }) => {
    try {
      const response = await apiFetch(`${API_BASE_URL}/sports/meets/preset-options/elementary/`)
      if (!response.ok) throw new Error('获取预设项目列表失败')
      return await response.json()
    } catch (error) {
      return rejectWithValue(error.message)
    }
  }
)

// 报名管理
export const fetchRegistrations = createAsyncThunk(
  'sportsMeet/fetchRegistrations',
  async (params = {}, { rejectWithValue }) => {
    try {
      const queryParams = new URLSearchParams()
      if (params.page) queryParams.append('page', params.page)
      if (params.pageSize) queryParams.append('page_size', params.pageSize)
      if (params.meetId) queryParams.append('sports_meet_id', params.meetId)
      if (params.eventId) queryParams.append('event_id', params.eventId)
      if (params.status) queryParams.append('status', params.status)
      if (params.grade) queryParams.append('grade', params.grade)
      if (params.search) queryParams.append('search', params.search)

      const response = await apiFetch(`${API_BASE_URL}/sports/registrations/?${queryParams}`)
      if (!response.ok) throw new Error('获取报名信息失败')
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
      const response = await apiFetch(`${API_BASE_URL}/sports/registrations/`, {
        method: 'POST',
        body: JSON.stringify(registrationData)
      })
      if (!response.ok) {
        const errorData = await response.json().catch(() => ({}));
        throw new Error(errorData.detail || '创建报名失败');
      }
      return await response.json()
    } catch (error) {
      return rejectWithValue(error.message)
    }
  }
)

export const batchRegistration = createAsyncThunk(
  'sportsMeet/batchRegistration',
  async (batchData, { rejectWithValue }) => {
    try {
      const response = await apiFetch(`${API_BASE_URL}/sports/registrations/batch/`, {
        method: 'POST',
        body: JSON.stringify(batchData)
      })
      if (!response.ok) {
        const errorData = await response.json().catch(() => ({}));
        throw new Error(errorData.detail || '批量报名失败');
      }
      return await response.json()
    } catch (error) {
      return rejectWithValue(error.message)
    }
  }
)

export const deleteRegistration = createAsyncThunk(
  'sportsMeet/deleteRegistration',
  async (registrationId, { rejectWithValue }) => {
    try {
      const response = await apiFetch(`${API_BASE_URL}/sports/registrations/${registrationId}`, {
        method: 'DELETE'
      })
      if (!response.ok) {
        const errorData = await response.json().catch(() => ({}));
        throw new Error(errorData.detail || '取消报名失败');
      }
      return registrationId
    } catch (error) {
      return rejectWithValue(error.message)
    }
  }
)

export const approveRegistrations = createAsyncThunk(
  'sportsMeet/approveRegistrations',
  async ({ registrationIds, status, reviewNotes }, { rejectWithValue }) => {
    try {
      const response = await apiFetch(`${API_BASE_URL}/sports/registrations/batch-approve/`, {
        method: 'PUT',
        body: JSON.stringify({
          registration_ids: registrationIds,
          status: status,
          review_notes: reviewNotes
        })
      })
      if (!response.ok) {
        const errorData = await response.json().catch(() => ({}));
        throw new Error(errorData.detail || '审批失败');
      }
      return await response.json()
    } catch (error) {
      return rejectWithValue(error.message)
    }
  }
)

export const autoNumberAthletes = createAsyncThunk(
  'sportsMeet/autoNumberAthletes',
  async (sportsMeetId, { rejectWithValue }) => {
    try {
      const response = await apiFetch(`${API_BASE_URL}/sports/registrations/auto-number/`, {
        method: 'POST',
        body: JSON.stringify({ sports_meet_id: sportsMeetId })
      })
      if (!response.ok) throw new Error('自动编号失败')
      return await response.json()
    } catch (error) {
      return rejectWithValue(error.message)
    }
  }
)

// 赛程安排
export const fetchSchedules = createAsyncThunk(
  'sportsMeet/fetchSchedules',
  async (params = {}, { rejectWithValue }) => {
    try {
      const queryParams = new URLSearchParams()
      if (params.meetId) queryParams.append('sports_meet_id', params.meetId)
      if (params.eventId) queryParams.append('event_id', params.eventId)
      if (params.date) queryParams.append('scheduled_date', params.date)
      if (params.status) queryParams.append('status', params.status)

      const response = await apiFetch(`${API_BASE_URL}/sports/schedules/?${queryParams}`)
      if (!response.ok) throw new Error('获取赛程失败')
      return await response.json()
    } catch (error) {
      return rejectWithValue(error.message)
    }
  }
)

export const autoSchedule = createAsyncThunk(
  'sportsMeet/autoSchedule',
  async (generationData, { rejectWithValue }) => {
    try {
      const response = await apiFetch(`${API_BASE_URL}/sports/schedules/auto/`, {
        method: 'POST',
        body: JSON.stringify(generationData)
      })
      if (!response.ok) throw new Error('自动编排失败')
      return await response.json()
    } catch (error) {
      return rejectWithValue(error.message)
    }
  }
)

export const batchCreateSchedules = createAsyncThunk(
  'sportsMeet/batchCreateSchedules',
  async (schedules, { rejectWithValue }) => {
    try {
      const response = await apiFetch(`${API_BASE_URL}/sports/schedules/batch/`, {
        method: 'POST',
        body: JSON.stringify(schedules)
      })
      if (!response.ok) throw new Error('批量创建赛程失败')
      return await response.json()
    } catch (error) {
      return rejectWithValue(error.message)
    }
  }
)

export const updateSchedule = createAsyncThunk(
  'sportsMeet/updateSchedule',
  async (scheduleData, { rejectWithValue }) => {
    try {
      const { id, ...data } = scheduleData
      const response = await apiFetch(`${API_BASE_URL}/sports/schedules/${id}/`, {
        method: 'PUT',
        body: JSON.stringify(data)
      })
      if (!response.ok) throw new Error('更新赛程失败')
      return await response.json()
    } catch (error) {
      return rejectWithValue(error.message)
    }
  }
)

export const batchDeleteSchedules = createAsyncThunk(
  'sportsMeet/batchDeleteSchedules',
  async ({ meetId, scheduleIds }, { rejectWithValue }) => {
    try {
      const response = await apiFetch(`${API_BASE_URL}/sports/schedules/batch-delete/`, {
        method: 'POST',
        body: JSON.stringify(scheduleIds)
      })
      if (!response.ok) throw new Error('批量删除赛程失败')
      return scheduleIds
    } catch (error) {
      return rejectWithValue(error.message)
    }
  }
)

export const fetchScheduleCalendar = createAsyncThunk(
  'sportsMeet/fetchScheduleCalendar',
  async ({ meetId, startDate, endDate }, { rejectWithValue }) => {
    try {
      if (!meetId) throw new Error('未指定运动会ID')
      const queryParams = new URLSearchParams()
      queryParams.append('sports_meet_id', meetId)
      if (startDate) queryParams.append('start_date', startDate)
      if (endDate) queryParams.append('end_date', endDate)

      const response = await apiFetch(`${API_BASE_URL}/sports/schedules/calendar?${queryParams}`, { skipSlash: true })
      if (!response.ok) throw new Error('获取赛程日历失败')
      return await response.json()
    } catch (error) {
      return rejectWithValue(error.message)
    }
  }
)

// 成绩管理
export const fetchResults = createAsyncThunk(
  'sportsMeet/fetchResults',
  async (params = {}, { rejectWithValue }) => {
    try {
      const queryParams = new URLSearchParams()
      if (params.meet_id) queryParams.append('sports_meet_id', params.meet_id)
      if (params.event_id) queryParams.append('event_id', params.event_id)
      if (params.schedule_id) queryParams.append('schedule_id', params.schedule_id)
      if (params.student_id) queryParams.append('student_id', params.student_id)
      if (params.status) queryParams.append('status', params.status)
      if (params.page) queryParams.append('page', params.page)
      if (params.page_size) queryParams.append('page_size', params.page_size)

      const response = await apiFetch(`${API_BASE_URL}/sports/results/?${queryParams}`)
      if (!response.ok) throw new Error('获取成绩失败')
      return await response.json()
    } catch (error) {
      return rejectWithValue(error.message)
    }
  }
)

export const createResult = createAsyncThunk(
  'sportsMeet/createResult',
  async (resultData, { rejectWithValue }) => {
    try {
      const response = await apiFetch(`${API_BASE_URL}/sports/results/`, {
        method: 'POST',
        body: JSON.stringify(resultData)
      })
      if (!response.ok) throw new Error('录入成绩失败')
      return await response.json()
    } catch (error) {
      return rejectWithValue(error.message)
    }
  }
)

export const verifyResult = createAsyncThunk(
  'sportsMeet/verifyResult',
  async ({ id, status, verified }, { rejectWithValue }) => {
    try {
      const response = await apiFetch(`${API_BASE_URL}/sports/results/${id}`, {
        method: 'PUT',
        body: JSON.stringify({ status, verified })
      })
      if (!response.ok) throw new Error('核实成绩失败')
      return await response.json()
    } catch (error) {
      return rejectWithValue(error.message)
    }
  }
)

export const fetchRankings = createAsyncThunk(
  'sportsMeet/fetchRankings',
  async (eventId, { rejectWithValue }) => {
    try {
      const response = await apiFetch(`${API_BASE_URL}/sports/results/rankings/${eventId}/`)
      if (!response.ok) throw new Error('获取排名失败')
      return await response.json()
    } catch (error) {
      return rejectWithValue(error.message)
    }
  }
)

export const batchCreateResults = createAsyncThunk(
  'sportsMeet/batchCreateResults',
  async (batchData, { rejectWithValue }) => {
    try {
      const response = await apiFetch(`${API_BASE_URL}/sports/results/batch/`, {
        method: 'POST',
        body: JSON.stringify(batchData)
      })
      if (!response.ok) {
        const errorText = await response.text()
        throw new Error(`批量录入成绩失败: ${errorText}`)
      }
      return await response.json()
    } catch (error) {
      return rejectWithValue(error.message)
    }
  }
)

// 报告导出
export const generateReport = createAsyncThunk(
  'sportsMeet/generateReport',
  async (reportParams, { rejectWithValue }) => {
    try {
      const { meetId, ...params } = reportParams
      const queryParams = new URLSearchParams(params)
      const response = await apiFetch(`${API_BASE_URL}/sports/reports/results-book/?sports_meet_id=${meetId}&${queryParams}`)
      if (!response.ok) throw new Error('生成报告失败')
      return await response.json()
    } catch (error) {
      return rejectWithValue(error.message)
    }
  }
)

export const fetchStandings = createAsyncThunk(
  'sportsMeet/fetchStandings',
  async (params, { rejectWithValue }) => {
    try {
      const meetId = typeof params === 'object' ? params.meetId : params
      if (!meetId) throw new Error('未指定运动会ID')
      const response = await apiFetch(`${API_BASE_URL}/sports/reports/standings/?sports_meet_id=${meetId}`)
      if (!response.ok) throw new Error('获取积分榜失败')
      return await response.json()
    } catch (error) {
      return rejectWithValue(error.message)
    }
  }
)

// 裁判员管理
export const fetchReferees = createAsyncThunk(
  'sportsMeet/fetchReferees',
  async (meetId, { rejectWithValue }) => {
    try {
      if (!meetId) throw new Error('未指定运动会ID')
      const response = await apiFetch(`${API_BASE_URL}/sports/meets/${meetId}/referees/`)
      if (!response.ok) throw new Error('获取裁判员列表失败')
      return await response.json()
    } catch (error) {
      return rejectWithValue(error.message)
    }
  }
)

export const createReferee = createAsyncThunk(
  'sportsMeet/createReferee',
  async (refereeData, { rejectWithValue }) => {
    try {
      const meetId = refereeData.sports_meet_id
      if (!meetId) throw new Error('未指定运动会ID')
      const response = await apiFetch(`${API_BASE_URL}/sports/meets/${meetId}/referees/`, {
        method: 'POST',
        body: JSON.stringify(refereeData)
      })
      if (!response.ok) throw new Error('创建裁判员失败')
      return await response.json()
    } catch (error) {
      return rejectWithValue(error.message)
    }
  }
)

export const updateReferee = createAsyncThunk(
  'sportsMeet/updateReferee',
  async ({ meetId, refereeId, refereeData }, { rejectWithValue }) => {
    try {
      const response = await apiFetch(`${API_BASE_URL}/sports/meets/${meetId}/referees/${refereeId}/`, {
        method: 'PUT',
        body: JSON.stringify(refereeData)
      })
      if (!response.ok) throw new Error('更新裁判员失败')
      return await response.json()
    } catch (error) {
      return rejectWithValue(error.message)
    }
  }
)

export const deleteReferee = createAsyncThunk(
  'sportsMeet/deleteReferee',
  async ({ meetId, refereeId }, { rejectWithValue }) => {
    try {
      const response = await apiFetch(`${API_BASE_URL}/sports/meets/${meetId}/referees/${refereeId}/`, {
        method: 'DELETE'
      })
      if (!response.ok) throw new Error('删除裁判员失败')
      return refereeId
    } catch (error) {
      return rejectWithValue(error.message)
    }
  }
)

export const importReferees = createAsyncThunk(
  'sportsMeet/importReferees',
  async ({ meetId, referees }, { rejectWithValue }) => {
    try {
      const response = await apiFetch(`${API_BASE_URL}/sports/meets/${meetId}/referees/batch-import/`, {
        method: 'POST',
        body: JSON.stringify(referees)
      })
      if (!response.ok) throw new Error('批量导入裁判员失败')
      return await response.json()
    } catch (error) {
      return rejectWithValue(error.message)
    }
  }
)

// 初始状态
const initialState = {
  sportsMeets: { items: [], total: 0, current: null, loading: false, error: null },
  venues: { items: [], loading: false, error: null },
  events: { items: [], total: 0, categories: ['田赛', '径赛', '球类', '游泳', '体操', '武术', '其他'], loading: false, error: null },
  registrations: { items: [], total: 0, loading: false, error: null },
  schedules: { items: [], total: 0, calendar: [], calendarData: {}, autoScheduling: false, loading: false, error: null },
  results: { items: [], total: 0, currentPage: 1, pageSize: 10, loading: false, error: null },
  referees: { items: [], loading: false, error: null },
  reports: { generating: false, generatedReports: [], exporting: false, exportProgress: 0, exportResult: null, standings: [] },
  ui: {
    modals: { meetForm: false, eventForm: false, venueForm: false, scheduleForm: false, resultForm: false, batchRegistration: false, autoSchedule: false, reportGenerator: false, exportData: false },
    tableSettings: { pageSize: 10, sortField: '', sortOrder: '' }
  }
}

export const sportsMeetSlice = createSlice({
  name: 'sportsMeet',
  initialState,
  reducers: {
    setSportsMeets: (state, action) => { state.sportsMeets.items = action.payload },
    addSportsMeet: (state, action) => { state.sportsMeets.items.push(action.payload) },
    updateSportsMeet: (state, action) => {
      const index = state.sportsMeets.items.findIndex(meet => meet.id === action.payload.id)
      if (index !== -1) state.sportsMeets.items[index] = action.payload
      if (state.sportsMeets.current?.id === action.payload.id) state.sportsMeets.current = action.payload
    },
    deleteSportsMeet: (state, action) => {
      state.sportsMeets.items = state.sportsMeets.items.filter(meet => meet.id !== action.payload)
      if (state.sportsMeets.current?.id === action.payload) state.sportsMeets.current = null
    },
    setCurrentSportsMeet: (state, action) => { state.sportsMeets.current = action.payload },
    setEvents: (state, action) => { state.events.items = action.payload },
    addEvent: (state, action) => { state.events.items.push(action.payload) },
    updateEvent: (state, action) => {
      const index = state.events.items.findIndex(e => e.id === action.payload.id)
      if (index !== -1) state.events.items[index] = action.payload
    },
    deleteEvent: (state, action) => { state.events.items = state.events.items.filter(e => e.id !== action.payload) },
    setVenues: (state, action) => { state.venues.items = action.payload },
    addVenue: (state, action) => { state.venues.items.push(action.payload) },
    updateVenue: (state, action) => {
      const index = state.venues.items.findIndex(v => v.id === action.payload.id)
      if (index !== -1) state.venues.items[index] = action.payload
    },
    deleteVenue: (state, action) => { state.venues.items = state.venues.items.filter(v => v.id !== action.payload) },
    setRegistrations: (state, action) => {
      state.registrations.items = action.payload.items || action.payload;
      state.registrations.total = action.payload.total || (action.payload.items ? action.payload.items.length : (Array.isArray(action.payload) ? action.payload.length : 0));
    },
    updateRegistration: (state, action) => {
      const index = state.registrations.items.findIndex(r => r.id === action.payload.id)
      if (index !== -1) state.registrations.items[index] = action.payload
    },
    setReferees: (state, action) => { state.referees.items = action.payload },
    addReferee: (state, action) => { state.referees.items.push(action.payload) },
    setSchedules: (state, action) => { state.schedules.items = action.payload },
    addSchedule: (state, action) => { state.schedules.items.push(action.payload) },
    deleteSchedule: (state, action) => { state.schedules.items = state.schedules.items.filter(s => s.id !== action.payload) },
    setResults: (state, action) => {
      state.results.items = action.payload.items || action.payload;
      state.results.total = action.payload.total || (action.payload.items ? action.payload.items.length : (Array.isArray(action.payload) ? action.payload.length : 0));
    },
    addResult: (state, action) => { state.results.items.push(action.payload) },
    updateResult: (state, action) => {
      const index = state.results.items.findIndex(r => r.id === action.payload.id)
      if (index !== -1) state.results.items[index] = action.payload
    },
    deleteResult: (state, action) => { state.results.items = state.results.items.filter(r => r.id !== action.payload) },
    setSelectedRegistrations: (state, action) => { state.registrations.selected = action.payload },
    setSelectedResults: (state, action) => { state.results.selected = action.payload },
    setReportProgress: (state, action) => { state.reports.generating = action.payload },
    setExportProgress: (state, action) => { state.reports.exportProgress = action.payload },
    clearError: (state, action) => { if (state[action.payload]) state[action.payload].error = null },
    clearAllErrors: (state) => { ['sportsMeets', 'events', 'registrations', 'schedules', 'results', 'referees'].forEach(k => { if (state[k]) state[k].error = null }) }
  },
  extraReducers: (builder) => {
    builder
      // 裁判员
      .addCase(fetchReferees.pending, (state) => { state.referees.loading = true })
      .addCase(fetchReferees.fulfilled, (state, action) => {
        state.referees.loading = false
        state.referees.items = action.payload
      })
      .addCase(fetchReferees.rejected, (state, action) => { state.referees.loading = false; state.referees.error = action.payload })
      .addCase(createReferee.fulfilled, (state, action) => {
        state.referees.items.push(action.payload)
      })
      .addCase(updateReferee.fulfilled, (state, action) => {
        const index = state.referees.items.findIndex(r => r.id === action.payload.id)
        if (index !== -1) state.referees.items[index] = action.payload
      })
      .addCase(deleteReferee.fulfilled, (state, action) => {
        state.referees.items = state.referees.items.filter(r => r.id !== action.payload)
      })
      // 运动会
      .addCase(fetchSportsMeets.pending, (state) => { state.sportsMeets.loading = true })
      .addCase(fetchSportsMeets.fulfilled, (state, action) => {
        state.sportsMeets.loading = false
        state.sportsMeets.items = action.payload.items || action.payload
        state.sportsMeets.total = action.payload.total || (action.payload.items ? action.payload.items.length : action.payload.length)
      })
      .addCase(fetchSportsMeets.rejected, (state, action) => { state.sportsMeets.loading = false; state.sportsMeets.error = action.payload })
      // 项目
      .addCase(fetchEvents.pending, (state) => { state.events.loading = true })
      .addCase(fetchEvents.fulfilled, (state, action) => {
        state.events.loading = false
        state.events.items = action.payload.items || action.payload
        state.events.total = action.payload.total || (action.payload.items ? action.payload.items.length : action.payload.length)
      })
      .addCase(fetchEvents.rejected, (state, action) => { state.events.loading = false; state.events.error = action.payload })
      // 场馆
      .addCase(fetchVenues.pending, (state) => { state.venues.loading = true })
      .addCase(fetchVenues.fulfilled, (state, action) => { state.venues.loading = false; state.venues.items = action.payload })
      .addCase(fetchVenues.rejected, (state, action) => { state.venues.loading = false; state.venues.error = action.payload })
      // 报名
      .addCase(fetchRegistrations.pending, (state) => { state.registrations.loading = true })
      .addCase(fetchRegistrations.fulfilled, (state, action) => {
        state.registrations.loading = false
        state.registrations.items = action.payload.items || action.payload
        state.registrations.total = action.payload.total || (action.payload.items ? action.payload.items.length : action.payload.length)
      })
      // 赛程
      .addCase(fetchSchedules.pending, (state) => { state.schedules.loading = true })
      .addCase(fetchSchedules.fulfilled, (state, action) => {
        state.schedules.loading = false
        state.schedules.items = action.payload.items || action.payload
        state.schedules.total = action.payload.total || (action.payload.items ? action.payload.items.length : action.payload.length)
      })
      .addCase(fetchSchedules.rejected, (state, action) => { state.schedules.loading = false; state.schedules.error = action.payload })
      // 赛程日历
      .addCase(fetchScheduleCalendar.pending, (state) => { state.schedules.loading = true })
      .addCase(fetchScheduleCalendar.fulfilled, (state, action) => {
        state.schedules.loading = false
        state.schedules.calendarData = action.payload.calendar_data || {}
      })
      .addCase(fetchScheduleCalendar.rejected, (state, action) => { state.schedules.loading = false; state.schedules.error = action.payload })
      // 成绩
      .addCase(fetchResults.pending, (state) => { state.results.loading = true })
      .addCase(fetchResults.fulfilled, (state, action) => {
        state.results.loading = false
        state.results.items = action.payload.items || action.payload
        state.results.total = action.payload.total || (action.payload.items ? action.payload.items.length : action.payload.length)
      })
      .addCase(fetchStandings.fulfilled, (state, action) => { state.reports.standings = action.payload.rankings || [] })
      .addCase(updateSchedule.fulfilled, (state, action) => {
        const index = state.schedules.items.findIndex(s => s.id === action.payload.id)
        if (index !== -1) state.schedules.items[index] = action.payload
      })
  }
})

export const {
  setSportsMeets, addSportsMeet, updateSportsMeet: updateSportsMeetAction, deleteSportsMeet: deleteSportsMeetAction, setCurrentSportsMeet,
  setEvents, addEvent, updateEvent: updateEventAction, deleteEvent: deleteEventAction,
  setVenues, addVenue, updateVenue: updateVenueAction, deleteVenue: deleteVenueAction,
  setRegistrations, updateRegistration,
  setReferees, addReferee,
  setSchedules, addSchedule, updateSchedule: updateScheduleSync, deleteSchedule,
  setResults, addResult, updateResult, deleteResult,
  setSelectedRegistrations, setSelectedResults, setReportProgress, setExportProgress,
  clearError, clearAllErrors
} = sportsMeetSlice.actions

// 兼容性导出
export const fetchSportsMeetsAsync = fetchSportsMeets
export const updateSportsMeetAsync = updateSportsMeet
export const deleteSportsMeetAsync = deleteSportsMeet
export const fetchEventsV2 = fetchEvents
export const createEventV2 = createEvent
export const updateEventV2 = updateEvent
export const deleteEventV2 = deleteEvent
export const batchDeleteEventsV2 = batchDeleteEvents
export const importPresetEventsV2 = importPresetEvents
export const fetchPresetOptionsV2 = fetchPresetOptions
export const fetchVenuesV2 = fetchVenues
export const createVenueV2 = createVenue
export const updateVenueV2 = updateVenue
export const deleteVenueV2 = deleteVenue
export const fetchRegistrationsV2 = fetchRegistrations
export const createRegistrationV2 = createRegistration
export const batchRegistrationV2 = batchRegistration
export const deleteRegistrationV2 = deleteRegistration
export const approveRegistrationsV2 = approveRegistrations
export const autoNumberAthletesV2 = autoNumberAthletes
export const fetchSchedulesV2 = fetchSchedules
export const fetchScheduleCalendarV2 = fetchScheduleCalendar
export const autoScheduleV2 = autoSchedule
export const batchCreateSchedulesV2 = batchCreateSchedules
export const batchDeleteSchedulesV2 = batchDeleteSchedules
export const fetchResultsV2 = fetchResults
export const createResultV2 = createResult
export const verifyResultV2 = verifyResult
export const batchCreateResultsV2 = batchCreateResults
export const fetchRankingsV2 = fetchRankings
export const cleanupOrphansV2 = cleanupOrphans
export const generateReportV2 = generateReport

export default sportsMeetSlice.reducer
