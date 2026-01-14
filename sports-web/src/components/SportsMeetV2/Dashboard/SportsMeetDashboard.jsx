import React, { useEffect } from 'react'
import { Card, Row, Col, Statistic, Typography, Progress, Tag, Spin, Flex } from 'antd'
import { TrophyOutlined, TeamOutlined, CalendarOutlined, CheckCircleOutlined } from '@ant-design/icons'
import { useSelector, useDispatch } from 'react-redux'
import { fetchSportsMeets, fetchRegistrations } from '../../../store/sportsMeetSlice'

const { Title, Text } = Typography

const SportsMeetDashboard = () => {
  const dispatch = useDispatch()
  const { sportsMeets = { items: [] }, events = { items: [] }, registrations = { items: [] }, schedules = { items: [] }, loading } = useSelector(state => state.sportsMeet || {})
  
  useEffect(() => {
    dispatch(fetchSportsMeets())
    dispatch(fetchRegistrations())
;  }, [dispatch]);
  
  // 统计数据
  const totalSportsMeets = sportsMeets?.items?.length || 0
  const totalEvents = events?.items?.length || 0
  const totalRegistrations = registrations.total || 0
  const totalSchedules = schedules?.items?.length || 0
  
  // 最近的运动会
  const recentSportsMeets = sportsMeets?.items?.slice(0, 5) || []
  
  // 报名状态统计
  const approvedRegistrations = registrations?.items?.filter(reg => reg.status === 'approved').length || 0
  const pendingRegistrations = registrations?.items?.filter(reg => reg.status === 'pending').length || 0
  
  if (loading) {
    return (
      <div style={{ textAlign: 'center', padding: '50px' }}>
        <Spin size="large" data-testid="loading-spinner" />
      </div>
    )
  }
  
  return (
    <div>
      <Title level={2}>运动会系统概览 V2</Title>
      
      {/* 统计卡片 */}
      <Row gutter={[16, 16]} style={{ marginBottom: 24 }}>
        <Col xs={24} sm={12} md={6}>
          <Card>
            <Statistic
              title="运动会总数"
              value={totalSportsMeets}
              prefix={<TrophyOutlined />}
              styles={{ content: { color: "#3f8600" } }}
            />
          </Card>
        </Col>
        <Col xs={24} sm={12} md={6}>
          <Card>
            <Statistic
              title="比赛项目"
              value={totalEvents}
              prefix={<CalendarOutlined />}
              styles={{ content: { color: "#1890ff" } }}
            />
          </Card>
        </Col>
        <Col xs={24} sm={12} md={6}>
          <Card>
            <Statistic
              title="报名人次"
              value={totalRegistrations}
              prefix={<TeamOutlined />}
              styles={{ content: { color: "#722ed1" } }}
            />
          </Card>
        </Col>
        <Col xs={24} sm={12} md={6}>
          <Card>
            <Statistic
              title="已安排赛程"
              value={totalSchedules}
              prefix={<CheckCircleOutlined />}
              styles={{ content: { color: "#eb2f96" } }}
            />
          </Card>
        </Col>
      </Row>
      
      <Row gutter={[16, 16]}>
        {/* 报名审核进度 */}
        <Col xs={24} md={12}>
          <Card title="报名审核进度" variant="borderless">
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
          <Card title="最近运动会" variant="borderless">
            <Flex vertical gap="middle">
              {recentSportsMeets.map(item => (
                <div key={item.id} style={{ padding: '8px 0', borderBottom: '1px solid #f0f0f0' }}>
                  <Text strong>{item.name}</Text>
                  <div style={{ marginTop: 4 }}>
                    <Text type="secondary">日期: {item.startDate} - {item.endDate}</Text>
                  </div>
                  <div style={{ marginTop: 4 }}>
                    <Tag color={
                      item.status === 'finished' ? 'default' :
                      item.status === 'ongoing' ? 'green' :
                      item.status === 'registration' ? 'blue' : 'orange'
                    }>
                      {item.status === 'finished' ? '已结束' :
                       item.status === 'ongoing' ? '进行中' :
                       item.status === 'registration' ? '报名中' : '筹备中'}
                    </Tag>
                    <span style={{ marginLeft: 8, color: '#666' }}>
                      {item.venue}
                    </span>
                  </div>
                </div>
              ))}
              {recentSportsMeets.length === 0 && (
                <Text type="secondary">暂无运动会数据</Text>
              )}
            </Flex>
          </Card>
        </Col>
      </Row>
    </div>
  )
}

;export default SportsMeetDashboard