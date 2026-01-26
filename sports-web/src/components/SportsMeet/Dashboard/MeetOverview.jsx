import React from 'react'
import { Card, Row, Col, Statistic, Progress, Tag } from 'antd'
import { 
  TrophyOutlined, 
  TeamOutlined, 
  CalendarOutlined, 
  EnvironmentOutlined,
  ClockCircleOutlined,
  UserOutlined
} from '@ant-design/icons'

const MeetOverview = ({ meetData, loading }) => {
  const {
    name = '',
    description = '',
    startDate = '',
    endDate = '',
    status = '',
    venue = '',
    organizer = '',
    totalEvents = 0,
    totalRegistrations = 0,
    approvedRegistrations = 0,
    totalParticipants = 0,
    registrationProgress = 0
  } = meetData || {}

  const getStatusColor = (status) => {
    switch (status) {
      case 'planning': return 'orange'
      case 'registration': return 'blue'
      case 'ongoing': return 'green'
      case 'finished': return 'default'
      default: return 'default'
    }
  }

  const getStatusText = (status) => {
    switch (status) {
      case 'planning': return '筹备中'
      case 'registration': return '报名中'
      case 'ongoing': return '进行中'
      case 'finished': return '已结束'
      default: return '未知'
    }
  }

  return (
    <Card title="运动会概览" loading={loading}>
      {/* 基本信息 */}
      <Row gutter={[16, 16]} style={{ marginBottom: 24 }}>
        <Col span={24}>
          <div style={{ marginBottom: 16 }}>
            <h3 style={{ margin: 0, fontSize: '18px' }}>{name}</h3>
            <p style={{ margin: '8px 0', color: '#666' }}>{description}</p>
            <div style={{ display: 'flex', alignItems: 'center', gap: 16, flexWrap: 'wrap' }}>
              <Tag color={getStatusColor(status)} icon={<ClockCircleOutlined />}>
                {getStatusText(status)}
              </Tag>
              <span>
                <CalendarOutlined style={{ marginRight: 4 }} />
                {startDate} - {endDate}
              </span>
              <span>
                <EnvironmentOutlined style={{ marginRight: 4 }} />
                {venue}
              </span>
              <span>
                <UserOutlined style={{ marginRight: 4 }} />
                {organizer}
              </span>
            </div>
          </div>
        </Col>
      </Row>

      {/* 统计数据 */}
      <Row gutter={[16, 16]} style={{ marginBottom: 24 }}>
        <Col xs={12} sm={6}>
          <Statistic
            title="比赛项目"
            value={totalEvents}
            prefix={<CalendarOutlined />}
            styles={{ content: { color: "#1890ff" } }}
          />
        </Col>
        <Col xs={12} sm={6}>
          <Statistic
            title="报名人次"
            value={totalRegistrations}
            prefix={<TeamOutlined />}
            styles={{ content: { color: "#722ed1" } }}
          />
        </Col>
        <Col xs={12} sm={6}>
          <Statistic
            title="已审核"
            value={approvedRegistrations}
            prefix={<TrophyOutlined />}
            styles={{ content: { color: "#52c41a" } }}
          />
        </Col>
        <Col xs={12} sm={6}>
          <Statistic
            title="参赛人数"
            value={totalParticipants}
            prefix={<UserOutlined />}
            styles={{ content: { color: "#eb2f96" } }}
          />
        </Col>
      </Row>

      {/* 报名进度 */}
      <Row gutter={[16, 16]}>
        <Col span={24}>
          <div>
            <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 8 }}>
              <span>报名进度</span>
              <span>{registrationProgress}%</span>
            </div>
            <Progress 
              percent={registrationProgress}
              status="active"
              strokeColor={{
                '0%': '#108ee9',
                '100%': '#87d068',
              }}
            />
            <div style={{ 
              display: 'flex', 
              justifyContent: 'space-between', 
              marginTop: 8,
              fontSize: '12px',
              color: '#666'
            }}>
              <span>已报名: {totalRegistrations}</span>
              <span>已审核: {approvedRegistrations}</span>
            </div>
          </div>
        </Col>
      </Row>
    </Card>
  )
}

;export default MeetOverview