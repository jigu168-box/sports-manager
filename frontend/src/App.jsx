import { Routes, Route, Navigate } from 'react-router-dom'
import { useEffect } from 'react'
import { useDispatch, useSelector } from 'react-redux'
import { initializeAuth } from './store/authSliceV2New'
import { Spin, ConfigProvider, App as AntdApp, message } from 'antd'
import { antdTheme } from './styles/theme'
import './styles/global.css'
import './App.css'
import MainLayoutV2 from './layouts/MainLayoutV2'
import ErrorBoundary from './components/ErrorBoundary'

// V2页面组件
import LoginV2 from './pages/LoginV2Simple'
import Register from './pages/Register'
import DashboardV2 from './pages/DashboardV2'
import SchoolInfo from './pages/SchoolInfo'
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

// 受保护路由组件 - 仅V2认证
const ProtectedRoute = ({ children }) => {
  const authV2 = useSelector(state => state.authV2)
  
  console.log('ProtectedRoute V2 - authV2:', authV2)
  
  // 如果正在加载，显示加载状态
  if (authV2?.loading) {
    console.log('ProtectedRoute V2 - 显示加载状态')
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
  
  // 检查V2认证状态和令牌有效性
  const isAuthenticated = authV2?.isAuthenticated && authV2?.token
  
  console.log('ProtectedRoute V2 - isAuthenticated:', isAuthenticated)
  
  if (!isAuthenticated) {
    console.log('ProtectedRoute V2 - 重定向到登录页面')
    return <Navigate to="/login" replace />
  }
  
  console.log('ProtectedRoute V2 - 允许访问')
  return (
    <ErrorBoundary>
      <MainLayoutV2>{children}</MainLayoutV2>
    </ErrorBoundary>
  )
}

// 公共路由组件（不需要认证）
const PublicRoute = ({ children }) => {
  const authV2 = useSelector(state => state.authV2)
  
  // 如果正在加载，显示加载状态
  if (authV2?.loading) {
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
  
  // 如果V2已经登录，重定向到首页
  if (authV2?.isAuthenticated) {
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
  
  // 初始化V2认证状态
  useEffect(() => {
    console.log('App V2组件初始化，开始恢复认证状态')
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
        <ErrorBoundary>
          <div className="app">
            <Routes>
              {/* 公共路由 */}
              <Route path="/login" element={<PublicRoute><LoginV2 /></PublicRoute>} />
              <Route path="/register" element={<PublicRoute><Register /></PublicRoute>} />
              
              {/* 受保护路由 - 完全V2化 */}
              <Route path="/" element={<ProtectedRoute><DashboardV2 /></ProtectedRoute>} />
              <Route path="/school-info" element={<ProtectedRoute><SchoolInfo /></ProtectedRoute>} />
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