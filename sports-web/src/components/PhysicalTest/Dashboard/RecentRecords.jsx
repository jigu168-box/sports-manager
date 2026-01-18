import React from 'react'
import { Card, Tag, Avatar, Spin, Flex, Typography } from 'antd'
import { UserOutlined } from '@ant-design/icons'

const { Text } = Typography

const RecentRecords = ({ records, loading }) => {
  const getGradeLevelColor = (level) => {
    switch (level) {
      case '优秀': return 'green'
      case '良好': return 'blue'
      case '及格': return 'orange'
      case '不及格': return 'red'
      default: return 'default'
    }
  }

  const getGenderText = (gender) => {
    return gender === 'male' ? '男' : '女'
  }

  return (
    <Card title="最近测试记录" variant="borderless">
      {loading ? (
        <div style={{ textAlign: 'center', padding: '20px' }}>
          <Spin />
        </div>
      ) : (
        <Flex vertical gap="middle">
          {records.map(item => (
            <div key={item.id} style={{ padding: '12px 0', borderBottom: '1px solid #f0f0f0', display: 'flex', alignItems: 'flex-start', gap: '12px' }}>
              <Avatar icon={<UserOutlined />} />
              <div style={{ flex: 1 }}>
                <div>
                  <Text strong>{item.studentName}</Text>
                  <Tag color="blue" style={{ marginLeft: 8 }}>
                    {getGenderText(item.gender)}
                  </Tag>
                </div>
                <div style={{ marginTop: 4, marginBottom: 4 }}>
                  <Text type="secondary">班级：</Text>
                  {item.grade} {item.className}
                </div>
                <div style={{ marginBottom: 4 }}>
                  <Text type="secondary">测试日期：</Text>
                  {item.testDate}
                </div>
                <div>
                  <Text type="secondary">总分：</Text>
                  <span style={{ fontWeight: 'bold', marginRight: 8 }}>
                    {item.totalScore}
                  </span>
                  <Tag color={getGradeLevelColor(item.gradeLevel)}>
                    {item.gradeLevel}
                  </Tag>
                  {item.isApproved && (
                    <Tag color="green">已审核</Tag>
                  )}
                  {!item.isApproved && (
                    <Tag color="orange">待审核</Tag>
                  )}
                </div>
              </div>
            </div>
          ))}
          {records.length === 0 && (
            <Text type="secondary">暂无测试记录</Text>
          )}
        </Flex>
      )}
    </Card>
  )
}

export default RecentRecords