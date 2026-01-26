import React from 'react'
import { Navigate } from 'react-router-dom'

// V2 Physical Test Components
import PhysicalTestDashboard from '../components/PhysicalTestV2/Dashboard/PhysicalTestDashboard'
import TestItemsManagement from '../components/PhysicalTestV2/TestItems/TestItemsManagement'
import TestRecordsTable from '../components/PhysicalTestV2/TestRecords/TestRecordsTable'
import StatisticsOverview from '../components/PhysicalTestV2/Statistics/StatisticsOverview'
import ExportManager from '../components/PhysicalTestV2/Reports/ExportManager'

// V2 Sports Meet Components
import SportsMeetDashboard from '../components/SportsMeetV2/Dashboard/SportsMeetDashboard'
import SportsMeetList from '../components/SportsMeetV2/MeetManagement/SportsMeetList'
import EventsManagement from '../components/SportsMeetV2/Events/EventsManagement'
import RegistrationTable from '../components/SportsMeetV2/Registration/RegistrationTable'
import RegistrationTable from '../components/SportsMeetV2/Registration/RegistrationTable'
import ResultsEntry from '../components/SportsMeetV2/Results/ResultsEntry'
import RefereeStation from '../components/SportsMeetV2/Referee/RefereeStation'

// V2路由权限守卫
const V2RouteGuard = ({ children, requiredPermissions = [] }) => {
  // 检查V2认证状态
  const v2Token = localStorage.getItem('v2_token')
  const userPermissions = JSON.parse(localStorage.getItem('v2_user_permissions') || '[]')

  if (!v2Token) {
    return <Navigate to="/login-v2" replace />
  }

  // 检查权限
  if (requiredPermissions.length > 0) {
    const hasPermission = requiredPermissions.some(permission =>
      userPermissions.includes(permission) || userPermissions.includes('admin')
    )

    if (!hasPermission) {
      return <Navigate to="/unauthorized" replace />
    }
  }

  return children
}

// V2体育系统路由配置
export const sportsRoutes = [
  {
    path: '/sports-v2',
    element: <Navigate to="/sports-v2/dashboard" replace />
  },
  {
    path: '/sports-v2/dashboard',
    element: (
      <V2RouteGuard requiredPermissions={['sports_view', 'physical_test_view']}>
        <PhysicalTestDashboard />
      </V2RouteGuard>
    ),
    meta: {
      title: 'V2体育系统概览',
      breadcrumb: ['体育系统V2', '概览']
    }
  },

  // V2体测系统路由
  {
    path: '/sports-v2/physical-test',
    element: <Navigate to="/sports-v2/physical-test/dashboard" replace />
  },
  {
    path: '/sports-v2/physical-test/dashboard',
    element: (
      <V2RouteGuard requiredPermissions={['physical_test_view']}>
        <PhysicalTestDashboard />
      </V2RouteGuard>
    ),
    meta: {
      title: 'V2体测系统概览',
      breadcrumb: ['体育系统V2', '体测系统', '概览']
    }
  },
  {
    path: '/sports-v2/physical-test/items',
    element: (
      <V2RouteGuard requiredPermissions={['physical_test_manage']}>
        <TestItemsManagement />
      </V2RouteGuard>
    ),
    meta: {
      title: 'V2测试项目管理',
      breadcrumb: ['体育系统V2', '体测系统', '项目管理']
    }
  },
  {
    path: '/sports-v2/physical-test/records',
    element: (
      <V2RouteGuard requiredPermissions={['physical_test_view']}>
        <TestRecordsTable />
      </V2RouteGuard>
    ),
    meta: {
      title: 'V2体测记录管理',
      breadcrumb: ['体育系统V2', '体测系统', '记录管理']
    }
  },
  {
    path: '/sports-v2/physical-test/statistics',
    element: (
      <V2RouteGuard requiredPermissions={['physical_test_view']}>
        <StatisticsOverview />
      </V2RouteGuard>
    ),
    meta: {
      title: 'V2体测统计分析',
      breadcrumb: ['体育系统V2', '体测系统', '统计分析']
    }
  },
  {
    path: '/sports-v2/physical-test/export',
    element: (
      <V2RouteGuard requiredPermissions={['physical_test_export']}>
        <ExportManager />
      </V2RouteGuard>
    ),
    meta: {
      title: 'V2数据导出管理',
      breadcrumb: ['体育系统V2', '体测系统', '数据导出']
    }
  },

  // V2运动会系统路由
  {
    path: '/sports-v2/sports-meet',
    element: <Navigate to="/sports-v2/sports-meet/dashboard" replace />
  },
  {
    path: '/sports-v2/sports-meet/dashboard',
    element: (
      <V2RouteGuard requiredPermissions={['sports_meet_view']}>
        <SportsMeetDashboard />
      </V2RouteGuard>
    ),
    meta: {
      title: 'V2运动会系统概览',
      breadcrumb: ['体育系统V2', '运动会系统', '概览']
    }
  },
  {
    path: '/sports-v2/sports-meet/meets',
    element: (
      <V2RouteGuard requiredPermissions={['sports_meet_manage']}>
        <SportsMeetList />
      </V2RouteGuard>
    ),
    meta: {
      title: 'V2运动会管理',
      breadcrumb: ['体育系统V2', '运动会系统', '运动会管理']
    }
  },
  {
    path: '/sports-v2/sports-meet/events',
    element: (
      <V2RouteGuard requiredPermissions={['sports_meet_manage']}>
        <EventsManagement />
      </V2RouteGuard>
    ),
    meta: {
      title: 'V2比赛项目管理',
      breadcrumb: ['体育系统V2', '运动会系统', '项目管理']
    }
  },
  {
    path: '/sports-v2/sports-meet/registration',
    element: (
      <V2RouteGuard requiredPermissions={['sports_meet_view']}>
        <RegistrationTable />
      </V2RouteGuard>
    ),
    meta: {
      title: 'V2报名管理',
      breadcrumb: ['体育系统V2', '运动会系统', '报名管理']
    }
  },
  {
    path: '/sports-v2/sports-meet/referee',
    element: (
      <V2RouteGuard requiredPermissions={['sports_meet_results']}>
        <RefereeStation />
      </V2RouteGuard>
    ),
    meta: {
      title: '裁判工作台',
      breadcrumb: ['体育系统V2', '运动会系统', '裁判工作台']
    }
  },
  {
    path: '/sports-v2/sports-meet/results',
    element: (
      <V2RouteGuard requiredPermissions={['sports_meet_results']}>
        <ResultsEntry />
      </V2RouteGuard>
    ),
    meta: {
      title: 'V2成绩管理',
      breadcrumb: ['体育系统V2', '运动会系统', '成绩管理']
    }
  }
]

// V2导航菜单配置
export const sportsMenuItems = [
  {
    key: 'sports-v2',
    label: '体育系统V2',
    icon: 'TrophyOutlined',
    children: [
      {
        key: 'sports-v2-dashboard',
        label: '系统概览',
        path: '/sports-v2/dashboard',
        icon: 'DashboardOutlined'
      },
      {
        key: 'physical-test-v2',
        label: '体测系统V2',
        icon: 'ExperimentOutlined',
        children: [
          {
            key: 'physical-test-v2-dashboard',
            label: '体测概览',
            path: '/sports-v2/physical-test/dashboard'
          },
          {
            key: 'physical-test-v2-items',
            label: '项目管理',
            path: '/sports-v2/physical-test/items',
            permissions: ['physical_test_manage']
          },
          {
            key: 'physical-test-v2-records',
            label: '记录管理',
            path: '/sports-v2/physical-test/records'
          },
          {
            key: 'physical-test-v2-statistics',
            label: '统计分析',
            path: '/sports-v2/physical-test/statistics'
          },
          {
            key: 'physical-test-v2-export',
            label: '数据导出',
            path: '/sports-v2/physical-test/export',
            permissions: ['physical_test_export']
          }
        ]
      },
      {
        key: 'sports-meet-v2',
        label: '运动会系统V2',
        icon: 'TrophyOutlined',
        children: [
          {
            key: 'sports-meet-v2-dashboard',
            label: '运动会概览',
            path: '/sports-v2/sports-meet/dashboard'
          },
          {
            key: 'sports-meet-v2-meets',
            label: '运动会管理',
            path: '/sports-v2/sports-meet/meets',
            permissions: ['sports_meet_manage']
          },
          {
            key: 'sports-meet-v2-events',
            label: '项目管理',
            path: '/sports-v2/sports-meet/events',
            permissions: ['sports_meet_manage']
          },
          {
            key: 'sports-meet-v2-registration',
            label: '报名管理',
            path: '/sports-v2/sports-meet/registration'
          },
          {
            key: 'sports-meet-v2-referee',
            label: '裁判工作台',
            path: '/sports-v2/sports-meet/referee',
            permissions: ['sports_meet_results']
          },
          {
            key: 'sports-meet-v2-results',
            label: '成绩管理',
            path: '/sports-v2/sports-meet/results',
            permissions: ['sports_meet_results']
          }
        ]
      }
    ]
  }
]

// 权限检查工具函数
export const checkV2Permission = (requiredPermissions = []) => {
  const userPermissions = JSON.parse(localStorage.getItem('v2_user_permissions') || '[]')

  if (userPermissions.includes('admin')) {
    return true
  }

  return requiredPermissions.some(permission => userPermissions.includes(permission))
}

// 过滤菜单项（根据权限）
export const filterMenuByPermissions = (menuItems) => {
  return menuItems.filter(item => {
    if (item.permissions && !checkV2Permission(item.permissions)) {
      return false
    }

    if (item.children) {
      item.children = filterMenuByPermissions(item.children)
      return item.children.length > 0
    }

    return true
  })
}

export default sportsRoutes