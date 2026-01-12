#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
V2系统完全升级执行器
V2 Complete Upgrade Executor

自动化执行V1到V2的完全升级过程
"""

import os
import shutil
import json
import time
from datetime import datetime
from typing import Dict, List, Any

class V2UpgradeExecutor:
    """V2升级执行器"""
    
    def __init__(self):
        self.frontend_dir = "frontend/src"
        self.backup_dir = f"v1_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        self.upgrade_results = {}
        
    def create_backup(self) -> Dict[str, Any]:
        """创建V1代码备份"""
        print("📦 创建V1代码备份...")
        
        results = {
            "category": "代码备份",
            "backed_up_files": [],
            "errors": []
        }
        
        # 需要备份的V1文件
        v1_files = [
            "frontend/src/pages/Login.jsx",
            "frontend/src/pages/Dashboard.jsx", 
            "frontend/src/pages/Students.jsx",
            "frontend/src/pages/Classes.jsx",
            "frontend/src/pages/Users.jsx",
            "frontend/src/store/authSlice.js",
            "frontend/src/store/dataSlice.js",
            "frontend/src/store/physicalTestSlice.js",
            "frontend/src/store/sportsMeetSlice.js",
            "frontend/src/services/api.js",
            "frontend/src/components/Layout/Layout.jsx"
        ]
        
        try:
            # 创建备份目录
            os.makedirs(self.backup_dir, exist_ok=True)
            
            for file_path in v1_files:
                if os.path.exists(file_path):
                    # 创建目标目录结构
                    backup_path = os.path.join(self.backup_dir, file_path)
                    backup_dir = os.path.dirname(backup_path)
                    os.makedirs(backup_dir, exist_ok=True)
                    
                    # 复制文件
                    shutil.copy2(file_path, backup_path)
                    results["backed_up_files"].append(file_path)
                    print(f"  ✅ 备份: {file_path}")
                else:
                    print(f"  ⚠️ 文件不存在: {file_path}")
            
            print(f"  📊 成功备份 {len(results['backed_up_files'])} 个文件到 {self.backup_dir}")
            
        except Exception as e:
            error_msg = f"备份失败: {str(e)}"
            results["errors"].append(error_msg)
            print(f"  ❌ {error_msg}")
        
        return results
    
    def create_main_layout_v2(self) -> Dict[str, Any]:
        """创建主布局V2组件"""
        print("🎨 创建主布局V2组件...")
        
        results = {
            "category": "布局组件创建",
            "files_created": [],
            "errors": []
        }
        
        # 创建主布局组件
        main_layout_v2 = '''import { useState, useEffect } from 'react'
import { Layout as AntLayout, Menu, Avatar, Dropdown, Button, theme, Breadcrumb, Badge } from 'antd'
import { useNavigate, useLocation } from 'react-router-dom'
import { useSelector, useDispatch } from 'react-redux'
import { logout } from '../../store/authSliceV2New'
import {
  DashboardOutlined,
  UserOutlined,
  TeamOutlined,
  BookOutlined,
  SettingOutlined,
  LogoutOutlined,
  MenuFoldOutlined,
  MenuUnfoldOutlined,
  TrophyOutlined,
  HeartOutlined,
  CalendarOutlined,
  HomeOutlined,
  BellOutlined
} from '@ant-design/icons'

const { Header, Sider, Content } = AntLayout

const MainLayoutV2 = ({ children }) => {
  const [collapsed, setCollapsed] = useState(false)
  const navigate = useNavigate()
  const location = useLocation()
  const dispatch = useDispatch()
  const { user } = useSelector(state => state.authV2)
  const {
    token: { colorBgContainer, borderRadiusLG },
  } = theme.useToken()

  // 菜单项配置 - 完全V2化
  const menuItems = [
    {
      key: '/',
      icon: <DashboardOutlined />,
      label: '仪表盘',
    },
    {
      key: '/students-v2',
      icon: <UserOutlined />,
      label: '学生管理',
    },
    {
      key: '/classes-v2',
      icon: <TeamOutlined />,
      label: '班级管理',
    },
    {
      key: '/users-v2',
      icon: <SettingOutlined />,
      label: '用户管理',
      style: user?.role !== 'admin' ? { display: 'none' } : {}
    },
    {
      key: '/school-info',
      icon: <BookOutlined />,
      label: '学校信息',
    },
    {
      key: '/school-year',
      icon: <CalendarOutlined />,
      label: '学年管理',
    },
    {
      key: 'physical-test',
      icon: <HeartOutlined />,
      label: '体测系统',
      children: [
        {
          key: '/physical-test',
          label: '体测概览',
        },
        {
          key: '/physical-test/test-items',
          label: '测试项目',
        },
        {
          key: '/physical-test/score-management',
          label: '成绩管理',
        },
        {
          key: '/physical-test/statistics',
          label: '统计分析',
        },
      ],
    },
    {
      key: 'sports-meet',
      icon: <TrophyOutlined />,
      label: '运动会系统',
      children: [
        {
          key: '/sports-meet',
          label: '运动会概览',
        },
        {
          key: '/sports-meet/management',
          label: '运动会管理',
        },
        {
          key: '/sports-meet/events',
          label: '项目管理',
        },
        {
          key: '/sports-meet/registration',
          label: '报名管理',
        },
        {
          key: '/sports-meet/scheduling',
          label: '赛程编排',
        },
        {
          key: '/sports-meet/results',
          label: '成绩录入',
        },
        {
          key: '/sports-meet/reports',
          label: '报告生成',
        },
      ],
    },
  ]

  // 面包屑配置
  const breadcrumbNameMap = {
    '/': '仪表盘',
    '/students-v2': '学生管理',
    '/classes-v2': '班级管理',
    '/users-v2': '用户管理',
    '/school-info': '学校信息',
    '/school-year': '学年管理',
    '/physical-test': '体测概览',
    '/physical-test/test-items': '测试项目',
    '/physical-test/score-management': '成绩管理',
    '/physical-test/statistics': '统计分析',
    '/sports-meet': '运动会概览',
    '/sports-meet/management': '运动会管理',
    '/sports-meet/events': '项目管理',
    '/sports-meet/registration': '报名管理',
    '/sports-meet/scheduling': '赛程编排',
    '/sports-meet/results': '成绩录入',
    '/sports-meet/reports': '报告生成',
  }

  // 生成面包屑项目
  const getBreadcrumbItems = () => {
    const pathSnippets = location.pathname.split('/').filter(i => i)
    const breadcrumbItems = [
      {
        title: <HomeOutlined />,
        key: 'home',
        onClick: () => navigate('/')
      }
    ]

    pathSnippets.forEach((snippet, index) => {
      const url = `/${pathSnippets.slice(0, index + 1).join('/')}`
      const title = breadcrumbNameMap[url]
      if (title) {
        breadcrumbItems.push({
          title,
          key: url,
          onClick: () => navigate(url)
        })
      }
    })

    return breadcrumbItems
  }

  // 用户菜单
  const userMenuItems = [
    {
      key: 'profile',
      icon: <UserOutlined />,
      label: '个人资料',
      onClick: () => navigate('/profile')
    },
    {
      key: 'settings',
      icon: <SettingOutlined />,
      label: '设置',
      onClick: () => navigate('/settings')
    },
    {
      type: 'divider',
    },
    {
      key: 'logout',
      icon: <LogoutOutlined />,
      label: '退出登录',
      onClick: handleLogout
    },
  ]

  function handleLogout() {
    dispatch(logout())
    navigate('/login-v2')
  }

  const handleMenuClick = ({ key }) => {
    navigate(key)
  }

  return (
    <AntLayout style={{ minHeight: '100vh' }}>
      <Sider 
        trigger={null} 
        collapsible 
        collapsed={collapsed}
        style={{
          overflow: 'auto',
          height: '100vh',
          position: 'fixed',
          left: 0,
          top: 0,
          bottom: 0,
          boxShadow: '2px 0 8px rgba(0, 0, 0, 0.15)',
          zIndex: 1000
        }}
      >
        <div style={{
          height: 64,
          margin: '16px 16px 24px 16px',
          background: 'linear-gradient(135deg, rgba(255, 255, 255, 0.2) 0%, rgba(255, 255, 255, 0.1) 100%)',
          borderRadius: 8,
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          color: 'white',
          fontWeight: 'bold',
          fontSize: collapsed ? 14 : 16,
          transition: 'all 0.3s ease',
          border: '1px solid rgba(255, 255, 255, 0.1)',
          cursor: 'pointer'
        }}
        onClick={() => navigate('/')}
        >
          {collapsed ? '体育V2' : '体育教学辅助系统V2'}
        </div>
        <Menu
          theme="dark"
          mode="inline"
          selectedKeys={[location.pathname]}
          items={menuItems}
          onClick={handleMenuClick}
          style={{
            border: 'none',
            background: 'transparent'
          }}
        />
      </Sider>
      
      <AntLayout style={{ 
        marginLeft: collapsed ? 80 : 200, 
        transition: 'margin-left 0.2s',
        background: '#f5f5f5'
      }}>
        <Header
          style={{
            padding: 0,
            background: colorBgContainer,
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
            paddingRight: 24,
            boxShadow: '0 2px 8px rgba(0, 0, 0, 0.06)',
            zIndex: 999,
            position: 'relative'
          }}
        >
          <div style={{ display: 'flex', alignItems: 'center', flex: 1 }}>
            <Button
              type="text"
              icon={collapsed ? <MenuUnfoldOutlined /> : <MenuFoldOutlined />}
              onClick={() => setCollapsed(!collapsed)}
              style={{
                fontSize: '16px',
                width: 64,
                height: 64,
                borderRadius: 0,
                transition: 'all 0.3s ease'
              }}
            />
            
            <Breadcrumb
              items={getBreadcrumbItems()}
              style={{
                margin: '0 16px',
                fontSize: '14px'
              }}
            />
          </div>
          
          <div style={{ 
            display: 'flex', 
            alignItems: 'center', 
            gap: 16,
            padding: '0 8px'
          }}>
            <Badge count={0} size="small">
              <Button 
                type="text" 
                icon={<BellOutlined />} 
                style={{ fontSize: '16px' }}
              />
            </Badge>
            
            <span style={{
              fontSize: 14,
              color: '#595959',
              fontWeight: 500
            }}>
              欢迎，{user?.real_name || user?.username}
            </span>
            <Dropdown
              menu={{ items: userMenuItems }}
              placement="bottomRight"
              arrow
              trigger={['click']}
            >
              <Avatar 
                style={{ 
                  backgroundColor: '#1890ff', 
                  cursor: 'pointer',
                  boxShadow: '0 2px 8px rgba(24, 144, 255, 0.3)',
                  transition: 'all 0.3s ease'
                }}
                icon={<UserOutlined />}
              />
            </Dropdown>
          </div>
        </Header>
        
        <Content
          style={{
            margin: '24px 24px 24px 24px',
            padding: 0,
            minHeight: 'calc(100vh - 112px)',
            background: 'transparent',
            overflow: 'auto'
          }}
        >
          {children}
        </Content>
      </AntLayout>
    </AntLayout>
  )
}

export default MainLayoutV2'''
        
        try:
            # 创建layouts目录
            layouts_dir = "frontend/src/layouts"
            os.makedirs(layouts_dir, exist_ok=True)
            
            # 创建主布局文件
            layout_file = os.path.join(layouts_dir, "MainLayoutV2.jsx")
            with open(layout_file, 'w', encoding='utf-8') as f:
                f.write(main_layout_v2)
            
            results["files_created"].append(layout_file)
            print(f"  ✅ 创建: {layout_file}")
            
        except Exception as e:
            error_msg = f"创建布局组件失败: {str(e)}"
            results["errors"].append(error_msg)
            print(f"  ❌ {error_msg}")
        
        return results
    
    def update_app_jsx(self) -> Dict[str, Any]:
        """更新App.jsx为完全V2版本"""
        print("🔄 更新App.jsx为V2版本...")
        
        results = {
            "category": "App.jsx更新",
            "changes": [],
            "errors": []
        }
        
        # 创建V2版本的App.jsx
        app_v2_content = '''import { Routes, Route, Navigate } from 'react-router-dom'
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

export default App'''
        
        try:
            app_file = "frontend/src/App.jsx"
            with open(app_file, 'w', encoding='utf-8') as f:
                f.write(app_v2_content)
            
            results["changes"].append("完全重写App.jsx为V2版本")
            results["changes"].append("移除V1认证逻辑")
            results["changes"].append("使用MainLayoutV2布局")
            results["changes"].append("简化路由结构")
            print(f"  ✅ 更新: {app_file}")
            
        except Exception as e:
            error_msg = f"更新App.jsx失败: {str(e)}"
            results["errors"].append(error_msg)
            print(f"  ❌ {error_msg}")
        
        return results
    
    def update_store_index(self) -> Dict[str, Any]:
        """更新Redux store为V2版本"""
        print("🗃️ 更新Redux store为V2版本...")
        
        results = {
            "category": "Redux Store更新",
            "changes": [],
            "errors": []
        }
        
        # 创建V2版本的store
        store_v2_content = '''import { configureStore } from '@reduxjs/toolkit'

// V2状态管理
import authSliceV2 from './authSliceV2New'
import dataSliceV2 from './dataSliceV2'
import physicalTestSliceV2 from './physicalTestSliceV2'
import sportsMeetSliceV2 from './sportsMeetSliceV2'
import adminSliceV2 from './adminSliceV2'

// 配置V2 Store
export const store = configureStore({
  reducer: {
    authV2: authSliceV2,
    dataV2: dataSliceV2,
    physicalTestV2: physicalTestSliceV2,
    sportsMeetV2: sportsMeetSliceV2,
    adminV2: adminSliceV2,
  },
  middleware: (getDefaultMiddleware) =>
    getDefaultMiddleware({
      serializableCheck: {
        ignoredActions: ['persist/PERSIST', 'persist/REHYDRATE'],
      },
    }),
  devTools: process.env.NODE_ENV !== 'production',
})

export type RootState = ReturnType<typeof store.getState>
export type AppDispatch = typeof store.dispatch

export default store'''
        
        try:
            store_file = "frontend/src/store/index.js"
            with open(store_file, 'w', encoding='utf-8') as f:
                f.write(store_v2_content)
            
            results["changes"].append("移除所有V1状态管理")
            results["changes"].append("统一使用V2状态管理")
            results["changes"].append("简化store配置")
            print(f"  ✅ 更新: {store_file}")
            
        except Exception as e:
            error_msg = f"更新store失败: {str(e)}"
            results["errors"].append(error_msg)
            print(f"  ❌ {error_msg}")
        
        return results
    
    def create_upgrade_verification(self) -> Dict[str, Any]:
        """创建升级验证脚本"""
        print("🔍 创建升级验证脚本...")
        
        results = {
            "category": "升级验证",
            "files_created": [],
            "errors": []
        }
        
        verification_script = '''#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
V2升级验证脚本
V2 Upgrade Verification Script
"""

import os
import json
from datetime import datetime

class V2UpgradeVerifier:
    """V2升级验证器"""
    
    def __init__(self):
        self.frontend_dir = "frontend/src"
        
    def verify_v2_files(self):
        """验证V2文件存在"""
        print("🔍 验证V2文件...")
        
        required_files = [
            "frontend/src/layouts/MainLayoutV2.jsx",
            "frontend/src/App.jsx",
            "frontend/src/store/index.js",
            "frontend/src/pages/DashboardV2.jsx",
            "frontend/src/pages/StudentsV2.jsx",
            "frontend/src/pages/ClassesV2.jsx",
            "frontend/src/pages/UsersV2.jsx"
        ]
        
        missing_files = []
        existing_files = []
        
        for file_path in required_files:
            if os.path.exists(file_path):
                existing_files.append(file_path)
                print(f"  ✅ {file_path}")
            else:
                missing_files.append(file_path)
                print(f"  ❌ {file_path}")
        
        return {
            "existing_files": existing_files,
            "missing_files": missing_files,
            "completion_rate": len(existing_files) / len(required_files) * 100
        }
    
    def verify_v1_cleanup(self):
        """验证V1文件清理"""
        print("🧹 验证V1文件清理...")
        
        v1_files_to_remove = [
            "frontend/src/components/Layout/Layout.jsx",
            "frontend/src/store/authSlice.js",
            "frontend/src/store/dataSlice.js",
            "frontend/src/services/api.js"
        ]
        
        remaining_files = []
        cleaned_files = []
        
        for file_path in v1_files_to_remove:
            if os.path.exists(file_path):
                remaining_files.append(file_path)
                print(f"  ⚠️ 仍存在: {file_path}")
            else:
                cleaned_files.append(file_path)
                print(f"  ✅ 已清理: {file_path}")
        
        return {
            "cleaned_files": cleaned_files,
            "remaining_files": remaining_files,
            "cleanup_rate": len(cleaned_files) / len(v1_files_to_remove) * 100
        }
    
    def run_verification(self):
        """运行完整验证"""
        print("🚀 开始V2升级验证")
        print("=" * 60)
        
        # 验证V2文件
        v2_results = self.verify_v2_files()
        
        # 验证V1清理
        cleanup_results = self.verify_v1_cleanup()
        
        # 生成报告
        report = {
            "verification_time": datetime.now().isoformat(),
            "v2_files": v2_results,
            "v1_cleanup": cleanup_results,
            "overall_status": "success" if v2_results["completion_rate"] >= 90 else "partial"
        }
        
        # 保存报告
        with open("v2_upgrade_verification_report.json", "w", encoding="utf-8") as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
        
        # 打印摘要
        print("\\n" + "=" * 60)
        print("🎯 V2升级验证完成")
        print("=" * 60)
        print(f"V2文件完成度: {v2_results['completion_rate']:.1f}%")
        print(f"V1清理完成度: {cleanup_results['cleanup_rate']:.1f}%")
        print(f"总体状态: {report['overall_status']}")
        
        if report["overall_status"] == "success":
            print("🎉 V2升级验证成功！")
        else:
            print("⚠️ V2升级部分完成，请检查缺失文件")
        
        return report

if __name__ == "__main__":
    verifier = V2UpgradeVerifier()
    verifier.run_verification()'''
        
        try:
            verification_file = "verify_v2_upgrade.py"
            with open(verification_file, 'w', encoding='utf-8') as f:
                f.write(verification_script)
            
            results["files_created"].append(verification_file)
            print(f"  ✅ 创建: {verification_file}")
            
        except Exception as e:
            error_msg = f"创建验证脚本失败: {str(e)}"
            results["errors"].append(error_msg)
            print(f"  ❌ {error_msg}")
        
        return results
    
    def run_upgrade(self) -> Dict[str, Any]:
        """运行完整升级"""
        print("🚀 开始V2系统完全升级")
        print("=" * 80)
        
        start_time = time.time()
        
        # 执行升级步骤
        upgrade_results = {}
        
        # 1. 创建备份
        upgrade_results["backup"] = self.create_backup()
        
        # 2. 创建主布局V2
        upgrade_results["main_layout"] = self.create_main_layout_v2()
        
        # 3. 更新App.jsx
        upgrade_results["app_update"] = self.update_app_jsx()
        
        # 4. 更新Redux store
        upgrade_results["store_update"] = self.update_store_index()
        
        # 5. 创建验证脚本
        upgrade_results["verification"] = self.create_upgrade_verification()
        
        # 生成升级报告
        end_time = time.time()
        duration = end_time - start_time
        
        report = {
            "upgrade_suite": "V2系统完全升级",
            "execution_time": {
                "start": datetime.fromtimestamp(start_time).isoformat(),
                "end": datetime.fromtimestamp(end_time).isoformat(),
                "duration_seconds": duration
            },
            "upgrade_results": upgrade_results,
            "summary": self.generate_upgrade_summary(upgrade_results)
        }
        
        # 保存升级报告
        self.save_upgrade_report(report)
        
        # 打印摘要
        self.print_upgrade_summary(report)
        
        return report
    
    def generate_upgrade_summary(self, results: Dict[str, Any]) -> Dict[str, Any]:
        """生成升级摘要"""
        summary = {
            "total_steps": len(results),
            "successful_steps": 0,
            "failed_steps": 0,
            "files_created": 0,
            "files_backed_up": 0,
            "changes_made": 0
        }
        
        for step, result in results.items():
            if result.get("errors"):
                summary["failed_steps"] += 1
            else:
                summary["successful_steps"] += 1
            
            # 统计文件操作
            if "files_created" in result:
                summary["files_created"] += len(result["files_created"])
            
            if "backed_up_files" in result:
                summary["files_backed_up"] += len(result["backed_up_files"])
            
            if "changes" in result:
                summary["changes_made"] += len(result["changes"])
        
        return summary
    
    def save_upgrade_report(self, report: Dict[str, Any]):
        """保存升级报告"""
        report_file = f"v2_upgrade_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        try:
            with open(report_file, 'w', encoding='utf-8') as f:
                json.dump(report, f, ensure_ascii=False, indent=2)
            
            print(f"\\n📄 升级报告已保存: {report_file}")
            
        except Exception as e:
            print(f"\\n❌ 保存升级报告失败: {str(e)}")
    
    def print_upgrade_summary(self, report: Dict[str, Any]):
        """打印升级摘要"""
        print("\\n" + "=" * 80)
        print("🎯 V2系统完全升级完成")
        print("=" * 80)
        
        summary = report["summary"]
        
        print(f"📊 升级统计:")
        print(f"   总升级步骤: {summary['total_steps']}")
        print(f"   成功步骤: {summary['successful_steps']}")
        print(f"   失败步骤: {summary['failed_steps']}")
        
        print(f"\\n🔧 文件操作:")
        print(f"   创建文件: {summary['files_created']} 个")
        print(f"   备份文件: {summary['files_backed_up']} 个")
        print(f"   代码更改: {summary['changes_made']} 项")
        
        duration = report["execution_time"]["duration_seconds"]
        print(f"\\n⏱️ 升级时间: {duration:.1f}秒")
        
        # 升级结果
        success_rate = summary["successful_steps"] / summary["total_steps"] * 100
        if success_rate >= 90:
            print(f"\\n🎉 V2升级非常成功！系统已完全升级到V2版本。")
            print(f"\\n💡 下一步:")
            print(f"   1. 运行 python verify_v2_upgrade.py 验证升级")
            print(f"   2. 启动前端服务器测试功能")
            print(f"   3. 检查所有页面和功能是否正常")
        elif success_rate >= 70:
            print(f"\\n✅ V2升级基本成功，部分步骤需要手动处理。")
        else:
            print(f"\\n⚠️ V2升级遇到问题，请检查错误信息并手动修复。")

def main():
    """主函数"""
    try:
        executor = V2UpgradeExecutor()
        report = executor.run_upgrade()
        
        # 根据升级成功率决定退出码
        if "summary" in report:
            success_rate = report["summary"]["successful_steps"] / report["summary"]["total_steps"] * 100
            return 0 if success_rate >= 70 else 1
        else:
            return 1
        
    except KeyboardInterrupt:
        print("\\n⏹️ 用户中断了升级过程")
        return 1
    except Exception as e:
        print(f"\\n💥 升级异常: {str(e)}")
        import traceback
        traceback.print_exc()
        return 1

if __name__ == "__main__":
    exit_code = main()
    exit(exit_code)