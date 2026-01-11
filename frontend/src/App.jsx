import { Routes, Route, Navigate } from 'react-router-dom'
import { useEffect } from 'react'
import { useDispatch, useSelector } from 'react-redux'
import { initializeAuth } from './store/authSlice'
import { initializeAuth as initializeAuthV2 } from './store/authSliceV2New'
import { Spin, ConfigProvider, App as AntdApp, message } from 'antd'
import { antdTheme } from './styles/theme'
import './styles/global.css'
import './App.css'
import Layout from './components/Layout/Layout'
import ErrorBoundary from './components/ErrorBoundary'
import TestRedux from './TestRedux' // 测试组件

// 页面组件
import Login from './pages/Login'
import LoginV2 from './pages/LoginV2' // 新增V2登录页面
import LoginV2Simple from './pages/LoginV2Simple' // 简化版V2登录
import Register from './pages/Register'
import Dashboard from './pages/Dashboard'
import DashboardV2 from './pages/DashboardV2' // V2仪表板
import SchoolInfo from './pages/SchoolInfo'
import Classes from './pages/Classes'
import Students from './pages/Students'
import Users from './pages/Users'
import SchoolYearManagement from './pages/SchoolYearManagement'
import StudentHistory from './pages/StudentHistory'

// V2业务组件
import UsersV2 from './pages/UsersV2'
import StudentsV2 from './pages/StudentsV2'
import ClassesV2 from './pages/ClassesV2'

// 体测系统页面组件
import PhysicalTestDashboard from './pages/PhysicalTest/Dashboard'
import TestItems from './pages/PhysicalTest/TestItems'
import ScoreManagementPage from './pages/PhysicalTest/ScoreManagementPage'
import StatisticsPage from './pages/PhysicalTest/StatisticsPage'

// 运动会编排系统页面组件
import SportsMeetDashboard from './pages/SportsMeet/Dashboard'
import SportsMeetManagement from './pages/SportsMeet/SportsMeetManagement'
import EventManagementPage from './pages/SportsMeet/EventManagementPage'
import RegistrationManagementPage from './pages/SportsMeet/RegistrationManagementPage'
import RegistrationAuditPage from './pages/SportsMeet/RegistrationAuditPage'
import RegistrationStatisticsPage from './pages/SportsMeet/RegistrationStatisticsPage'
import SchedulingPage from './pages/SportsMeet/SchedulingPage'
import ResultRecordPage from './pages/SportsMeet/ResultRecordPage'
import ReportGenerationPage from './pages/SportsMeet/ReportGenerationPage'
import RefereeManagement from './pages/SportsMeet/RefereeManagement'
import VenueManagement from './pages/SportsMeet/VenueManagement'

// 受保护路由组件
const ProtectedRoute = ({ children }) => {
  // 检查V1和V2认证状态
  const authV1 = useSelector(state => state.auth)
  const authV2 = useSelector(state => state.authV2)
  
  console.log('ProtectedRoute - authV1:', authV1)
  console.log('ProtectedRoute - authV2:', authV2)
  
  // 如果任一版本正在加载，显示加载状态
  const loading = authV1?.loading || authV2?.loading
  if (loading) {
    console.log('ProtectedRoute - 显示加载状态')
    return (
      <div style={{ 
        display: 'flex', 
        justifyContent: 'center', 
        alignItems: 'center', 
        height: '100vh' 
      }}>
        <Spin size="large" tip="加载中..." />
      </div>
    )
  }
  
  // 检查V1或V2认证状态和令牌有效性
  const isV1Authenticated = authV1?.isAuthenticated && authV1?.token
  const isV2Authenticated = authV2?.isAuthenticated && authV2?.token
  
  console.log('ProtectedRoute - isV1Authenticated:', isV1Authenticated)
  console.log('ProtectedRoute - isV2Authenticated:', isV2Authenticated)
  
  if (!isV1Authenticated && !isV2Authenticated) {
    console.log('ProtectedRoute - 重定向到登录页面')
    return <Navigate to="/login" replace />
  }
  
  console.log('ProtectedRoute - 允许访问')
  return (
    <ErrorBoundary>
      <Layout>{children}</Layout>
    </ErrorBoundary>
  )
}

// 公共路由组件（不需要认证）
const PublicRoute = ({ children }) => {
  // 检查V1和V2认证状态
  const authV1 = useSelector(state => state.auth)
  const authV2 = useSelector(state => state.authV2)
  
  // 如果任一版本正在加载，显示加载状态
  const loading = authV1?.loading || authV2?.loading
  if (loading) {
    return (
      <div style={{ 
        display: 'flex', 
        justifyContent: 'center', 
        alignItems: 'center', 
        height: '100vh' 
      }}>
        <Spin size="large" tip="加载中..." />
      </div>
    )
  }
  
  // 如果V1或V2已经登录，重定向到首页
  const isV1Authenticated = authV1?.isAuthenticated
  const isV2Authenticated = authV2?.isAuthenticated
  
  if (isV1Authenticated || isV2Authenticated) {
    return <Navigate to="/" replace />
  }
  
  return (
    <ErrorBoundary>
      {children}
    </ErrorBoundary>
  )
}

function App() {
  const dispatch = useDispatch()
  
  // 初始化认证状态
  useEffect(() => {
    console.log('App组件初始化，开始恢复认证状态')
    dispatch(initializeAuth())
    dispatch(initializeAuthV2()) // 同时初始化V2认证状态
  }, [dispatch])

  // 配置全局message
  useEffect(() => {
    message.config({
      top: 100,
      duration: 3,
      maxCount: 3,
    })
  }, [])

  return (
    <ConfigProvider theme={antdTheme}>
      <AntdApp>
        <ErrorBoundary>
          <div className="app">
            <Routes>
              {/* 公共路由 */}
              <Route path="/login" element={<PublicRoute><Login /></PublicRoute>} />
              <Route path="/login-v2" element={<PublicRoute><LoginV2 /></PublicRoute>} />
              <Route path="/login-v2-simple" element={<PublicRoute><LoginV2Simple /></PublicRoute>} />
              <Route path="/register" element={<PublicRoute><Register /></PublicRoute>} />
              <Route path="/test-redux" element={<TestRedux />} /> {/* 测试路由 */}
              
              {/* 受保护路由 - 基础功能 */}
              <Route path="/" element={<ProtectedRoute><DashboardV2 /></ProtectedRoute>} />
              <Route path="/dashboard" element={<ProtectedRoute><Dashboard /></ProtectedRoute>} />
              <Route path="/dashboard-v2" element={<ProtectedRoute><DashboardV2 /></ProtectedRoute>} />
              <Route path="/school-info" element={<ProtectedRoute><SchoolInfo /></ProtectedRoute>} />
              <Route path="/classes" element={<ProtectedRoute><Classes /></ProtectedRoute>} />
              <Route path="/students" element={<ProtectedRoute><Students /></ProtectedRoute>} />
              <Route path="/users" element={<ProtectedRoute><Users /></ProtectedRoute>} />
              <Route path="/school-year" element={<ProtectedRoute><SchoolYearManagement /></ProtectedRoute>} />
              <Route path="/student-history" element={<ProtectedRoute><StudentHistory /></ProtectedRoute>} />
              
              {/* V2业务组件路由 */}
              <Route path="/users-v2" element={<ProtectedRoute><UsersV2 /></ProtectedRoute>} />
              <Route path="/students-v2" element={<ProtectedRoute><StudentsV2 /></ProtectedRoute>} />
              <Route path="/classes-v2" element={<ProtectedRoute><ClassesV2 /></ProtectedRoute>} />
              
              {/* 体测系统路由 */}
              <Route path="/physical-test" element={<ProtectedRoute><PhysicalTestDashboard /></ProtectedRoute>} />
              <Route path="/physical-test/test-items" element={<ProtectedRoute><TestItems /></ProtectedRoute>} />
              <Route path="/physical-test/score-management" element={<ProtectedRoute><ScoreManagementPage /></ProtectedRoute>} />
              <Route path="/physical-test/statistics" element={<ProtectedRoute><StatisticsPage /></ProtectedRoute>} />
              
              {/* 运动会编排系统路由 */}
              <Route path="/sports-meet" element={<ProtectedRoute><SportsMeetDashboard /></ProtectedRoute>} />
              <Route path="/sports-meet/management" element={<ProtectedRoute><SportsMeetManagement /></ProtectedRoute>} />
              <Route path="/sports-meet/events" element={<ProtectedRoute><EventManagementPage /></ProtectedRoute>} />
              <Route path="/sports-meet/registration" element={<ProtectedRoute><RegistrationManagementPage /></ProtectedRoute>} />
              <Route path="/sports-meet/audit" element={<ProtectedRoute><RegistrationAuditPage /></ProtectedRoute>} />
              <Route path="/sports-meet/statistics" element={<ProtectedRoute><RegistrationStatisticsPage /></ProtectedRoute>} />
              <Route path="/sports-meet/scheduling" element={<ProtectedRoute><SchedulingPage /></ProtectedRoute>} />
              <Route path="/sports-meet/results" element={<ProtectedRoute><ResultRecordPage /></ProtectedRoute>} />
              <Route path="/sports-meet/reports" element={<ProtectedRoute><ReportGenerationPage /></ProtectedRoute>} />
              <Route path="/sports-meet/referees" element={<ProtectedRoute><RefereeManagement /></ProtectedRoute>} />
              <Route path="/sports-meet/venues" element={<ProtectedRoute><VenueManagement /></ProtectedRoute>} />
              
              {/* 404路由 */}
              <Route path="*" element={<Navigate to="/" replace />} />
            </Routes>
          </div>
        </ErrorBoundary>
      </AntdApp>
    </ConfigProvider>
  )
}

export default App
