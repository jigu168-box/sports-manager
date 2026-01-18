import { createSlice } from '@reduxjs/toolkit'

// 简化的初始状态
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
  
  // 场馆信息
  venues: {
    items: [],
    loading: false,
    error: null
  },
  
  // 裁判信息
  referees: {
    items: [],
    loading: false,
    error: null
  }
}

// 创建简化的运动会slice
export const simpleSportsMeetSlice = createSlice({
  name: 'sportsMeet',
  initialState,
  reducers: {
    // 运动会管理
    setSportsMeets: (state, action) => {
      state.sportsMeets.items = action.payload
      state.sportsMeets.error = null
    },
    addSportsMeet: (state, action) => {
      state.sportsMeets.items.push(action.payload)
      state.sportsMeets.error = null
    },
    updateSportsMeet: (state, action) => {
      const index = state.sportsMeets.items.findIndex(meet => meet.id === action.payload.id)
      if (index !== -1) {
        state.sportsMeets.items[index] = action.payload
      }
      if (state.sportsMeets.current?.id === action.payload.id) {
        state.sportsMeets.current = action.payload
      }
      state.sportsMeets.error = null
    },
    deleteSportsMeet: (state, action) => {
      state.sportsMeets.items = state.sportsMeets.items.filter(meet => meet.id !== action.payload)
      if (state.sportsMeets.current?.id === action.payload) {
        state.sportsMeets.current = null
      }
      state.sportsMeets.error = null
    },
    setCurrentSportsMeet: (state, action) => {
      state.sportsMeets.current = action.payload
    },
    
    // 比赛项目管理
    setEvents: (state, action) => {
      state.events.items = action.payload
      state.events.error = null
    },
    addEvent: (state, action) => {
      state.events.items.push(action.payload)
      state.events.error = null
    },
    updateEvent: (state, action) => {
      const index = state.events.items.findIndex(event => event.id === action.payload.id)
      if (index !== -1) {
        state.events.items[index] = action.payload
      }
      state.events.error = null
    },
    deleteEvent: (state, action) => {
      state.events.items = state.events.items.filter(event => event.id !== action.payload)
      state.events.error = null
    },
    
    // 场馆管理
    setVenues: (state, action) => {
      state.venues.items = action.payload
      state.venues.error = null
    },
    addVenue: (state, action) => {
      state.venues.items.push(action.payload)
      state.venues.error = null
    },
    updateVenue: (state, action) => {
      const index = state.venues.items.findIndex(venue => venue.id === action.payload.id)
      if (index !== -1) {
        state.venues.items[index] = action.payload
      }
      state.venues.error = null
    },
    deleteVenue: (state, action) => {
      state.venues.items = state.venues.items.filter(venue => venue.id !== action.payload)
      state.venues.error = null
    },
    
    // 报名管理
    setRegistrations: (state, action) => {
      state.registrations.items = action.payload
      state.registrations.total = action.payload.length
      state.registrations.error = null
    },
    addRegistration: (state, action) => {
      state.registrations.items.push(action.payload)
      state.registrations.total += 1
      state.registrations.error = null
    },
    updateRegistration: (state, action) => {
      const index = state.registrations.items.findIndex(reg => reg.id === action.payload.id)
      if (index !== -1) {
        state.registrations.items[index] = action.payload
      }
      state.registrations.error = null
    },
    deleteRegistration: (state, action) => {
      state.registrations.items = state.registrations.items.filter(reg => reg.id !== action.payload)
      state.registrations.total -= 1
      state.registrations.error = null
    },
    
    // 裁判管理
    setReferees: (state, action) => {
      state.referees.items = action.payload
      state.referees.error = null
    },
    addReferee: (state, action) => {
      state.referees.items.push(action.payload)
      state.referees.error = null
    },
    updateReferee: (state, action) => {
      const index = state.referees.items.findIndex(referee => referee.id === action.payload.id)
      if (index !== -1) {
        state.referees.items[index] = action.payload
      }
      state.referees.error = null
    },
    deleteReferee: (state, action) => {
      state.referees.items = state.referees.items.filter(referee => referee.id !== action.payload)
      state.referees.error = null
    },
    
    // 赛程管理
    setSchedules: (state, action) => {
      state.schedules.items = action.payload
      state.schedules.error = null
    },
    addSchedule: (state, action) => {
      state.schedules.items.push(action.payload)
      state.schedules.error = null
    },
    updateSchedule: (state, action) => {
      const index = state.schedules.items.findIndex(schedule => schedule.id === action.payload.id)
      if (index !== -1) {
        state.schedules.items[index] = action.payload
      }
      state.schedules.error = null
    },
    deleteSchedule: (state, action) => {
      state.schedules.items = state.schedules.items.filter(schedule => schedule.id !== action.payload)
      state.schedules.error = null
    },
    
    // 成绩管理
    setResults: (state, action) => {
      state.results.items = action.payload
      state.results.error = null
    },
    addResult: (state, action) => {
      state.results.items.push(action.payload)
      state.results.error = null
    },
    updateResult: (state, action) => {
      const index = state.results.items.findIndex(result => result.id === action.payload.id)
      if (index !== -1) {
        state.results.items[index] = action.payload
      }
      state.results.error = null
    },
    deleteResult: (state, action) => {
      state.results.items = state.results.items.filter(result => result.id !== action.payload)
      state.results.error = null
    },
    
    // 错误处理
    setError: (state, action) => {
      const { module, error } = action.payload
      if (state[module]) {
        state[module].error = error
      }
    },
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
      state.venues.error = null
      state.referees.error = null
    }
  }
})

// 导出所有 action creators
export const {
  // 运动会管理
  setSportsMeets,
  addSportsMeet,
  updateSportsMeet,
  deleteSportsMeet,
  setCurrentSportsMeet,
  
  // 比赛项目管理
  setEvents,
  addEvent,
  updateEvent,
  deleteEvent,
  
  // 场馆管理
  setVenues,
  addVenue,
  updateVenue,
  deleteVenue,
  
  // 报名管理
  setRegistrations,
  addRegistration,
  updateRegistration,
  deleteRegistration,
  
  // 裁判管理
  setReferees,
  addReferee,
  updateReferee,
  deleteReferee,
  
  // 赛程管理
  setSchedules,
  addSchedule,
  updateSchedule,
  deleteSchedule,
  
  // 成绩管理
  setResults,
  addResult,
  updateResult,
  deleteResult,
  
  // 错误处理
  setError,
  clearError,
  clearAllErrors
} = simpleSportsMeetSlice.actions

// 导出 reducer
export default simpleSportsMeetSlice.reducer