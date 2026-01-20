import { Routes, Route, Navigate } from 'react-router-dom'
import { useEffect } from 'react'
import { useDispatch, useSelector } from 'react-redux'
import { initializeAuth } from './store/authSlice'
import { Spin, ConfigProvider, App as AntdApp, message } from 'antd'
import { antdTheme } from './styles/theme'
import './styles/global.css'
import './App.css'
import MainLayout from './layouts/MainLayout'
import ErrorBoundary from './components/ErrorBoundary'
import { AcademicYearProvider } from './contexts'

// V2页面组件
import Login from './pages/Login'
import Register from './pages/Register'
import Dashboard from './pages/Dashboard'
import SchoolInfo from './pages/SchoolInfo'
import SchoolYearManagement from './pages/SchoolYearManagement'
import StudentHistory from './pages/StudentHistory'

// V2业务组件
import Users from './pages/Users'
import Students from './pages/Students'
import Classes from './pages/Classes'
import Profile from './pages/Profile'
import Settings from './pages/Settings'

// 体测系统页面组件
import PhysicalTestDashboard from './pages/PhysicalTest/Dashboard'
import TestItems from './pages/PhysicalTest/TestItems'
import ScoreManagementPage from './pages/PhysicalTest/ScoreManagementPage'
import ScoreCalculator from './pages/PhysicalTest/ScoreCalculator'
import ScoreReportCard from './pages/PhysicalTest/ScoreReportCard'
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

// 受保护路由组件 - 仅认证
const ProtectedRoute = ({ children }) => {
  const auth = useSelector(state => state.auth)

  console.log('ProtectedRoute - auth:', auth)

  // 如果正在加载，显示加载状态
  if (auth?.loading) {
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

  // 检查认证状态和令牌有效性
  const isAuthenticated = auth?.isAuthenticated && auth?.token

  console.log('ProtectedRoute - isAuthenticated:', isAuthenticated)

  if (!isAuthenticated) {
    console.log('ProtectedRoute - 重定向到登录页面')
    return <Navigate to="/login" replace />
  }

  console.log('ProtectedRoute - 允许访问')
  return (
    <ErrorBoundary>
      <MainLayout>{children}</MainLayout>
    </ErrorBoundary>
  )
}

// 公共路由组件（不需要认证）
const PublicRoute = ({ children }) => {
  const auth = useSelector(state => state.auth)

  // 如果正在加载，显示加载状态
  if (auth?.loading) {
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

  // 如果已经登录，重定向到首页
  if (auth?.isAuthenticated) {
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
        <AcademicYearProvider>
          <ErrorBoundary>
            <div className="app">
              <Routes>
                {/* 公共路由 */}
                <Route path="/login" element={<PublicRoute><Login /></PublicRoute>} />
                <Route path="/register" element={<PublicRoute><Register /></PublicRoute>} />

                {/* 受保护路由 - 完全统一 */}
                <Route path="/" element={<ProtectedRoute><Dashboard /></ProtectedRoute>} />
                <Route path="/school-info" element={<ProtectedRoute><SchoolInfo /></ProtectedRoute>} />
                <Route path="/school-year" element={<ProtectedRoute><SchoolYearManagement /></ProtectedRoute>} />
                <Route path="/student-history" element={<ProtectedRoute><StudentHistory /></ProtectedRoute>} />

                {/* 业务组件路由 */}
                <Route path="/users" element={<ProtectedRoute><Users /></ProtectedRoute>} />
                <Route path="/students" element={<ProtectedRoute><Students /></ProtectedRoute>} />
                <Route path="/classes" element={<ProtectedRoute><Classes /></ProtectedRoute>} />

                {/* 用户个人页面路由 */}
                <Route path="/profile" element={<ProtectedRoute><Profile /></ProtectedRoute>} />
                <Route path="/settings" element={<ProtectedRoute><Settings /></ProtectedRoute>} />

                {/* 体测系统路由 */}
                <Route path="/physical-test" element={<ProtectedRoute><PhysicalTestDashboard /></ProtectedRoute>} />
                <Route path="/physical-test/test-items" element={<ProtectedRoute><TestItems /></ProtectedRoute>} />
                <Route path="/physical-test/score-management" element={<ProtectedRoute><ScoreManagementPage /></ProtectedRoute>} />
                <Route path="/physical-test/score-calculator" element={<ProtectedRoute><ScoreCalculator /></ProtectedRoute>} />
                <Route path="/physical-test/score-report" element={<ProtectedRoute><ScoreReportCard /></ProtectedRoute>} />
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
        </AcademicYearProvider>
      </AntdApp>
    </ConfigProvider>
  )
}

export default App