import { useState } from 'react'
import { Layout as AntLayout, Menu, Avatar, Dropdown, Button, theme, Breadcrumb } from 'antd'
import { useNavigate, useLocation } from 'react-router-dom'
import { useSelector, useDispatch } from 'react-redux'
// import { logout } from '../../store/authSliceV2New.js'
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
  SafetyCertificateOutlined
} from '@ant-design/icons'

const { Header, Sider, Content } = AntLayout

const MainLayoutV2 = ({ children }) => {
  const [collapsed, setCollapsed] = useState(false)
  const navigate = useNavigate()
  const location = useLocation()
  const dispatch = useDispatch()
  const { user } = useSelector(state => state.auth || {})
  const {
    token: { colorBgContainer },
  } = theme.useToken()

  // 菜单项配置 (增加 roles 字段用于权限控制)
  const allMenuItems = [
    {
      key: '/',
      icon: <DashboardOutlined />,
      label: '仪表盘',
      roles: ['admin', 'teacher', 'student']
    },
    {
      key: 'system-management',
      icon: <SettingOutlined />,
      label: '系统管理',
      roles: ['admin', 'teacher'],
      children: [
        {
          key: '/students',
          icon: <UserOutlined />,
          label: '学生管理',
          roles: ['admin', 'teacher']
        },
        {
          key: '/classes',
          icon: <TeamOutlined />,
          label: '班级管理',
          roles: ['admin', 'teacher']
        },
        {
          key: '/users',
          icon: <SettingOutlined />,
          label: '用户管理',
          roles: ['admin'] // 仅超级管理员
        },
        {
          key: '/school-info',
          icon: <BookOutlined />,
          label: '学校信息',
          roles: ['admin']
        },
        {
          key: '/school-year',
          icon: <CalendarOutlined />,
          label: '学年管理',
          roles: ['admin']
        },
      ]
    },
    {
      key: 'physical-test',
      icon: <HeartOutlined />,
      label: '体测系统',
      roles: ['admin', 'teacher', 'student'],
      children: [
        {
          key: '/physical-test',
          label: '体测概览',
          roles: ['admin', 'teacher']
        },
        {
          key: '/physical-test/test-items',
          label: '测试项目',
          roles: ['admin', 'teacher']
        },
        {
          key: '/physical-test/score-management',
          label: '成绩管理',
          roles: ['admin', 'teacher']
        },
        {
          key: '/physical-test/score-calculator',
          label: '成绩计算器',
          roles: ['admin', 'teacher', 'student'],
          // 预留更细粒度的权限位，如果需要针对特定用户关闭，可在此增加逻辑
        },
        {
          key: '/physical-test/score-report',
          label: '成绩登记卡',
          roles: ['admin', 'teacher', 'student']
        },
        {
          key: '/physical-test/statistics',
          label: '统计分析',
          roles: ['admin', 'teacher']
        },
      ],
    },
    {
      key: 'class-match',
      icon: <CalendarOutlined />,
      label: '班级赛管理',
      roles: ['admin', 'teacher'],
      children: [
        {
          key: '/class-match/management',
          label: '赛程编排',
          roles: ['admin', 'teacher']
        }
      ]
    },
    {
      key: 'sports-meet',
      icon: <TrophyOutlined />,
      label: '运动会系统',
      roles: ['admin', 'teacher'],
      children: [
        {
          key: '/sports-meet',
          label: '运动会概览',
          roles: ['admin', 'teacher']
        },
        {
          key: '/sports-meet/management',
          label: '运动会管理',
          roles: ['admin']
        },
        {
          key: '/sports-meet/events',
          label: '项目管理',
          roles: ['admin', 'teacher']
        },
        {
          key: '/sports-meet/venues',
          label: '场地管理',
          roles: ['admin']
        },
        {
          key: '/sports-meet/referees',
          label: '裁判管理',
          roles: ['admin', 'teacher']
        },
        {
          key: '/sports-meet/registration',
          label: '报名管理',
          roles: ['admin', 'teacher']
        },
        {
          key: '/sports-meet/scheduling',
          label: '赛程编排',
          roles: ['admin']
        },
        {
          key: '/sports-meet/referee-station',
          label: '裁判工作台',
          roles: ['teacher']
        },
        {
          key: '/sports-meet/results',
          label: '成绩总记录',
          roles: ['admin', 'teacher']
        },
        {
          key: '/sports-meet/referee-dashboard',
          label: '成绩公告中心',
          roles: ['admin', 'teacher', 'student']
        },
        {
          key: '/sports-meet/reports',
          label: '报告生成',
          roles: ['admin', 'teacher']
        },
      ],
    },
  ]

  // 根据角色过滤菜单
  const filterMenuItems = (items, userRole) => {
    return items
      .filter(item => !item.roles || item.roles.includes(userRole))
      .map(item => {
        if (item.children) {
          const filteredChildren = filterMenuItems(item.children, userRole)
          return filteredChildren.length > 0 ? { ...item, children: filteredChildren } : null
        }
        return item
      })
      .filter(Boolean)
  }

  const menuItems = filterMenuItems(allMenuItems, user?.role || 'student')

  // 面包屑配置
  const breadcrumbNameMap = {
    '/': '仪表盘',
    '/students': '学生管理',
    '/classes': '班级管理',
    '/users': '用户管理',
    '/school-info': '学校信息',
    '/school-year': '学年管理',
    '/physical-test': '体测概览',
    '/physical-test/test-items': '测试项目',
    '/physical-test/score-management': '成绩管理',
    '/physical-test/score-calculator': '成绩计算器',
    '/physical-test/score-report': '成绩登记卡',
    '/physical-test/statistics': '统计分析',
    '/sports-meet': '运动会概览',
    '/sports-meet/management': '运动会管理',
    '/sports-meet/events': '项目管理',
    '/sports-meet/venues': '场地管理',
    '/sports-meet/registration': '报名管理',
    '/sports-meet/scheduling': '赛程编排',
    '/sports-meet/referee-station': '裁判工作台',
    '/sports-meet/results': '成绩总记录',
    '/sports-meet/reports': '报告生成',
    '/sports-meet/referees': '裁判管理',
    '/sports-meet/referee-dashboard': '成绩公告中心',
    '/class-match/management': '班级赛编排',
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

    pathSnippets.forEach((_, index) => {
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

  // 处理退出登录
  const handleLogout = () => {
    // dispatch(logout())
    localStorage.removeItem('access_token')
    localStorage.removeItem('user_info')
    navigate('/login')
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
          height: '100vh',
          position: 'fixed',
          left: 0,
          top: 0,
          bottom: 0,
          boxShadow: '2px 0 8px rgba(0, 0, 0, 0.15)',
          zIndex: 1000,
          overflow: 'hidden'
        }}
      >
        <div style={{ display: 'flex', flexDirection: 'column', height: '100%' }}>
          {/* Logo Area */}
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
            cursor: 'pointer',
            flexShrink: 0
          }}
            onClick={() => navigate('/')}
          >
            {collapsed ? '体育' : '体育教学辅助系统'}
          </div>

          {/* Menu Area - Scrollable */}
          <div style={{
            flex: 1,
            overflowY: 'auto',
            overflowX: 'hidden',
            minHeight: 0,
            paddingBottom: 24,
          }} className="sider-menu-container">
            <style>
              {`
                .sider-menu-container::-webkit-scrollbar {
                  width: 4px;
                  display: block !important;
                }
                .sider-menu-container::-webkit-scrollbar-thumb {
                  background: rgba(255, 255, 255, 0.2);
                  border-radius: 10px;
                }
              `}
            </style>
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
          </div>

          {/* Signature Area - Fixed at bottom of flex container */}
          <div style={{
            paddingBottom: 24,
            paddingTop: 12,
            textAlign: 'center',
            opacity: 0.3,
            userSelect: 'none',
            pointerEvents: 'none',
            background: 'transparent',
            transition: 'all 0.3s ease',
            flexShrink: 0,
            borderTop: '1px solid rgba(255, 255, 255, 0.05)'
          }}>
            <div style={{
              fontSize: collapsed ? 16 : 20,
              color: '#fff',
              fontFamily: '"STKaiti", "KaiTi", serif',
              letterSpacing: collapsed ? 0 : 8,
              textIndent: collapsed ? 0 : 8
            }}>
              {collapsed ? '集' : '集古'}
            </div>
            {!collapsed && (
              <div style={{ fontSize: 10, color: '#fff', marginTop: 4, letterSpacing: 1 }}>
                DESIGNED BY JIGU
              </div>
            )}
          </div>
        </div>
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
            minHeight: 'calc(100vh - 64px)',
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

export default MainLayoutV2