import { createSlice, createAsyncThunk } from '@reduxjs/toolkit'

// API基础URL
const API_BASE_URL = 'http://localhost:8002/api/v1'

// 异步thunks
export const fetchPhysicalTestStatistics = createAsyncThunk(
  'physicalTest/fetchStatistics',
  async (params = {}) => {
    const queryParams = new URLSearchParams()
    if (params.grade) queryParams.append('grade', params.grade)
    if (params.className) queryParams.append('className', params.className)
    if (params.schoolYear) queryParams.append('schoolYear', params.schoolYear)
    
    const response = await fetch(`${API_BASE_URL}/physical-test/statistics?${queryParams}`)
    if (!response.ok) {
      throw new Error('获取统计数据失败')
    }
    return await response.json()
  }
)

export const fetchPhysicalTestStatisticsTable = createAsyncThunk(
  'physicalTest/fetchStatisticsTable',
  async () => {
    const response = await fetch(`${API_BASE_URL}/physical-test/statistics/table`)
    if (!response.ok) {
      throw new Error('获取统计表格数据失败')
    }
    return await response.json()
  }
)

export const fetchPhysicalTestRecords = createAsyncThunk(
  'physicalTest/fetchRecords',
  async (params = {}) => {
    const queryParams = new URLSearchParams()
    queryParams.append('page', params.page || 1)
    queryParams.append('page_size', params.page_size || 10)
    if (params.grade) queryParams.append('grade', params.grade)
    if (params.className) queryParams.append('className', params.className)
    if (params.gender) queryParams.append('gender', params.gender)
    if (params.approved !== undefined) queryParams.append('approved', params.approved)
    
    const response = await fetch(`${API_BASE_URL}/physical-test/records?${queryParams}`)
    if (!response.ok) {
      throw new Error('获取体测记录失败')
    }
    return await response.json()
  }
)

// 初始状态
const initialState = {
  // 测试项目配置
  testItems: [
    // 共性指标（所有年级）
    {
      id: 1,
      itemName: '体重指数（BMI）',
      itemCode: 'bmi',
      itemType: 'required',
      unit: 'kg/m²',
      minValue: 10,
      maxValue: 40,
      weight: 15,
      applicableGrades: ['一年级', '二年级', '三年级', '四年级', '五年级', '六年级', '初一', '初二', '初三', '高一', '高二', '高三', '大学一二年级', '大学三四年级'],
      applicableGenders: ['male', 'female'],
      applicableStages: ['小学', '初中', '高中', '大学'],
      isPreset: true
    },
    {
      id: 2,
      itemName: '肺活量',
      itemCode: 'vitalCapacity',
      itemType: 'required',
      unit: 'ml',
      minValue: 500,
      maxValue: 10000,
      weight: 15,
      applicableGrades: ['一年级', '二年级', '三年级', '四年级', '五年级', '六年级', '初一', '初二', '初三', '高一', '高二', '高三', '大学一二年级', '大学三四年级'],
      applicableGenders: ['male', 'female'],
      applicableStages: ['小学', '初中', '高中', '大学'],
      isPreset: true
    },
    {
      id: 3,
      itemName: '50米跑',
      itemCode: 'run50m',
      itemType: 'required',
      unit: 's',
      minValue: 5,
      maxValue: 20,
      weight: 20,
      applicableGrades: ['一年级', '二年级', '三年级', '四年级', '五年级', '六年级', '初一', '初二', '初三', '高一', '高二', '高三', '大学一二年级', '大学三四年级'],
      applicableGenders: ['male', 'female'],
      applicableStages: ['小学', '初中', '高中', '大学'],
      isPreset: true
    },
    // 小学一、二年级特有指标
    {
      id: 4,
      itemName: '坐位体前屈',
      itemCode: 'sitAndReach',
      itemType: 'required',
      unit: 'cm',
      minValue: -20,
      maxValue: 50,
      weight: 30,
      applicableGrades: ['一年级', '二年级'],
      applicableGenders: ['male', 'female'],
      applicableStages: ['小学'],
      isPreset: true
    },
    {
      id: 5,
      itemName: '一分钟跳绳',
      itemCode: 'ropeSkipping',
      itemType: 'required',
      unit: '个',
      minValue: 0,
      maxValue: 200,
      weight: 20,
      applicableGrades: ['一年级', '二年级'],
      applicableGenders: ['male', 'female'],
      applicableStages: ['小学'],
      isPreset: true
    },
    // 小学三、四年级特有指标
    {
      id: 6,
      itemName: '坐位体前屈',
      itemCode: 'sitAndReach',
      itemType: 'required',
      unit: 'cm',
      minValue: -20,
      maxValue: 50,
      weight: 20,
      applicableGrades: ['三年级', '四年级'],
      applicableGenders: ['male', 'female'],
      applicableStages: ['小学'],
      isPreset: true
    },
    {
      id: 7,
      itemName: '一分钟跳绳',
      itemCode: 'ropeSkipping',
      itemType: 'required',
      unit: '个',
      minValue: 0,
      maxValue: 200,
      weight: 20,
      applicableGrades: ['三年级', '四年级'],
      applicableGenders: ['male', 'female'],
      applicableStages: ['小学'],
      isPreset: true
    },
    {
      id: 8,
      itemName: '一分钟仰卧起坐',
      itemCode: 'sitUps',
      itemType: 'required',
      unit: '个',
      minValue: 0,
      maxValue: 100,
      weight: 10,
      applicableGrades: ['三年级', '四年级'],
      applicableGenders: ['male', 'female'],
      applicableStages: ['小学'],
      isPreset: true
    },
    // 小学五、六年级特有指标
    {
      id: 9,
      itemName: '坐位体前屈',
      itemCode: 'sitAndReach',
      itemType: 'required',
      unit: 'cm',
      minValue: -20,
      maxValue: 50,
      weight: 10,
      applicableGrades: ['五年级', '六年级'],
      applicableGenders: ['male', 'female'],
      applicableStages: ['小学'],
      isPreset: true
    },
    {
      id: 10,
      itemName: '一分钟跳绳',
      itemCode: 'ropeSkipping',
      itemType: 'required',
      unit: '个',
      minValue: 0,
      maxValue: 200,
      weight: 10,
      applicableGrades: ['五年级', '六年级'],
      applicableGenders: ['male', 'female'],
      applicableStages: ['小学'],
      isPreset: true
    },
    {
      id: 11,
      itemName: '一分钟仰卧起坐',
      itemCode: 'sitUps',
      itemType: 'required',
      unit: '个',
      minValue: 0,
      maxValue: 100,
      weight: 20,
      applicableGrades: ['五年级', '六年级'],
      applicableGenders: ['male', 'female'],
      applicableStages: ['小学'],
      isPreset: true
    },
    {
      id: 12,
      itemName: '50米×8往返跑',
      itemCode: 'run50m8x',
      itemType: 'required',
      unit: 's',
      minValue: 20,
      maxValue: 100,
      weight: 10,
      applicableGrades: ['五年级', '六年级'],
      applicableGenders: ['male', 'female'],
      applicableStages: ['小学'],
      isPreset: true
    },
    // 初中、高中、大学各年级特有指标
    {
      id: 13,
      itemName: '坐位体前屈',
      itemCode: 'sitAndReach',
      itemType: 'required',
      unit: 'cm',
      minValue: -20,
      maxValue: 50,
      weight: 10,
      applicableGrades: ['初一', '初二', '初三', '高一', '高二', '高三', '大学一二年级', '大学三四年级'],
      applicableGenders: ['male', 'female'],
      applicableStages: ['初中', '高中', '大学'],
      isPreset: true
    },
    {
      id: 14,
      itemName: '立定跳远',
      itemCode: 'standingLongJump',
      itemType: 'required',
      unit: 'cm',
      minValue: 50,
      maxValue: 300,
      weight: 10,
      applicableGrades: ['初一', '初二', '初三', '高一', '高二', '高三', '大学一二年级', '大学三四年级'],
      applicableGenders: ['male', 'female'],
      applicableStages: ['初中', '高中', '大学'],
      isPreset: true
    },
    {
      id: 15,
      itemName: '引体向上',
      itemCode: 'pullUps',
      itemType: 'required',
      unit: '个',
      minValue: 0,
      maxValue: 30,
      weight: 10,
      applicableGrades: ['初一', '初二', '初三', '高一', '高二', '高三', '大学一二年级', '大学三四年级'],
      applicableGenders: ['male'],
      applicableStages: ['初中', '高中', '大学'],
      isPreset: true
    },
    {
      id: 16,
      itemName: '一分钟仰卧起坐',
      itemCode: 'sitUps',
      itemType: 'required',
      unit: '个',
      minValue: 0,
      maxValue: 100,
      weight: 10,
      applicableGrades: ['初一', '初二', '初三', '高一', '高二', '高三', '大学一二年级', '大学三四年级'],
      applicableGenders: ['female'],
      applicableStages: ['初中', '高中', '大学'],
      isPreset: true
    },
    {
      id: 17,
      itemName: '1000米跑',
      itemCode: 'run1000m',
      itemType: 'required',
      unit: 's',
      minValue: 200,
      maxValue: 600,
      weight: 20,
      applicableGrades: ['初一', '初二', '初三', '高一', '高二', '高三', '大学一二年级', '大学三四年级'],
      applicableGenders: ['male'],
      applicableStages: ['初中', '高中', '大学'],
      isPreset: true
    },
    {
      id: 18,
      itemName: '800米跑',
      itemCode: 'run800m',
      itemType: 'required',
      unit: 's',
      minValue: 180,
      maxValue: 500,
      weight: 20,
      applicableGrades: ['初一', '初二', '初三', '高一', '高二', '高三', '大学一二年级', '大学三四年级'],
      applicableGenders: ['female'],
      applicableStages: ['初中', '高中', '大学'],
      isPreset: true
    }
  ],
  
  // 体测记录
  testRecords: [
    {
      id: 1,
      studentName: '学生1',
      educationId: '20240701001',
      gender: 'male',
      grade: '一年级',
      className: '主校区1班',
      testDate: '2026-01-04',
      schoolYearId: 1,
      schoolYearName: '2025-2026学年',
      testItems: {
        height: 120,
        weight: 25,
        vitalCapacity: 1500,
        run50m: 8.5,
        sitAndReach: 15
      },
      totalScore: 85,
      gradeLevel: '良好',
      isApproved: true,
      approvedBy: '管理员',
      approvedTime: '2026-01-04 10:00:00'
    },
    {
      id: 2,
      studentName: '学生2',
      educationId: '20240701002',
      gender: 'female',
      grade: '一年级',
      className: '主校区1班',
      testDate: '2026-01-04',
      schoolYearId: 1,
      schoolYearName: '2025-2026学年',
      testItems: {
        height: 115,
        weight: 22,
        vitalCapacity: 1400,
        run50m: 9.0,
        sitAndReach: 18
      },
      totalScore: 82,
      gradeLevel: '良好',
      isApproved: true,
      approvedBy: '管理员',
      approvedTime: '2026-01-04 10:00:00'
    },
    {
      id: 3,
      studentName: '学生3',
      educationId: '20240701003',
      gender: 'male',
      grade: '一年级',
      className: '主校区1班',
      testDate: '2026-01-04',
      schoolYearId: 1,
      schoolYearName: '2025-2026学年',
      testItems: {
        height: 125,
        weight: 28,
        vitalCapacity: 1600,
        run50m: 8.0,
        sitAndReach: 12
      },
      totalScore: 88,
      gradeLevel: '良好',
      isApproved: false,
      approvedBy: '',
      approvedTime: ''
    }
  ],
  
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
    gradeDistribution: [],
    scoreDistribution: [],
    gradeComparison: [],
    genderComparison: [],
    itemAnalysis: []
  },
  
  // 统计表格数据
  statisticsTable: [],
  
  // 加载状态
  loading: false,
  statisticsLoading: false,
  tableLoading: false,
  
  // 错误信息
  error: null
}

// 创建体测slice
export const physicalTestSlice = createSlice({
  name: 'physicalTest',
  initialState,
  reducers: {
    // 测试项目相关操作
    setTestItems: (state, action) => {
      state.testItems = action.payload
    },
    addTestItem: (state, action) => {
      state.testItems.push(action.payload)
    },
    updateTestItem: (state, action) => {
      const index = state.testItems.findIndex(item => item.id === action.payload.id)
      if (index !== -1) {
        state.testItems[index] = action.payload
      }
    },
    deleteTestItem: (state, action) => {
      state.testItems = state.testItems.filter(item => item.id !== action.payload)
    },
    
    // 体测记录相关操作
    setTestRecords: (state, action) => {
      state.testRecords = action.payload
    },
    addTestRecord: (state, action) => {
      state.testRecords.push(action.payload)
    },
    updateTestRecord: (state, action) => {
      const index = state.testRecords.findIndex(record => record.id === action.payload.id)
      if (index !== -1) {
        state.testRecords[index] = action.payload
      }
    },
    deleteTestRecord: (state, action) => {
      state.testRecords = state.testRecords.filter(record => record.id !== action.payload)
    },
    approveTestRecord: (state, action) => {
      const index = state.testRecords.findIndex(record => record.id === action.payload.id)
      if (index !== -1) {
        state.testRecords[index] = {
          ...state.testRecords[index],
          isApproved: true,
          approvedBy: action.payload.approvedBy,
          approvedTime: action.payload.approvedTime
        }
      }
    },
    
    // 统计数据相关操作
    setStatistics: (state, action) => {
      state.statistics = action.payload
    },
    updateStatistics: (state, action) => {
      state.statistics = { ...state.statistics, ...action.payload }
    },
    setStatisticsTable: (state, action) => {
      state.statisticsTable = action.payload
    },
    
    // 加载状态管理
    setLoading: (state, action) => {
      state.loading = action.payload
    },
    setStatisticsLoading: (state, action) => {
      state.statisticsLoading = action.payload
    },
    setTableLoading: (state, action) => {
      state.tableLoading = action.payload
    },
    setError: (state, action) => {
      state.error = action.payload
    },
    clearError: (state) => {
      state.error = null
    }
  },
  
  // 处理异步thunks
  extraReducers: (builder) => {
    // 获取统计数据
    builder
      .addCase(fetchPhysicalTestStatistics.pending, (state) => {
        state.statisticsLoading = true
        state.error = null
      })
      .addCase(fetchPhysicalTestStatistics.fulfilled, (state, action) => {
        state.statisticsLoading = false
        state.statistics = action.payload
      })
      .addCase(fetchPhysicalTestStatistics.rejected, (state, action) => {
        state.statisticsLoading = false
        state.error = action.error.message
      })
    
    // 获取统计表格数据
    builder
      .addCase(fetchPhysicalTestStatisticsTable.pending, (state) => {
        state.tableLoading = true
        state.error = null
      })
      .addCase(fetchPhysicalTestStatisticsTable.fulfilled, (state, action) => {
        state.tableLoading = false
        state.statisticsTable = action.payload.items
      })
      .addCase(fetchPhysicalTestStatisticsTable.rejected, (state, action) => {
        state.tableLoading = false
        state.error = action.error.message
      })
    
    // 获取体测记录
    builder
      .addCase(fetchPhysicalTestRecords.pending, (state) => {
        state.loading = true
        state.error = null
      })
      .addCase(fetchPhysicalTestRecords.fulfilled, (state, action) => {
        state.loading = false
        state.testRecords = action.payload.items
      })
      .addCase(fetchPhysicalTestRecords.rejected, (state, action) => {
        state.loading = false
        state.error = action.error.message
      })
  }
})

// 导出action creators
export const {
  // 测试项目相关
  setTestItems,
  addTestItem,
  updateTestItem,
  deleteTestItem,
  
  // 体测记录相关
  setTestRecords,
  addTestRecord,
  updateTestRecord,
  deleteTestRecord,
  approveTestRecord,
  
  // 统计数据相关
  setStatistics,
  updateStatistics,
  setStatisticsTable,
  
  // 加载状态管理
  setLoading,
  setStatisticsLoading,
  setTableLoading,
  setError,
  clearError
} = physicalTestSlice.actions

// 导出reducer
export default physicalTestSlice.reducer
