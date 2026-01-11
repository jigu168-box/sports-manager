import React from 'react'
import { Card, Row, Col, Statistic, Typography, Progress, List, Tag } from 'antd'
import { TrophyOutlined, TeamOutlined, CalendarOutlined, CheckCircleOutlined } from '@ant-design/icons'
import { useSelector } from 'react-redux'

const { Title } = Typography

const SportsMeetDashboard = () => {
  const { sportsMeets, events, registrations, schedules } = useSelector(state => state.sportsMeet)
  
  // 统计数据
  const totalSportsMeets = sportsMeets.length
  const totalEvents = events.length
  const totalRegistrations = registrations.length
  const totalSchedules = schedules.length
  
  // 最近的运动会
  const recentSportsMeets = sportsMeets.slice(0, 5)
  
  // 报名状态统计
  const approvedRegistrations = registrations.filter(reg => reg.status === '已通过').length
  const pendingRegistrations = registrations.filter(reg => reg.status === '待审核').length
  
  return (
    <div>
      <Title level={2}>运动会系统概览</Title>
      
      {/* 统计卡片 */}
      <Row gutter={[16, 16]} style={{ marginBottom: 24 }}>
        <Col xs={24} sm={12} md={6}>
          <Card>
            <Statistic
              title="运动会总数"
              value={totalSportsMeets}
              prefix={<TrophyOutlined />}
              valueStyle={{ color: '#3f8600' }}
            />
          </Card>
        </Col>
        <Col xs={24} sm={12} md={6}>
          <Card>
            <Statistic
              title="比赛项目"
              value={totalEvents}
              prefix={<CalendarOutlined />}
              valueStyle={{ color: '#1890ff' }}
            />
          </Card>
        </Col>
        <Col xs={24} sm={12} md={6}>
          <Card>
            <Statistic
              title="报名人次"
              value={totalRegistrations}
              prefix={<TeamOutlined />}
              valueStyle={{ color: '#722ed1' }}
            />
          </Card>
        </Col>
        <Col xs={24} sm={12} md={6}>
          <Card>
            <Statistic
              title="已安排赛程"
              value={totalSchedules}
              prefix={<CheckCircleOutlined />}
              valueStyle={{ color: '#eb2f96' }}
            />
          </Card>
        </Col>
      </Row>
      
      <Row gutter={[16, 16]}>
        {/* 报名审核进度 */}
        <Col xs={24} md={12}>
          <Card title="报名审核进度" bordered={false}>
            <div style={{ marginBottom: 16 }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 8 }}>
                <span>已通过</span>
                <span>{approvedRegistrations}/{totalRegistrations}</span>
              </div>
              <Progress 
                percent={totalRegistrations > 0 ? Math.round((approvedRegistrations / totalRegistrations) * 100) : 0}
                status="active"
                strokeColor="#52c41a"
              />
            </div>
            <div>
              <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 8 }}>
                <span>待审核</span>
                <span>{pendingRegistrations}</span>
              </div>
              <Progress 
                percent={totalRegistrations > 0 ? Math.round((pendingRegistrations / totalRegistrations) * 100) : 0}
                status="active"
                strokeColor="#faad14"
              />
            </div>
          </Card>
        </Col>
        
        {/* 最近运动会 */}
        <Col xs={24} md={12}>
          <Card title="最近运动会" bordered={false}>
            <List
              dataSource={recentSportsMeets}
              renderItem={item => (
                <List.Item>
                  <List.Item.Meta
                    title={item.name}
                    description={
                      <div>
                        <div>日期: {item.startDate} - {item.endDate}</div>
                        <Tag color={
                          item.status === '已结束' ? 'default' :
                          item.status === '进行中' ? 'green' :
                          item.status === '报名中' ? 'blue' : 'orange'
                        }>
                          {item.status}
                        </Tag>
                      </div>
                    }
                  />
                </List.Item>
              )}
            />
          </Card>
        </Col>
      </Row>
    </div>
  )
}

export default SportsMeetDashboard