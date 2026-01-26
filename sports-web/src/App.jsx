import { Routes, Route, Navigate } from 'react-router-dom'
import { useEffect } from 'react'
import { useDispatch, useSelector } from 'react-redux'
import { initializeAuth } from './store/authSlice'
import { Spin, message } from 'antd'
import './App.css'
import MainLayout from './layouts/MainLayout'
import ErrorBoundary from './components/ErrorBoundary'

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
import ResultRecordPageV2 from './pages/SportsMeet/ResultRecordPageV2'
import ReportGenerationPageV2 from './pages/SportsMeet/ReportGenerationPageV2'
import RefereeManagement from './pages/SportsMeet/RefereeManagement'
import RefereeStationPage from './pages/SportsMeet/RefereeStationPage'
import VenueManagement from './pages/SportsMeet/VenueManagement'
import ChiefRefereeDashboardPage from './pages/SportsMeet/ChiefRefereeDashboardPage'
import ClassMatchManagement from './pages/ClassMatchManagement'

// 移动端组件
import MobileRefereePage from './pages/SportsMeet/MobileRefereePage'
import MobileLivePage from './pages/SportsMeet/MobileLivePage'

// 受保护路由组件 - 仅认证
const ProtectedRoute = ({ children }) => {
  const auth = useSelector(state => state.auth)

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

  const isAuthenticated = auth?.isAuthenticated && auth?.token

  if (!isAuthenticated) {
    return <Navigate to="/login" replace />
  }

  return (
    <ErrorBoundary>
      <MainLayout>{children}</MainLayout>
    </ErrorBoundary>
  )
}

// 公共路由组件（不需要认证）
const PublicRoute = ({ children }) => {
  const auth = useSelector(state => state.auth)
  if (auth?.loading) {
    return (
      <div style={{ display: 'flex', justifyContent: 'center', alignItems: 'center', height: '100vh' }}>
        <Spin size="large" tip="加载中..." />
      </div>
    )
  }
  if (auth?.isAuthenticated) {
    return <Navigate to="/" replace />
  }
  return <ErrorBoundary>{children}</ErrorBoundary>
}

// 移动端专用路由容器
const MobileProtectedRoute = ({ children }) => {
  const auth = useSelector(state => state.auth)
  if (auth?.loading) return <div style={{ display: 'flex', justifyContent: 'center', alignItems: 'center', height: '100vh' }}><Spin size="large" /></div>
  return <ErrorBoundary>{children}</ErrorBoundary>
}

function App() {
  const dispatch = useDispatch()

  useEffect(() => {
    dispatch(initializeAuth())
  }, [dispatch])

  useEffect(() => {
    message.config({
      top: 100,
      duration: 3,
      maxCount: 3,
    })
  }, [])

  return (
    <div className="app">
      <Routes>
        <Route path="/login" element={<PublicRoute><Login /></PublicRoute>} />
        <Route path="/register" element={<PublicRoute><Register /></PublicRoute>} />

        <Route path="/" element={<ProtectedRoute><Dashboard /></ProtectedRoute>} />
        <Route path="/school-info" element={<ProtectedRoute><SchoolInfo /></ProtectedRoute>} />
        <Route path="/school-year" element={<ProtectedRoute><SchoolYearManagement /></ProtectedRoute>} />
        <Route path="/student-history" element={<ProtectedRoute><StudentHistory /></ProtectedRoute>} />

        <Route path="/users" element={<ProtectedRoute><Users /></ProtectedRoute>} />
        <Route path="/students" element={<ProtectedRoute><Students /></ProtectedRoute>} />
        <Route path="/classes" element={<ProtectedRoute><Classes /></ProtectedRoute>} />

        <Route path="/profile" element={<ProtectedRoute><Profile /></ProtectedRoute>} />
        <Route path="/settings" element={<ProtectedRoute><Settings /></ProtectedRoute>} />

        <Route path="/physical-test" element={<ProtectedRoute><PhysicalTestDashboard /></ProtectedRoute>} />
        <Route path="/physical-test/test-items" element={<ProtectedRoute><TestItems /></ProtectedRoute>} />
        <Route path="/physical-test/score-management" element={<ProtectedRoute><ScoreManagementPage /></ProtectedRoute>} />
        <Route path="/physical-test/score-calculator" element={<ProtectedRoute><ScoreCalculator /></ProtectedRoute>} />
        <Route path="/physical-test/score-report" element={<ProtectedRoute><ScoreReportCard /></ProtectedRoute>} />
        <Route path="/physical-test/statistics" element={<ProtectedRoute><StatisticsPage /></ProtectedRoute>} />

        <Route path="/sports-meet" element={<ProtectedRoute><SportsMeetDashboard /></ProtectedRoute>} />
        <Route path="/sports-meet/management" element={<ProtectedRoute><SportsMeetManagement /></ProtectedRoute>} />
        <Route path="/sports-meet/events" element={<ProtectedRoute><EventManagementPage /></ProtectedRoute>} />
        <Route path="/sports-meet/registration" element={<ProtectedRoute><RegistrationManagementPage /></ProtectedRoute>} />
        <Route path="/sports-meet/audit" element={<ProtectedRoute><RegistrationAuditPage /></ProtectedRoute>} />
        <Route path="/sports-meet/statistics" element={<ProtectedRoute><RegistrationStatisticsPage /></ProtectedRoute>} />
        <Route path="/sports-meet/scheduling" element={<ProtectedRoute><SchedulingPage /></ProtectedRoute>} />
        <Route path="/sports-meet/results" element={<ProtectedRoute><ResultRecordPageV2 /></ProtectedRoute>} />
        <Route path="/sports-meet/reports" element={<ProtectedRoute><ReportGenerationPageV2 /></ProtectedRoute>} />
        <Route path="/sports-meet/referee-station" element={<ProtectedRoute><RefereeStationPage /></ProtectedRoute>} />
        <Route path="/sports-meet/referees" element={<ProtectedRoute><RefereeManagement /></ProtectedRoute>} />
        <Route path="/sports-meet/referee-dashboard" element={<ProtectedRoute><ChiefRefereeDashboardPage /></ProtectedRoute>} />
        <Route path="/sports-meet/referee-mobile/:scheduleId" element={<MobileProtectedRoute><MobileRefereePage /></MobileProtectedRoute>} />
        <Route path="/sports-meet/live" element={<MobileLivePage />} />
        <Route path="/sports-meet/venues" element={<ProtectedRoute><VenueManagement /></ProtectedRoute>} />

        <Route path="/class-match/management" element={<ProtectedRoute><ClassMatchManagement /></ProtectedRoute>} />

        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </div>
  )
}

export default App