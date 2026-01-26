import React, { useEffect } from 'react'
import { useDispatch, useSelector } from 'react-redux'
import { Card, Row, Col, Statistic, Button, Spin } from 'antd'
import { UserOutlined, TeamOutlined, TrophyOutlined, ReloadOutlined, DashboardOutlined, HeartOutlined } from '@ant-design/icons'
import { useNavigate } from 'react-router-dom'
import { fetchStudents, fetchClasses } from '../store/dataSlice'
import { fetchSportsMeets, fetchScheduleCalendar } from '../store/sportsMeetSlice'
import { useAcademicYear } from '../contexts'
import ClassMatchDashboard from '../components/SportsMeet/Dashboard/ClassMatchDashboard'

const Dashboard = () => {
  const dispatch = useDispatch()
  const navigate = useNavigate()
  const auth = useSelector(state => state.auth)
  const data = useSelector(state => state.data)
  const sportsMeet = useSelector(state => state.sportsMeet)
  const { currentYear } = useAcademicYear()

  // 获取数据
  const fetchData = async () => {
    try {
      await Promise.all([
        await Promise.all([
          dispatch(fetchStudents({ page: 1, page_size: 1, academic_year: currentYear })),
          dispatch(fetchClasses({ page: 1, page_size: 10, academic_year: currentYear })),
          dispatch(fetchSportsMeets({ page: 1, page_size: 5 }))
        ])
      ])
    } catch (error) {
      console.error('数据获取失败:', error)
    }
  }

  useEffect(() => {
    fetchData()
  }, [currentYear])

  const stats = {
    totalStudents: data.students?.total || 0,
    totalClasses: data.classes?.total || 0,
    loading: data.students?.loading || data.classes?.loading
  }

  // 获取当前活跃运动会 ID
  const currentMeetId = sportsMeet.sportsMeets.items.find(m => m.status === 'ongoing' || m.status === 'registration')?.id
    || sportsMeet.sportsMeets.items[0]?.id

  // 当获取到运动会后，自动获取其日历数据
  useEffect(() => {
    if (currentMeetId) {
      dispatch(fetchScheduleCalendar({ meetId: currentMeetId }))
    }
  }, [currentMeetId])

  const quickLinks = [
    { title: '学生管理', icon: <UserOutlined />, path: '/students', color: '#1890ff', desc: '管理学生信息' },
    { title: '班级管理', icon: <TeamOutlined />, path: '/classes', color: '#52c41a', desc: '管理班级信息' },
    { title: '体测系统', icon: <HeartOutlined />, path: '/physical-test', color: '#fa8c16', desc: '体质健康测试' },
    { title: '运动会', icon: <TrophyOutlined />, path: '/sports-meet', color: '#eb2f96', desc: '运动会管理' }
  ]

  return (
    <div style={{ display: 'flex', flexDirection: 'column', height: '100%', padding: '16px', overflow: 'auto' }}>
      {/* 页面标题 */}
      <div style={{ marginBottom: '16px', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <div>
          <h1 style={{ margin: 0, fontSize: '20px', fontWeight: 'bold' }}>
            <DashboardOutlined style={{ marginRight: '8px' }} />系统仪表板
          </h1>
          <p style={{ margin: '4px 0 0 0', color: '#666', fontSize: '14px' }}>
            欢迎回来，{auth.user?.real_name || auth.user?.username || '用户'}！
          </p>
        </div>
        <Button icon={<ReloadOutlined />} onClick={fetchData} loading={stats.loading}>刷新</Button>
      </div>

      {/* 统计卡片 */}
      <Spin spinning={stats.loading}>
        <Row gutter={16} style={{ marginBottom: '16px' }}>
          <Col xs={12} sm={6}>
            <Card size="small">
              <Statistic title="学生总数" value={stats.totalStudents} prefix={<UserOutlined />} valueStyle={{ color: '#1890ff' }} />
            </Card>
          </Col>
          <Col xs={12} sm={6}>
            <Card size="small">
              <Statistic title="班级总数" value={stats.totalClasses} prefix={<TeamOutlined />} valueStyle={{ color: '#52c41a' }} />
            </Card>
          </Col>
          <Col xs={12} sm={6}>
            <Card size="small">
              <Statistic title="体测项目" value={12} prefix={<HeartOutlined />} valueStyle={{ color: '#fa8c16' }} />
            </Card>
          </Col>
          <Col xs={12} sm={6}>
            <Card size="small">
              <Statistic title="系统用户" value={1} prefix={<UserOutlined />} valueStyle={{ color: '#eb2f96' }} />
            </Card>
          </Col>
        </Row>
      </Spin>

      {/* 班级赛进度统计 - 独立模块 */}
      <ClassMatchDashboard />

      {/* 快捷入口 */}
      <Row gutter={16}>
        {quickLinks.map(link => (
          <Col xs={12} sm={6} key={link.path}>
            <Card
              size="small"
              hoverable
              onClick={() => navigate(link.path)}
              style={{ textAlign: 'center', cursor: 'pointer' }}
            >
              <div style={{ fontSize: '28px', color: link.color, marginBottom: '8px' }}>{link.icon}</div>
              <div style={{ fontWeight: 'bold' }}>{link.title}</div>
              <div style={{ fontSize: '12px', color: '#999' }}>{link.desc}</div>
            </Card>
          </Col>
        ))}
      </Row>
    </div>
  )
}

export default Dashboard
