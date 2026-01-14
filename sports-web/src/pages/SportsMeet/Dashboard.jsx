import React from 'react'
import { Card, Row, Col, Statistic, Progress, Tag, Flex, Typography } from 'antd'
import { TrophyOutlined, TeamOutlined, CalendarOutlined, CheckCircleOutlined } from '@ant-design/icons'
import { useSelector } from 'react-redux'

const { Text } = Typography

const SportsMeetDashboard = () => {
  const { sportsMeets = { items: [] }, events = { items: [] }, registrations = { items: [] }, schedules = { items: [] } } = useSelector(state => state.sportsMeet || {})
  
  const totalSportsMeets = (sportsMeets?.items || []).length
  const totalEvents = events?.items?.length || 0
  const totalRegistrations = registrations?.items?.length || 0
  const totalSchedules = (schedules?.items || []).length
  const recentSportsMeets = (sportsMeets?.items || []).slice(0, 5)
  const approvedRegistrations = (registrations?.items || []).filter(r => r.status === '已通过').length
  const pendingRegistrations = (registrations?.items || []).filter(r => r.status === '待审核').length
  
  return (
    <div style={{ display: 'flex', flexDirection: 'column', height: '100%', padding: '16px', overflow: 'auto' }}>
      <div style={{ marginBottom: '16px' }}>
        <h1 style={{ margin: 0, fontSize: '20px', fontWeight: 'bold' }}>
          <TrophyOutlined style={{ marginRight: '8px' }} />运动会系统概览
        </h1>
      </div>
      
      {/* 统计卡片 */}
      <Row gutter={16} style={{ marginBottom: '16px' }}>
        <Col xs={12} sm={6}>
          <Card size="small"><Statistic title="运动会总数" value={totalSportsMeets} prefix={<TrophyOutlined />} valueStyle={{ color: '#52c41a' }} /></Card>
        </Col>
        <Col xs={12} sm={6}>
          <Card size="small"><Statistic title="比赛项目" value={totalEvents} prefix={<CalendarOutlined />} valueStyle={{ color: '#1890ff' }} /></Card>
        </Col>
        <Col xs={12} sm={6}>
          <Card size="small"><Statistic title="报名人次" value={totalRegistrations} prefix={<TeamOutlined />} valueStyle={{ color: '#722ed1' }} /></Card>
        </Col>
        <Col xs={12} sm={6}>
          <Card size="small"><Statistic title="已安排赛程" value={totalSchedules} prefix={<CheckCircleOutlined />} valueStyle={{ color: '#eb2f96' }} /></Card>
        </Col>
      </Row>
      
      <Row gutter={16} style={{ flex: 1 }}>
        {/* 报名审核进度 */}
        <Col xs={24} md={12}>
          <Card size="small" title="报名审核进度" style={{ height: '100%' }}>
            <div style={{ marginBottom: 12 }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 4 }}>
                <span>已通过</span><span>{approvedRegistrations}/{totalRegistrations}</span>
              </div>
              <Progress percent={totalRegistrations > 0 ? Math.round((approvedRegistrations / totalRegistrations) * 100) : 0} strokeColor="#52c41a" size="small" />
            </div>
            <div>
              <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 4 }}>
                <span>待审核</span><span>{pendingRegistrations}</span>
              </div>
              <Progress percent={totalRegistrations > 0 ? Math.round((pendingRegistrations / totalRegistrations) * 100) : 0} strokeColor="#faad14" size="small" />
            </div>
          </Card>
        </Col>
        
        {/* 最近运动会 */}
        <Col xs={24} md={12}>
          <Card size="small" title="最近运动会" style={{ height: '100%' }}>
            <Flex vertical gap="small">
              {recentSportsMeets.map(item => (
                <div key={item.id} style={{ padding: '8px 0', borderBottom: '1px solid #f0f0f0' }}>
                  <Text strong>{item.name}</Text>
                  <div style={{ marginTop: 4 }}>
                    <Text type="secondary" style={{ marginRight: 8 }}>{item.startDate} - {item.endDate}</Text>
                    <Tag color={item.status === '已结束' ? 'default' : item.status === '进行中' ? 'green' : item.status === '报名中' ? 'blue' : 'orange'}>{item.status}</Tag>
                  </div>
                </div>
              ))}
              {recentSportsMeets.length === 0 && <Text type="secondary">暂无运动会数据</Text>}
            </Flex>
          </Card>
        </Col>
      </Row>
    </div>
  )
}

export default SportsMeetDashboard
