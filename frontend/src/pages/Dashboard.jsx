import { useEffect } from 'react'
import { Card, Row, Col, Statistic, Typography, Space } from 'antd'
import { UserOutlined, TeamOutlined, BookOutlined, TrophyOutlined, HeartOutlined } from '@ant-design/icons'
import { useSelector, useDispatch } from 'react-redux'
import { useNavigate } from 'react-router-dom'
import { fetchStudents, fetchClasses, fetchUsers } from '../store/dataSlice'

const { Title, Paragraph } = Typography

const Dashboard = () => {
  const navigate = useNavigate()
  const dispatch = useDispatch()
  const { user } = useSelector(state => state.auth)
  const { students, classes, users } = useSelector(state => state.data)

  useEffect(() => {
    // 加载统计数据
    dispatch(fetchStudents({ page: 1, page_size: 1 }))
    dispatch(fetchClasses())
    if (user?.role === 'admin') {
      dispatch(fetchUsers({ page: 1, page_size: 1 }))
    }
  }, [dispatch, user])

  const quickActions = [
    {
      title: '学生管理',
      description: '管理学生信息、档案和班级分配',
      icon: <UserOutlined style={{ fontSize: 24, color: '#1890ff' }} />,
      path: '/students'
    },
    {
      title: '班级管理',
      description: '管理班级信息和学生分组',
      icon: <TeamOutlined style={{ fontSize: 24, color: '#52c41a' }} />,
      path: '/classes'
    },
    {
      title: '体测系统',
      description: '管理学生体质健康测试数据',
      icon: <HeartOutlined style={{ fontSize: 24, color: '#f5222d' }} />,
      path: '/physical-test'
    },
    {
      title: '运动会系统',
      description: '组织和管理运动会活动',
      icon: <TrophyOutlined style={{ fontSize: 24, color: '#faad14' }} />,
      path: '/sports-meet'
    }
  ]

  return (
    <div className="page-container fade-in-up">
      <div className="page-header">
        <h1 className="page-title">仪表盘</h1>
        <p className="page-description">
          欢迎使用体育教学辅助系统，{user?.real_name || user?.username}！
        </p>
      </div>

      <div className="page-content">
        {/* 统计卡片 */}
        <Row gutter={[24, 24]} style={{ marginBottom: 32 }}>
          <Col xs={24} sm={12} lg={6}>
            <div className="stat-card">
              <Statistic
                title="学生总数"
                value={students.total || 0}
                prefix={<UserOutlined />}
                styles={{
                  value: { color: '#1890ff', fontSize: 32, fontWeight: 700 }
                }}
              />
            </div>
          </Col>
          <Col xs={24} sm={12} lg={6}>
            <div className="stat-card">
              <Statistic
                title="班级总数"
                value={classes.total || classes.items?.length || 0}
                prefix={<TeamOutlined />}
                styles={{
                  value: { color: '#52c41a', fontSize: 32, fontWeight: 700 }
                }}
              />
            </div>
          </Col>
          {user?.role === 'admin' && (
            <Col xs={24} sm={12} lg={6}>
              <div className="stat-card">
                <Statistic
                  title="用户总数"
                  value={users.total || 0}
                  prefix={<BookOutlined />}
                  styles={{
                    value: { color: '#722ed1', fontSize: 32, fontWeight: 700 }
                  }}
                />
              </div>
            </Col>
          )}
          <Col xs={24} sm={12} lg={6}>
            <div className="stat-card">
              <Statistic
                title="系统活跃度"
                value={98.5}
                suffix="%"
                prefix={<TrophyOutlined />}
                styles={{
                  value: { color: '#faad14', fontSize: 32, fontWeight: 700 }
                }}
              />
            </div>
          </Col>
        </Row>

        {/* 快速操作 */}
        <Card title="快速操作" className="enhanced-card" style={{ marginBottom: 32 }}>
          <Row gutter={[24, 24]}>
            {quickActions.map((action, index) => (
              <Col xs={24} sm={12} lg={6} key={index}>
                <Card
                  className="quick-action-card"
                  onClick={() => navigate(action.path)}
                  bodyStyle={{ padding: 32, textAlign: 'center' }}
                >
                  <div className="quick-action-icon">
                    {action.icon}
                  </div>
                  <h3 style={{ margin: '0 0 8px 0', fontSize: 16, fontWeight: 600 }}>
                    {action.title}
                  </h3>
                  <p style={{ margin: 0, fontSize: 14, color: '#8c8c8c', lineHeight: 1.4 }}>
                    {action.description}
                  </p>
                </Card>
              </Col>
            ))}
          </Row>
        </Card>

        {/* 最近活动和系统通知 */}
        <Row gutter={[24, 24]}>
          <Col xs={24} lg={12}>
            <Card title="最近活动" className="enhanced-card">
              <div style={{ padding: '8px 0' }}>
                <div style={{ padding: '12px 0', borderBottom: '1px solid #f0f0f0' }}>
                  <span style={{ color: '#52c41a', marginRight: 8 }}>•</span>
                  新增学生档案 3 份
                </div>
                <div style={{ padding: '12px 0', borderBottom: '1px solid #f0f0f0' }}>
                  <span style={{ color: '#1890ff', marginRight: 8 }}>•</span>
                  更新班级信息 2 个
                </div>
                <div style={{ padding: '12px 0', borderBottom: '1px solid #f0f0f0' }}>
                  <span style={{ color: '#faad14', marginRight: 8 }}>•</span>
                  完成体测数据录入 15 人
                </div>
                <div style={{ padding: '12px 0' }}>
                  <span style={{ color: '#f5222d', marginRight: 8 }}>•</span>
                  运动会报名开始
                </div>
              </div>
            </Card>
          </Col>
          <Col xs={24} lg={12}>
            <Card title="系统通知" className="enhanced-card">
              <div style={{ padding: '8px 0' }}>
                <div style={{ padding: '12px 0', borderBottom: '1px solid #f0f0f0' }}>
                  <span style={{ color: '#faad14', marginRight: 8 }}>•</span>
                  系统将于本周末进行维护
                </div>
                <div style={{ padding: '12px 0', borderBottom: '1px solid #f0f0f0' }}>
                  <span style={{ color: '#52c41a', marginRight: 8 }}>•</span>
                  新功能：体测数据分析已上线
                </div>
                <div style={{ padding: '12px 0', borderBottom: '1px solid #f0f0f0' }}>
                  <span style={{ color: '#1890ff', marginRight: 8 }}>•</span>
                  请及时更新学生健康信息
                </div>
                <div style={{ padding: '12px 0' }}>
                  <span style={{ color: '#722ed1', marginRight: 8 }}>•</span>
                  运动会编排功能优化完成
                </div>
              </div>
            </Card>
          </Col>
        </Row>
      </div>
    </div>
  )
}

export default Dashboard