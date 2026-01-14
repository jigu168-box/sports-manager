import React, { useEffect } from 'react'
import { Card, Row, Col, Statistic, Typography, Progress, Tag, Spin, Flex } from 'antd'
import { ExperimentOutlined, UserOutlined, CheckCircleOutlined, BarChartOutlined } from '@ant-design/icons'
import { useSelector, useDispatch } from 'react-redux'
import { fetchPhysicalTestStatistics } from '../../../store/physicalTestSlice'

const { Title, Text } = Typography

const PhysicalTestDashboard = () => {
  const dispatch = useDispatch()
  const { 
    testRecords, 
    testItems, 
    statistics, 
    loading,
    statisticsLoading 
  } = useSelector(state => state.physicalTest)
  
  useEffect(() => {
    // 获取统计数据
    dispatch(fetchPhysicalTestStatistics())
  }, [dispatch])
  
  // 统计数据
  const totalStudents = statistics.summary.totalStudents || 0
  const totalTestRecords = testRecords.total || 0
  const totalTestItems = testItems.items?.length || 0
  const approvedRecords = statistics.summary.testedStudents || 0
  
  // 测试完成率
  const testCompletionRate = totalStudents > 0 ? 
    Math.round((statistics.summary.testedStudents / totalStudents) * 100) : 0
  
  // 审核通过率
  const approvalRate = totalTestRecords > 0 ? 
    Math.round((approvedRecords / totalTestRecords) * 100) : 0
  
  // 最近的测试记录
  const recentTestRecords = testRecords.items?.slice(0, 5) || []
  
  if (statisticsLoading) {
    return (
      <div style={{ textAlign: 'center', padding: '50px' }}>
        <Spin size="large" data-testid="loading-spinner" />
      </div>
    )
  }
  
  return (
    <div>
      <Title level={2}>体测系统概览</Title>
      
      {/* 统计卡片 */}
      <Row gutter={[16, 16]} style={{ marginBottom: 24 }}>
        <Col xs={24} sm={12} md={6}>
          <Card>
            <Statistic
              title="学生总数"
              value={totalStudents}
              prefix={<UserOutlined />}
              styles={{ content: { color: "#3f8600" } }}
            />
          </Card>
        </Col>
        <Col xs={24} sm={12} md={6}>
          <Card>
            <Statistic
              title="测试项目"
              value={totalTestItems}
              prefix={<ExperimentOutlined />}
              styles={{ content: { color: "#1890ff" } }}
            />
          </Card>
        </Col>
        <Col xs={24} sm={12} md={6}>
          <Card>
            <Statistic
              title="测试记录"
              value={totalTestRecords}
              prefix={<BarChartOutlined />}
              styles={{ content: { color: "#722ed1" } }}
            />
          </Card>
        </Col>
        <Col xs={24} sm={12} md={6}>
          <Card>
            <Statistic
              title="已审核记录"
              value={approvedRecords}
              prefix={<CheckCircleOutlined />}
              styles={{ content: { color: "#eb2f96" } }}
            />
          </Card>
        </Col>
      </Row>
      
      <Row gutter={[16, 16]}>
        {/* 测试进度 */}
        <Col xs={24} md={12}>
          <Card title="测试进度" variant="borderless">
            <div style={{ marginBottom: 16 }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 8 }}>
                <span>测试完成率</span>
                <span>{testCompletionRate}%</span>
              </div>
              <Progress 
                percent={testCompletionRate}
                status="active"
                strokeColor="#52c41a"
              />
            </div>
            <div>
              <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 8 }}>
                <span>审核通过率</span>
                <span>{approvalRate}%</span>
              </div>
              <Progress 
                percent={approvalRate}
                status="active"
                strokeColor="#1890ff"
              />
            </div>
          </Card>
        </Col>
        
        {/* 成绩等级分布 */}
        <Col xs={24} md={12}>
          <Card title="成绩等级分布" variant="borderless">
            <Row gutter={16}>
              <Col span={12}>
                <Statistic
                  title="优秀率"
                  value={statistics.summary.excellentRate || 0}
                  suffix="%"
                  styles={{ content: { color: "#52c41a" } }}
                />
              </Col>
              <Col span={12}>
                <Statistic
                  title="良好率"
                  value={statistics.summary.goodRate || 0}
                  suffix="%"
                  styles={{ content: { color: "#1890ff" } }}
                />
              </Col>
            </Row>
            <Row gutter={16} style={{ marginTop: 16 }}>
              <Col span={12}>
                <Statistic
                  title="及格率"
                  value={statistics.summary.passRate || 0}
                  suffix="%"
                  styles={{ content: { color: "#faad14" } }}
                />
              </Col>
              <Col span={12}>
                <Statistic
                  title="不及格率"
                  value={statistics.summary.failRate || 0}
                  suffix="%"
                  styles={{ content: { color: "#ff4d4f" } }}
                />
              </Col>
            </Row>
          </Card>
        </Col>
      </Row>
      
      {/* 最近测试记录 */}
      <Row gutter={[16, 16]} style={{ marginTop: 16 }}>
        <Col span={24}>
          <Card title="最近测试记录" variant="borderless">
            {loading ? (
              <div style={{ textAlign: 'center', padding: '20px' }}>
                <Spin />
              </div>
            ) : (
              <Flex vertical gap="middle">
                {recentTestRecords.map(item => (
                  <div key={item.id} style={{ padding: '8px 0', borderBottom: '1px solid #f0f0f0' }}>
                    <Text strong>{item.studentName} - {item.grade} {item.className}</Text>
                    <div style={{ marginTop: 4 }}>
                      <Text type="secondary">测试日期: {item.testDate}</Text>
                    </div>
                    <div style={{ marginTop: 4 }}>
                      <span>总分: {item.totalScore} </span>
                      <Tag color={
                        item.gradeLevel === '优秀' ? 'green' :
                        item.gradeLevel === '良好' ? 'blue' :
                        item.gradeLevel === '及格' ? 'orange' : 'red'
                      }>
                        {item.gradeLevel}
                      </Tag>
                      {item.isApproved && <Tag color="green">已审核</Tag>}
                    </div>
                  </div>
                ))}
                {recentTestRecords.length === 0 && (
                  <Text type="secondary">暂无测试记录</Text>
                )}
              </Flex>
            )}
          </Card>
        </Col>
      </Row>
    </div>
  )
}

export default PhysicalTestDashboard