import React from 'react'
import { Card, Row, Col, Statistic, Progress, Tag, Flex, Typography } from 'antd'
import { ExperimentOutlined, UserOutlined, CheckCircleOutlined, BarChartOutlined, HeartOutlined } from '@ant-design/icons'
import { useSelector } from 'react-redux'

const { Text } = Typography

const PhysicalTestDashboard = () => {
  const { testRecords, testItems, statistics } = useSelector(state => state.physicalTest)
  const { students } = useSelector(state => state.data)
  
  const totalStudents = students.items?.length || 0
  const totalTestRecords = testRecords.items?.length || 0
  const totalTestItems = testItems.items?.length || 0
  const approvedRecords = (testRecords.items || []).filter(r => r.isApproved).length
  const testCompletionRate = totalStudents > 0 ? Math.round((totalTestRecords / totalStudents) * 100) : 0
  const approvalRate = totalTestRecords > 0 ? Math.round((approvedRecords / totalTestRecords) * 100) : 0
  const recentTestRecords = (testRecords.items || []).slice(0, 5)
  
  return (
    <div style={{ display: 'flex', flexDirection: 'column', height: '100%', padding: '16px', overflow: 'auto' }}>
      <div style={{ marginBottom: '16px' }}>
        <h1 style={{ margin: 0, fontSize: '20px', fontWeight: 'bold' }}>
          <HeartOutlined style={{ marginRight: '8px' }} />体测系统概览
        </h1>
      </div>
      
      {/* 统计卡片 */}
      <Row gutter={16} style={{ marginBottom: '16px' }}>
        <Col xs={12} sm={6}>
          <Card size="small"><Statistic title="学生总数" value={totalStudents} prefix={<UserOutlined />} /></Card>
        </Col>
        <Col xs={12} sm={6}>
          <Card size="small"><Statistic title="测试项目" value={totalTestItems} prefix={<ExperimentOutlined />} valueStyle={{ color: '#1890ff' }} /></Card>
        </Col>
        <Col xs={12} sm={6}>
          <Card size="small"><Statistic title="测试记录" value={totalTestRecords} prefix={<BarChartOutlined />} valueStyle={{ color: '#722ed1' }} /></Card>
        </Col>
        <Col xs={12} sm={6}>
          <Card size="small"><Statistic title="已审核" value={approvedRecords} prefix={<CheckCircleOutlined />} valueStyle={{ color: '#52c41a' }} /></Card>
        </Col>
      </Row>
      
      <Row gutter={16} style={{ marginBottom: '16px' }}>
        {/* 测试进度 */}
        <Col xs={24} md={12}>
          <Card size="small" title="测试进度">
            <div style={{ marginBottom: 12 }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 4 }}>
                <span>测试完成率</span><span>{testCompletionRate}%</span>
              </div>
              <Progress percent={testCompletionRate} strokeColor="#52c41a" size="small" />
            </div>
            <div>
              <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 4 }}>
                <span>审核通过率</span><span>{approvalRate}%</span>
              </div>
              <Progress percent={approvalRate} strokeColor="#1890ff" size="small" />
            </div>
          </Card>
        </Col>
        
        {/* 成绩等级分布 */}
        <Col xs={24} md={12}>
          <Card size="small" title="成绩等级分布">
            <Row gutter={16}>
              <Col span={12}><Statistic title="优秀率" value={statistics.summary?.excellentRate || 0} suffix="%" valueStyle={{ color: '#52c41a', fontSize: '20px' }} /></Col>
              <Col span={12}><Statistic title="良好率" value={statistics.summary?.goodRate || 0} suffix="%" valueStyle={{ color: '#1890ff', fontSize: '20px' }} /></Col>
            </Row>
            <Row gutter={16} style={{ marginTop: 12 }}>
              <Col span={12}><Statistic title="及格率" value={statistics.summary?.passRate || 0} suffix="%" valueStyle={{ color: '#faad14', fontSize: '20px' }} /></Col>
              <Col span={12}><Statistic title="不及格率" value={statistics.summary?.failRate || 0} suffix="%" valueStyle={{ color: '#ff4d4f', fontSize: '20px' }} /></Col>
            </Row>
          </Card>
        </Col>
      </Row>
      
      {/* 最近测试记录 */}
      <Card size="small" title="最近测试记录" style={{ flex: 1 }}>
        <Flex vertical gap="small">
          {recentTestRecords.map(item => (
            <div key={item.id} style={{ padding: '8px 0', borderBottom: '1px solid #f0f0f0' }}>
              <Text strong>{item.studentName} - {item.grade} {item.className}</Text>
              <div style={{ marginTop: 4 }}>
                <Text type="secondary" style={{ marginRight: 12 }}>测试日期: {item.testDate}</Text>
                <span>总分: {item.totalScore} </span>
                <Tag color={item.gradeLevel === '优秀' ? 'green' : item.gradeLevel === '良好' ? 'blue' : item.gradeLevel === '及格' ? 'orange' : 'red'}>{item.gradeLevel}</Tag>
                {item.isApproved && <Tag color="green">已审核</Tag>}
              </div>
            </div>
          ))}
          {recentTestRecords.length === 0 && <Text type="secondary">暂无测试记录</Text>}
        </Flex>
      </Card>
    </div>
  )
}

export default PhysicalTestDashboard
