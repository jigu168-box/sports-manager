import React from 'react'
import { render } from '@testing-library/react'
import { Provider } from 'react-redux'
import { configureStore } from '@reduxjs/toolkit'
import { BrowserRouter } from 'react-router-dom'
import physicalTestSlice from '../store/physicalTestSlice'
import sportsMeetSlice from '../store/sportsMeetSlice'

// Create a test store with initial state
export function createTestStore(preloadedState = {}) {
  return configureStore({
    reducer: {
      physicalTestV2: physicalTestSlice,
      sportsMeetV2: sportsMeetSlice,
      // Add legacy sportsMeet reducer for compatibility
      sportsMeet: (state = {
        registrations: [], // registrations should be an array
        events: [], // events should be an array
        currentSportsMeet: null,
        athletes: { items: [] }
      }, action) => state,
      // Add data reducer for student data
      data: (state = { students: { items: [] } }, action) => state
    },
    preloadedState,
  })
}

// Custom render function that includes providers
export function renderWithProviders(
  ui,
  {
    preloadedState = {},
    store = createTestStore(preloadedState),
    ...renderOptions
  } = {}
) {
  function Wrapper({ children }) {
    return (
      <Provider store={store}>
        <BrowserRouter>
          {children}
        </BrowserRouter>
      </Provider>
    )
  }

  return { store, ...render(ui, { wrapper: Wrapper, ...renderOptions }) }
}

// Mock data generators
export const mockPhysicalTestData = {
  testItems: [
    {
      id: 1,
      itemName: '身高',
      itemCode: 'height',
      itemType: 'required',
      unit: 'cm',
      minValue: 100,
      maxValue: 200,
      weight: 10,
      applicableGrades: ['一年级', '二年级'],
      applicableGenders: ['男', '女'],
      applicableStages: ['小学'],
      isPreset: true,
      createdAt: '2024-01-01T00:00:00Z',
      updatedAt: '2024-01-01T00:00:00Z'
    },
    {
      id: 2,
      itemName: '体重',
      itemCode: 'weight',
      itemType: 'required',
      unit: 'kg',
      minValue: 20,
      maxValue: 100,
      weight: 10,
      applicableGrades: ['一年级', '二年级'],
      applicableGenders: ['男', '女'],
      applicableStages: ['小学'],
      isPreset: true,
      createdAt: '2024-01-01T00:00:00Z',
      updatedAt: '2024-01-01T00:00:00Z'
    }
  ],
  testRecords: [
    {
      id: 1,
      studentId: 1,
      studentName: '张三',
      educationId: '2024001',
      gender: '男',
      grade: '一年级',
      className: '一班',
      testDate: '2024-01-15',
      schoolYearId: 1,
      schoolYearName: '2023-2024学年',
      testItems: { height: 120, weight: 25 },
      totalScore: 85,
      gradeLevel: '良好',
      isApproved: true,
      approvedBy: '李老师',
      approvedTime: '2024-01-16T10:00:00Z',
      createdAt: '2024-01-15T08:00:00Z',
      updatedAt: '2024-01-16T10:00:00Z'
    },
    {
      id: 2,
      studentId: 2,
      studentName: '李四',
      educationId: '2024002',
      gender: '女',
      grade: '一年级',
      className: '一班',
      testDate: '2024-01-15',
      schoolYearId: 1,
      schoolYearName: '2023-2024学年',
      testItems: { height: 118, weight: 23 },
      totalScore: 90,
      gradeLevel: '优秀',
      isApproved: false,
      approvedBy: null,
      approvedTime: null,
      createdAt: '2024-01-15T08:30:00Z',
      updatedAt: '2024-01-15T08:30:00Z'
    }
  ],
  statistics: {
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
        { range: '80-89', count: 40 },
        { range: '70-79', count: 25 },
        { range: '60-69', count: 5 },
        { range: '0-59', count: 5 }
      ],
      gradeComparison: [
        { grade: '一年级', average: 85 },
        { grade: '二年级', average: 83 },
        { grade: '三年级', average: 81 }
      ]
    }
  }
}

export const mockSportsMeetData = {
  sportsMeets: [
    {
      id: 1,
      name: '2024年春季运动会',
      description: '学校春季运动会',
      startDate: '2024-04-15',
      endDate: '2024-04-17',
      status: 'registration',
      registrationStart: '2024-03-01T00:00:00Z',
      registrationEnd: '2024-04-01T23:59:59Z',
      venue: '学校操场',
      organizer: '体育组',
      rules: { maxEventsPerStudent: 3 },
      createdAt: '2024-02-01T00:00:00Z',
      updatedAt: '2024-02-01T00:00:00Z'
    },
    {
      id: 2,
      name: '2024年秋季运动会',
      description: '学校秋季运动会',
      startDate: '2024-10-15',
      endDate: '2024-10-17',
      status: 'planning',
      registrationStart: '2024-09-01T00:00:00Z',
      registrationEnd: '2024-10-01T23:59:59Z',
      venue: '学校操场',
      organizer: '体育组',
      rules: { maxEventsPerStudent: 3 },
      createdAt: '2024-08-01T00:00:00Z',
      updatedAt: '2024-08-01T00:00:00Z'
    }
  ],
  events: [
    {
      id: 1,
      sportsMeetId: 1,
      name: '100米跑',
      category: '田径',
      gender: '男',
      gradeRange: ['一年级', '二年级'],
      maxParticipants: 8,
      isTeamEvent: false,
      teamSize: 1,
      qualificationRules: { minAge: 6, maxAge: 8 },
      scoringRules: { type: 'time', unit: 'seconds' },
      status: 'active',
      createdAt: '2024-02-15T00:00:00Z',
      updatedAt: '2024-02-15T00:00:00Z'
    },
    {
      id: 2,
      sportsMeetId: 1,
      name: '跳远',
      category: '田径',
      gender: '女',
      gradeRange: ['一年级', '二年级'],
      maxParticipants: 8,
      isTeamEvent: false,
      teamSize: 1,
      qualificationRules: { minAge: 6, maxAge: 8 },
      scoringRules: { type: 'distance', unit: 'meters' },
      status: 'active',
      createdAt: '2024-02-15T00:00:00Z',
      updatedAt: '2024-02-15T00:00:00Z'
    }
  ],
  registrations: [
    {
      id: 1,
      sportsMeetId: 1,
      eventId: 1,
      studentId: 1,
      studentName: '张三',
      grade: '一年级',
      className: '一班',
      athleteNumber: 'A001',
      registrationTime: '2024-03-15T10:00:00Z',
      status: 'approved',
      reviewedBy: '李老师',
      reviewedTime: '2024-03-16T09:00:00Z',
      notes: '',
      createdAt: '2024-03-15T10:00:00Z',
      updatedAt: '2024-03-16T09:00:00Z'
    },
    {
      id: 2,
      sportsMeetId: 1,
      eventId: 2,
      studentId: 2,
      studentName: '李四',
      grade: '一年级',
      className: '一班',
      athleteNumber: 'A002',
      registrationTime: '2024-03-15T11:00:00Z',
      status: 'pending',
      reviewedBy: null,
      reviewedTime: null,
      notes: '',
      createdAt: '2024-03-15T11:00:00Z',
      updatedAt: '2024-03-15T11:00:00Z'
    }
  ]
}

// Initial state for tests
export const initialPhysicalTestState = {
  testItems: {
    items: [],
    loading: false,
    error: null
  },
  testRecords: {
    items: [],
    total: 0,
    currentPage: 1,
    pageSize: 10,
    loading: false,
    error: null
  },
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
    loading: false,
    error: null
  },
  nationalStandards: {
    standards: [],
    currentVersion: '',
    versions: [],
    loading: false,
    error: null
  },
  batchOperations: {
    importing: false,
    importProgress: 0,
    importResult: null,
    exporting: false,
    exportProgress: 0,
    exportResult: null
  },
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

export const initialSportsMeetState = {
  sportsMeets: {
    items: [],
    current: null,
    loading: false,
    error: null
  },
  events: {
    items: [],
    categories: ['田径', '球类', '游泳', '体操', '武术', '其他'],
    loading: false,
    error: null
  },
  registrations: {
    items: [],
    total: 0,
    currentPage: 1,
    pageSize: 10,
    loading: false,
    error: null
  },
  schedules: {
    items: [],
    calendar: [],
    autoScheduling: false,
    loading: false,
    error: null
  },
  results: {
    items: [],
    rankings: [],
    loading: false,
    error: null
  },
  athletes: {
    items: [],
    statistics: {},
    loading: false,
    error: null
  },
  reports: {
    generating: false,
    generatedReports: [],
    exporting: false,
    exportProgress: 0,
    exportResult: null
  },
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

export * from '@testing-library/react'
export { renderWithProviders as render }