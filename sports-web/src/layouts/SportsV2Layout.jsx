import React, { useState, useEffect } from 'react'
import { Layout, Menu, Breadcrumb, Avatar, Dropdown, Space, Badge, Button, message } from 'antd'
import { 
  UserOutlined, 
  LogoutOutlined, 
  SettingOutlined,
  BellOutlined,
  MenuFoldOutlined,
  MenuUnfoldOutlined,
  TrophyOutlined,
  ExperimentOutlined,
  DashboardOutlined
} from '@ant-design/icons'
import { useNavigate, useLocation, Outlet } from 'react-router-dom'
import { useSelector, useDispatch } from 'react-redux'
import { sportsMenuItems, filterMenuByPermissions } from '../routes/sportsRoutes'

const { Header, Sider, Content } = Layout

const SportsLayout = () => {
  const navigate = useNavigate()
  const location = useLocation()
  const dispatch = useDispatch()
  
  const [collapsed, setCollapsed] = useState(false)
  const [selectedKeys, setSelectedKeys] = useState([])
  const [openKeys, setOpenKeys] = useState([])
  
  // 从认证状态获取用户信息
  const { user, isAuthenticated } = useSelector(state => state.auth || {})
  
  useEffect(() => {
    // 根据当前路径设置选中的菜单项
    const path = location.pathname
    const pathSegments = path.split('/').filter(Boolean)
    
    if (pathSegments.length >= 2) {
      const menuKey = pathSegments.slice(0, -1).join('-') + '-' + pathSegments[pathSegments.length - 1]
      setSelectedKeys([menuKey])
      
      // 设置展开的菜单
      if (pathSegments.includes('physical-test')) {
        setOpenKeys(['sports-v2', 'physical-test-v2'])
      } else if (pathSegments.includes('sports-meet')) {
        setOpenKeys(['sports-v2', 'sports-meet-v2'])
      } else {
        setOpenKeys(['sports-v2'])
      }
    }
  }, [location.pathname])

  // 检查认证状态
  useEffect(() => {
    if (!isAuthenticated) {
      navigate('/login-v2')
    }
  }, [isAuthenticated, navigate])

  const handleMenuClick = ({ key, keyPath }) => {
    const menuItem = findMenuItemByKey(sportsMenuItems, key)
    if (menuItem && menuItem.path) {
      navigate(menuItem.path)
    }
  }

  const findMenuItemByKey = (items, key) => {
    for (const item of items) {
      if (item.key === key) {
        return item
      }
      if (item.children) {
        const found = findMenuItemByKey(item.children, key)
        if (found) return found
      }
    }
    return null
  }

  const handleLogout = () => {
    // 清除V2认证信息
    localStorage.removeItem('v2_token')
    localStorage.removeItem('v2_user_info')
    localStorage.removeItem('v2_user_permissions')
    
    // 重定向到登录页
    navigate('/login-v2')
    message.success('退出成功')
  }

  const userMenuItems = [
    {
      key: 'profile',
      icon: <UserOutlined />,
      label: '个人资料',
      onClick: () => navigate('/profile-v2')
    },
    {
      key: 'settings',
      icon: <SettingOutlined />,
      label: '系统设置',
      onClick: () => navigate('/settings-v2')
    },
    {
      type: 'divider'
    },
    {
      key: 'logout',
      icon: <LogoutOutlined />,
      label: '退出登录',
      onClick: handleLogout
    }
  ]

  // 根据权限过滤菜单
  const filteredMenuItems = filterMenuByPermissions(sportsMenuItems)

  // 生成面包屑
  const generateBreadcrumb = () => {
    const path = location.pathname
    const breadcrumbItems = []
    
    if (path.includes('/sports-v2')) {
      breadcrumbItems.push({ title: '体育系统V2' })
      
      if (path.includes('/physical-test')) {
        breadcrumbItems.push({ title: '体测系统' })
        
        if (path.includes('/dashboard')) {
          breadcrumbItems.push({ title: '概览' })
        } else if (path.includes('/items')) {
          breadcrumbItems.push({ title: '项目管理' })
        } else if (path.includes('/records')) {
          breadcrumbItems.push({ title: '记录管理' })
        } else if (path.includes('/statistics')) {
          breadcrumbItems.push({ title: '统计分析' })
        } else if (path.includes('/export')) {
          breadcrumbItems.push({ title: '数据导出' })
        }
      } else if (path.includes('/sports-meet')) {
        breadcrumbItems.push({ title: '运动会系统' })
        
        if (path.includes('/dashboard')) {
          breadcrumbItems.push({ title: '概览' })
        } else if (path.includes('/meets')) {
          breadcrumbItems.push({ title: '运动会管理' })
        } else if (path.includes('/events')) {
          breadcrumbItems.push({ title: '项目管理' })
        } else if (path.includes('/registration')) {
          breadcrumbItems.push({ title: '报名管理' })
        } else if (path.includes('/results')) {
          breadcrumbItems.push({ title: '成绩管理' })
        }
      } else if (path === '/sports-v2/dashboard') {
        breadcrumbItems.push({ title: '系统概览' })
      }
    }
    
    return breadcrumbItems
  }

  const renderMenuItems = (items) => {
    return items.map(item => {
      if (item.children) {
        return {
          key: item.key,
          label: item.label,
          icon: getMenuIcon(item.icon),
          children: renderMenuItems(item.children)
        }
      }
      
      return {
        key: item.key,
        label: item.label,
        icon: getMenuIcon(item.icon)
      }
    })
  }

  const getMenuIcon = (iconName) => {
    const iconMap = {
      TrophyOutlined: <TrophyOutlined />,
      ExperimentOutlined: <ExperimentOutlined />,
      DashboardOutlined: <DashboardOutlined />
    }
    return iconMap[iconName] || null
  }

  if (!isAuthenticated) {
    return null // 或者显示加载状态
  }

  return (
    <Layout style={{ minHeight: '100vh' }}>
      <Sider 
        trigger={null} 
        collapsible 
        collapsed={collapsed}
        width={250}
        style={{
          background: '#fff',
          boxShadow: '2px 0 6px rgba(0,21,41,.35)'
        }}
      >
        <div style={{ 
          height: 64, 
          display: 'flex', 
          alignItems: 'center', 
          justifyContent: 'center',
          borderBottom: '1px solid #f0f0f0'
        }}>
          <TrophyOutlined style={{ fontSize: 24, color: '#1890ff' }} />
          {!collapsed && (
            <span style={{ 
              marginLeft: 8, 
              fontSize: 16, 
              fontWeight: 'bold',
              color: '#1890ff'
            }}>
              体育系统V2
            </span>
          )}
        </div>
        
        <Menu
          mode="inline"
          selectedKeys={selectedKeys}
          openKeys={openKeys}
          onOpenChange={setOpenKeys}
          onClick={handleMenuClick}
          items={renderMenuItems(filteredMenuItems)}
          style={{ borderRight: 0, marginTop: 8 }}
        />
      </Sider>
      
      <Layout>
        <Header style={{ 
          padding: '0 16px', 
          background: '#fff', 
          display: 'flex', 
          alignItems: 'center',
          justifyContent: 'space-between',
          boxShadow: '0 1px 4px rgba(0,21,41,.08)'
        }}>
          <div style={{ display: 'flex', alignItems: 'center' }}>
            <Button
              type="text"
              icon={collapsed ? <MenuUnfoldOutlined /> : <MenuFoldOutlined />}
              onClick={() => setCollapsed(!collapsed)}
              style={{ fontSize: 16, width: 64, height: 64 }}
            />
            
            <Breadcrumb 
              items={generateBreadcrumb()}
              style={{ marginLeft: 16 }}
            />
          </div>
          
          <Space size="middle">
            <Badge count={0} size="small">
              <Button 
                type="text" 
                icon={<BellOutlined />} 
                style={{ fontSize: 16 }}
              />
            </Badge>
            
            <Dropdown
              menu={{ items: userMenuItems }}
              placement="bottomRight"
              arrow
            >
              <Space style={{ cursor: 'pointer' }}>
                <Avatar 
                  size="small" 
                  icon={<UserOutlined />}
                  src={user?.avatar}
                />
                <span>{user?.name || '用户'}</span>
              </Space>
            </Dropdown>
          </Space>
        </Header>
        
        <Content style={{ 
          margin: 16, 
          padding: 24, 
          background: '#fff',
          borderRadius: 8,
          minHeight: 'calc(100vh - 112px)'
        }}>
          <Outlet />
        </Content>
      </Layout>
    </Layout>
  )
}

export default SportsLayout