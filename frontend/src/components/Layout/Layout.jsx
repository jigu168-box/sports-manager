import { useState } from 'react'
import { Layout as AntLayout, Menu, Avatar, Dropdown, Button, theme } from 'antd'
import { useNavigate, useLocation } from 'react-router-dom'
import { useSelector, useDispatch } from 'react-redux'
import { logout } from '../../store/authSlice'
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
  CalendarOutlined
} from '@ant-design/icons'

const { Header, Sider, Content } = AntLayout

const Layout = ({ children }) => {
  const [collapsed, setCollapsed] = useState(false)
  const navigate = useNavigate()
  const location = useLocation()
  const dispatch = useDispatch()
  const { user } = useSelector(state => state.auth)
  const {
    token: { colorBgContainer, borderRadiusLG },
  } = theme.useToken()

  // 菜单项配置
  const menuItems = [
    {
      key: '/',
      icon: <DashboardOutlined />,
      label: '仪表盘',
    },
    {
      key: '/students',
      icon: <UserOutlined />,
      label: '学生管理',
    },
    {
      key: '/classes',
      icon: <TeamOutlined />,
      label: '班级管理',
    },
    {
      key: '/users',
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
    {
      key: '/school-year',
      icon: <CalendarOutlined />,
      label: '学年管理',
    },
  ]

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
    navigate('/login')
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
          border: '1px solid rgba(255, 255, 255, 0.1)'
        }}>
          {collapsed ? '体育' : '体育教学辅助系统'}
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
            minHeight: 'calc(100vh - 112px)', // 64px header + 48px margins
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

export default Layout