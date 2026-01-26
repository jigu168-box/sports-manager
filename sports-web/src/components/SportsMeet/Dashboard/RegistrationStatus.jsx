import React from 'react'
import { Card, Tag, Avatar, Progress, Empty, Flex, Typography } from 'antd'
import { UserOutlined, TeamOutlined } from '@ant-design/icons'

const { Text } = Typography

const RegistrationStatus = ({ registrations, loading }) => {
  if (!registrations || (registrations?.items || []).length === 0) {
    return (
      <Card title="报名状态" loading={loading}>
        <Empty description="暂无报名数据" />
      </Card>
    )
  }

  const getStatusColor = (status) => {
    switch (status) {
      case 'approved': return 'green'
      case 'pending': return 'orange'
      case 'rejected': return 'red'
      default: return 'default'
    }
  }

  const getStatusText = (status) => {
    switch (status) {
      case 'approved': return '已通过'
      case 'pending': return '待审核'
      case 'rejected': return '已拒绝'
      default: return '未知'
    }
  }

  const getGenderText = (gender) => {
    return gender === 'male' ? '男' : '女'
  }

  // 计算各状态统计
  const statusStats = (registrations?.items || []).reduce((acc, reg) => {
    acc[reg.status] = (acc[reg.status] || 0) + 1
    return acc
  }, {})

  const total = (registrations?.items || []).length
  const approved = statusStats.approved || 0
  const pending = statusStats.pending || 0
  const rejected = statusStats.rejected || 0

  const displayItems = (registrations?.items || []).slice(0, 10)

  return (
    <Card 
      title="报名状态"
      extra={
        <div style={{ fontSize: '12px', color: '#666' }}>
          共 {total} 人报名
        </div>
      }
      loading={loading}
    >
      {/* 状态统计 */}
      <div style={{ marginBottom: 16 }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 8 }}>
          <span>审核进度</span>
          <span>{total > 0 ? Math.round((approved / total) * 100) : 0}%</span>
        </div>
        <Progress 
          percent={total > 0 ? Math.round((approved / total) * 100) : 0}
          status="active"
          strokeColor="#52c41a"
        />
        <div style={{ 
          display: 'flex', 
          justifyContent: 'space-between', 
          marginTop: 8,
          fontSize: '12px'
        }}>
          <span style={{ color: '#52c41a' }}>已通过: {approved}</span>
          <span style={{ color: '#faad14' }}>待审核: {pending}</span>
          <span style={{ color: '#ff4d4f' }}>已拒绝: {rejected}</span>
        </div>
      </div>

      {/* 报名列表 */}
      <Flex vertical gap="small">
        {displayItems.map(item => (
          <div key={item.id} style={{ padding: '8px 0', borderBottom: '1px solid #f0f0f0', display: 'flex', alignItems: 'flex-start', gap: '8px' }}>
            <Avatar icon={<UserOutlined />} size="small" />
            <div style={{ flex: 1 }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
                <Text strong style={{ fontSize: '13px' }}>{item.studentName}</Text>
                <Tag color="blue" size="small">
                  {getGenderText(item.gender)}
                </Tag>
                <Tag color={getStatusColor(item.status)} size="small">
                  {getStatusText(item.status)}
                </Tag>
              </div>
              <div style={{ fontSize: '12px', color: '#666', marginTop: 4 }}>
                <div>
                  <TeamOutlined style={{ marginRight: 4 }} />
                  {item.grade} {item.className}
                </div>
                <div style={{ marginTop: 2 }}>
                  项目: {item.eventName}
                </div>
                {item.athleteNumber && (
                  <div style={{ marginTop: 2 }}>
                    号码: {item.athleteNumber}
                  </div>
                )}
              </div>
            </div>
          </div>
        ))}
      </Flex>
      
      {(registrations?.items || []).length > 10 && (
        <div style={{ 
          textAlign: 'center', 
          marginTop: 8, 
          fontSize: '12px', 
          color: '#666' 
        }}>
          还有 {(registrations?.items || []).length - 10} 条记录...
        </div>
      )}
    </Card>
  )
}

export default RegistrationStatus