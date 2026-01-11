import React from 'react'
import { Card, Row, Col, Statistic, Typography, Progress, List, Tag } from 'antd'
import { ExperimentOutlined, UserOutlined, CheckCircleOutlined, BarChartOutlined } from '@ant-design/icons'
import { useSelector } from 'react-redux'

const { Title } = Typography

const PhysicalTestDashboard = () => {
  const { testRecords, testItems, statistics } = useSelector(state => state.physicalTest)
  const { students } = useSelector(state => state.data)
  
  // 统计数据
  const totalStudents = students.items.length
  const totalTestRecords = testRecords.length
  const totalTestItems = testItems.length
  const approvedRecords = testRecords.filter(record => record.isApproved).length
  
  // 测试完成率
  const testCompletionRate = totalStudents > 0 ? Math.round((totalTestRecords / totalStudents) * 100) : 0
  
  // 审核通过率
  const approvalRate = totalTestRecords > 0 ? Math.round((approvedRecords / totalTestRecords) * 100) : 0
  
  // 最近的测试记录
  const recentTestRecords = testRecords.slice(0, 5)
  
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
              valueStyle={{ color: '#3f8600' }}
            />
          </Card>
        </Col>
        <Col xs={24} sm={12} md={6}>
          <Card>
            <Statistic
              title="测试项目"
              value={totalTestItems}
              prefix={<ExperimentOutlined />}
              valueStyle={{ color: '#1890ff' }}
            />
          </Card>
        </Col>
        <Col xs={24} sm={12} md={6}>
          <Card>
            <Statistic
              title="测试记录"
              value={totalTestRecords}
              prefix={<BarChartOutlined />}
              valueStyle={{ color: '#722ed1' }}
            />
          </Card>
        </Col>
        <Col xs={24} sm={12} md={6}>
          <Card>
            <Statistic
              title="已审核记录"
              value={approvedRecords}
              prefix={<CheckCircleOutlined />}
              valueStyle={{ color: '#eb2f96' }}
            />
          </Card>
        </Col>
      </Row>
      
      <Row gutter={[16, 16]}>
        {/* 测试进度 */}
        <Col xs={24} md={12}>
          <Card title="测试进度" bordered={false}>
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
          <Card title="成绩等级分布" bordered={false}>
            <Row gutter={16}>
              <Col span={12}>
                <Statistic
                  title="优秀率"
                  value={statistics.excellentRate}
                  suffix="%"
                  valueStyle={{ color: '#52c41a' }}
                />
              </Col>
              <Col span={12}>
                <Statistic
                  title="良好率"
                  value={statistics.goodRate}
                  suffix="%"
                  valueStyle={{ color: '#1890ff' }}
                />
              </Col>
            </Row>
            <Row gutter={16} style={{ marginTop: 16 }}>
              <Col span={12}>
                <Statistic
                  title="及格率"
                  value={statistics.passRate}
                  suffix="%"
                  valueStyle={{ color: '#faad14' }}
                />
              </Col>
              <Col span={12}>
                <Statistic
                  title="不及格率"
                  value={statistics.failRate}
                  suffix="%"
                  valueStyle={{ color: '#ff4d4f' }}
                />
              </Col>
            </Row>
          </Card>
        </Col>
      </Row>
      
      {/* 最近测试记录 */}
      <Row gutter={[16, 16]} style={{ marginTop: 16 }}>
        <Col span={24}>
          <Card title="最近测试记录" bordered={false}>
            <List
              dataSource={recentTestRecords}
              renderItem={item => (
                <List.Item>
                  <List.Item.Meta
                    title={`${item.studentName} - ${item.grade} ${item.className}`}
                    description={
                      <div>
                        <div>测试日期: {item.testDate}</div>
                        <div>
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

export default PhysicalTestDashboard