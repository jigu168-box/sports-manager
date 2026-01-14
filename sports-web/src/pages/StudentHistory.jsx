import React, { useState, useEffect } from 'react'
import { Table, Card, Typography, Select, DatePicker, Row, Col, Statistic, Tag } from 'antd'
import { useSelector } from 'react-redux'
import dayjs from 'dayjs'

const { Title } = Typography
const { Option } = Select
const { RangePicker } = DatePicker

const StudentHistory = () => {
  const [selectedStudent, setSelectedStudent] = useState(null)
  const [dateRange, setDateRange] = useState([])
  
  const { students } = useSelector(state => state.data)
  const { testRecords } = useSelector(state => state.physicalTest)
  const { registrations, results } = useSelector(state => state.sportsMeet)
  
  // 获取选中学生的历史记录
  const getStudentHistory = () => {
    if (!selectedStudent) return []
    
    const history = []
    
    // 体测记录
    const studentTestRecords = (testRecords.items || []).filter(record => 
      record.educationId === selectedStudent
    )
    studentTestRecords.forEach(record => {
      history.push({
        id: `test-${record.id}`,
        type: '体测记录',
        date: record.testDate,
        description: `${record.grade} 体测成绩`,
        details: `总分: ${record.totalScore}, 等级: ${record.gradeLevel}`,
        status: record.isApproved ? '已审核' : '待审核'
      })
    })
    
    // 运动会报名记录
    const studentRegistrations = (registrations.items || []).filter(reg => 
      reg.educationId === selectedStudent
    )
    studentRegistrations.forEach(reg => {
      history.push({
        id: `reg-${reg.id}`,
        type: '运动会报名',
        date: reg.createdAt,
        description: `报名参加 ${reg.eventName || '运动项目'}`,
        details: `班级: ${reg.className}, 状态: ${reg.status}`,
        status: reg.status
      })
    })
    
    // 运动会成绩记录
    const studentResults = (results.items || []).filter(result => 
      result.educationId === selectedStudent
    )
    studentResults.forEach(result => {
      history.push({
        id: `result-${result.id}`,
        type: '运动会成绩',
        date: result.recordDate,
        description: `${result.eventName} 比赛成绩`,
        details: `成绩: ${result.score}, 排名: ${result.rank}`,
        status: '已完成'
      })
    })
    
    // 按日期排序
    return history.sort((a, b) => new Date(b.date) - new Date(a.date))
  }
  
  const historyData = getStudentHistory()
  
  // 过滤日期范围
  const filteredData = dateRange.length === 2 
    ? historyData.filter(item => {
        const itemDate = dayjs(item.date)
        return itemDate.isAfter(dateRange[0]) && itemDate.isBefore(dateRange[1])
      })
    : historyData
  
  // 统计数据
  const testRecordsCount = filteredData.filter(item => item.type === '体测记录').length
  const registrationsCount = filteredData.filter(item => item.type === '运动会报名').length
  const resultsCount = filteredData.filter(item => item.type === '运动会成绩').length
  
  const columns = [
    {
      title: '日期',
      dataIndex: 'date',
      key: 'date',
      width: 120,
      render: (date) => dayjs(date).format('YYYY-MM-DD')
    },
    {
      title: '类型',
      dataIndex: 'type',
      key: 'type',
      width: 120,
      render: (type) => (
        <Tag color={
          type === '体测记录' ? 'blue' :
          type === '运动会报名' ? 'green' : 'orange'
        }>
          {type}
        </Tag>
      )
    },
    {
      title: '描述',
      dataIndex: 'description',
      key: 'description',
      width: 200
    },
    {
      title: '详情',
      dataIndex: 'details',
      key: 'details',
      width: 250
    },
    {
      title: '状态',
      dataIndex: 'status',
      key: 'status',
      width: 100,
      render: (status) => (
        <Tag color={
          status === '已审核' || status === '已完成' ? 'green' :
          status === '已通过' ? 'blue' :
          status === '待审核' ? 'orange' : 'red'
        }>
          {status}
        </Tag>
      )
    }
  ]
  
  return (
    <div>
      <Title level={2}>学生历史记录</Title>
      
      {/* 筛选条件 */}
      <Card style={{ marginBottom: 20 }}>
        <Row gutter={[16, 16]} align="middle">
          <Col>
            <span style={{ marginRight: 8 }}>选择学生:</span>
            <Select
              placeholder="请选择学生"
              style={{ width: 200 }}
              value={selectedStudent}
              onChange={setSelectedStudent}
              showSearch
              optionFilterProp="children"
            >
              {students.items.map(student => (
                <Option key={student.educationId} value={student.educationId}>
                  {student.name} - {student.grade} {student.className}
                </Option>
              ))}
            </Select>
          </Col>
          <Col>
            <span style={{ marginRight: 8 }}>日期范围:</span>
            <RangePicker
              value={dateRange}
              onChange={setDateRange}
              style={{ width: 240 }}
            />
          </Col>
        </Row>
      </Card>
      
      {selectedStudent && (
        <>
          {/* 统计卡片 */}
          <Row gutter={[16, 16]} style={{ marginBottom: 20 }}>
            <Col xs={24} sm={8}>
              <Card>
                <Statistic
                  title="体测记录"
                  value={testRecordsCount}
                  styles={{ content: { color: "#1890ff" } }}
                />
              </Card>
            </Col>
            <Col xs={24} sm={8}>
              <Card>
                <Statistic
                  title="运动会报名"
                  value={registrationsCount}
                  styles={{ content: { color: "#52c41a" } }}
                />
              </Card>
            </Col>
            <Col xs={24} sm={8}>
              <Card>
                <Statistic
                  title="比赛成绩"
                  value={resultsCount}
                  styles={{ content: { color: "#faad14" } }}
                />
              </Card>
            </Col>
          </Row>
          
          {/* 历史记录表格 */}
          <Card title="历史记录详情">
            <Table
              columns={columns}
              dataSource={filteredData}
              rowKey="id"
              pagination={{
                pageSize: 10,
                showSizeChanger: true,
                showQuickJumper: true,
                showTotal: (total) => `共 ${total} 条记录`
              }}
            />
          </Card>
        </>
      )}
      
      {!selectedStudent && (
        <Card>
          <div style={{ textAlign: 'center', padding: 40, color: '#999' }}>
            请选择学生查看历史记录
          </div>
        </Card>
      )}
    </div>
  )
}

export default StudentHistory