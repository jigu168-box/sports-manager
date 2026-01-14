import React, { useState, useEffect } from 'react'
import { 
  Card, 
  Table, 
  Button, 
  Space, 
  Modal, 
  Form, 
  Input, 
  Select, 
  InputNumber,
  Tag,
  Popconfirm,
  message,
  Row,
  Col,
  Divider,
  Badge,
  Tooltip,
  Switch,
  TimePicker,
  Alert
} from 'antd'
import { 
  PlusOutlined, 
  EditOutlined, 
  DeleteOutlined, 
  SearchOutlined,
  TrophyOutlined,
  ClockCircleOutlined,
  CheckCircleOutlined,
  ExclamationCircleOutlined
} from '@ant-design/icons'
import { useSelector, useDispatch } from 'react-redux'
import { addResult, updateResult, deleteResult } from '../../../store/sportsMeetSlice'
import moment from 'moment'

const { Option } = Select
const { Search } = Input

const ResultsEntry = () => {
  const dispatch = useDispatch()
  const { 
    results, 
    events, 
    registrations, 
    schedules,
    currentSportsMeet 
  } = useSelector(state => state.sportsMeet || {})
  
  const [form] = Form.useForm()
  const [isModalVisible, setIsModalVisible] = useState(false)
  const [editingResult, setEditingResult] = useState(null)
  const [searchText, setSearchText] = useState('')
  const [filteredResults, setFilteredResults] = useState(results)
  const [selectedEvent, setSelectedEvent] = useState('')
  const [selectedSchedule, setSelectedSchedule] = useState('')
  const [filters, setFilters] = useState({
    eventId: '',
    scheduleId: '',
    verified: null,
    isFinal: null
  })

  useEffect(() => {
    filterResults()
  }, [results, searchText, filters])

  useEffect(() => {
    // 当选择项目时，自动计算排名
    if (selectedEvent) {
      calculateRankings(selectedEvent)
    }
  }, [results, selectedEvent])

  const filterResults = () => {
    let filtered = results

    // 搜索过滤
    if (searchText) {
      filtered = filtered.filter(result => 
        result.studentName.toLowerCase().includes(searchText.toLowerCase()) ||
        result.performance.toLowerCase().includes(searchText.toLowerCase())
      )
    }

    // 项目过滤
    if (filters.eventId) {
      filtered = filtered.filter(result => result.eventId === filters.eventId)
    }

    // 赛程过滤
    if (filters.scheduleId) {
      filtered = filtered.filter(result => result.scheduleId === filters.scheduleId)
    }

    // 验证状态过滤
    if (filters.verified !== null) {
      filtered = filtered.filter(result => result.verified === filters.verified)
    }

    // 最终成绩过滤
    if (filters.isFinal !== null) {
      filtered = filtered.filter(result => result.isFinal === filters.isFinal)
    }

    setFilteredResults(filtered)
  }

  const calculateRankings = (eventId) => {
    const eventResults = (results?.items || []).filter(r => r.eventId === eventId && r.isFinal)
    const event = (events?.items || []).find(e => e.id === eventId)
    
    if (!event || eventResults.length === 0) return

    // 根据项目类型确定排序方式
    const isTimeEvent = ['跑步', '游泳'].some(type => event.category.includes(type))
    const isDistanceEvent = ['跳远', '跳高', '铅球'].some(type => event.name.includes(type))
    
    // 排序成绩
    const sortedResults = [...eventResults].sort((a, b) => {
      const aPerf = parseFloat(a.performance) || 0
      const bPerf = parseFloat(b.performance) || 0
      
      if (isTimeEvent) {
        // 时间项目：时间越短排名越高
        return aPerf - bPerf
      } else {
        // 距离/高度项目：数值越大排名越高
        return bPerf - aPerf
      }
    })

    // 更新排名
    sortedResults.forEach((result, index) => {
      const updatedResult = {
        ...result,
        rank: index + 1
      }
      dispatch(updateResult(updatedResult))
    })
  }

  const handleAdd = () => {
    setEditingResult(null)
    form.resetFields()
    setIsModalVisible(true)
  }

  const handleEdit = (record) => {
    setEditingResult(record)
    form.setFieldsValue({
      ...record,
      recordedTime: record.recordedTime ? moment(record.recordedTime) : null
    })
    setIsModalVisible(true)
  }

  const handleDelete = (id) => {
    dispatch(deleteResult(id))
    message.success('删除成功')
  }

  const handleVerify = (record) => {
    const updatedRecord = {
      ...record,
      verified: true,
      verifiedBy: '管理员', // 实际应用中应该从用户信息获取
      verifiedTime: new Date().toISOString()
    }
    dispatch(updateResult(updatedRecord))
    message.success('成绩验证成功')
  }

  const handleSetFinal = (record) => {
    const updatedRecord = {
      ...record,
      isFinal: true
    }
    dispatch(updateResult(updatedRecord))
    message.success('设为最终成绩')
    
    // 重新计算排名
    setTimeout(() => {
      calculateRankings(record.eventId)
    }, 100)
  }

  const handleSubmit = async () => {
    try {
      const values = await form.validateFields()
      
      // 查找报名信息
      const registration = (registrations?.items || []).find(r => r.id === values.registrationId)
      if (!registration) {
        message.error('报名信息不存在')
        return
      }

      const resultData = {
        ...values,
        id: editingResult ? editingResult.id : Date.now().toString(),
        sportsMeetId: currentSportsMeet?.id || '1',
        studentId: registration.studentId,
        studentName: registration.studentName,
        eventId: registration.eventId,
        recordedBy: '管理员', // 实际应用中应该从用户信息获取
        recordedTime: new Date().toISOString(),
        verified: false,
        rank: 0, // 初始排名为0，后续计算
        createdAt: editingResult ? editingResult.createdAt : new Date().toISOString(),
        updatedAt: new Date().toISOString()
      }

      if (editingResult) {
        dispatch(updateResult(resultData))
        message.success('更新成功')
      } else {
        dispatch(addResult(resultData))
        message.success('成绩录入成功')
      }

      setIsModalVisible(false)
      form.resetFields()
      
      // 如果是最终成绩，重新计算排名
      if (values.isFinal) {
        setTimeout(() => {
          calculateRankings(registration.eventId)
        }, 100)
      }
    } catch (error) {
      console.error('表单验证失败:', error)
    }
  }

  const getEventName = (eventId) => {
    const event = (events?.items || []).find(e => e.id === eventId)
    return event ? event.name : '未知项目'
  }

  const getScheduleName = (scheduleId) => {
    const schedule = (schedules?.items || []).find(s => s.id === scheduleId)
    return schedule ? `${schedule.roundName} - ${schedule.groupName}` : '未知赛程'
  }

  const getRegistrationOptions = () => {
    // 获取已报名但还没有最终成绩的选手
    const availableRegistrations = (registrations?.items || []).filter(reg => {
      const hasResult = (results?.items || []).some(r => 
        r.registrationId === reg.id && r.isFinal
      )
      return reg.status === '已通过' && !hasResult
    })
    
    return availableRegistrations
  }

  const columns = [
    {
      title: '排名',
      dataIndex: 'rank',
      key: 'rank',
      width: 80,
      render: (rank) => (
        rank > 0 ? (
          <Badge 
            count={rank} 
            style={{ 
              backgroundColor: rank === 1 ? '#faad14' : rank === 2 ? '#d9d9d9' : rank === 3 ? '#cd7f32' : '#1890ff' 
            }} 
          />
        ) : '-'
      )
    },
    {
      title: '学生姓名',
      dataIndex: 'studentName',
      key: 'studentName',
      width: 100,
      render: (text) => <strong>{text}</strong>
    },
    {
      title: '比赛项目',
      dataIndex: 'eventId',
      key: 'eventId',
      width: 120,
      render: (eventId) => (
        <Tag color="purple">{getEventName(eventId)}</Tag>
      )
    },
    {
      title: '赛程',
      dataIndex: 'scheduleId',
      key: 'scheduleId',
      width: 120,
      render: (scheduleId) => (
        scheduleId ? (
          <Tag color="blue">{getScheduleName(scheduleId)}</Tag>
        ) : '-'
      )
    },
    {
      title: '成绩',
      dataIndex: 'performance',
      key: 'performance',
      width: 100,
      render: (performance, record) => (
        <div>
          <strong style={{ 
            color: record.isRecord ? '#ff4d4f' : '#000',
            fontSize: record.isRecord ? '16px' : '14px'
          }}>
            {performance}
          </strong>
          {record.isRecord && (
            <Tooltip title="破纪录">
              <TrophyOutlined style={{ color: '#ff4d4f', marginLeft: 4 }} />
            </Tooltip>
          )}
        </div>
      )
    },
    {
      title: '状态',
      key: 'status',
      width: 120,
      render: (_, record) => (
        <Space direction="vertical" size="small">
          <Tag color={record.isFinal ? 'green' : 'orange'}>
            {record.isFinal ? '最终成绩' : '预赛成绩'}
          </Tag>
          <Tag color={record.verified ? 'success' : 'processing'}>
            {record.verified ? '已验证' : '待验证'}
          </Tag>
        </Space>
      )
    },
    {
      title: '录入信息',
      key: 'recordInfo',
      width: 120,
      render: (_, record) => (
        <div style={{ fontSize: '12px', color: '#666' }}>
          <div>录入人: {record.recordedBy}</div>
          <div>
            <ClockCircleOutlined style={{ marginRight: 4 }} />
            {record.recordedTime ? new Date(record.recordedTime).toLocaleString() : '-'}
          </div>
        </div>
      )
    },
    {
      title: '操作',
      key: 'action',
      width: 200,
      fixed: 'right',
      render: (_, record) => (
        <Space size="small" direction="vertical">
          <Space size="small">
            <Button 
              type="link" 
              icon={<EditOutlined />} 
              onClick={() => handleEdit(record)}
              size="small"
            >
              编辑
            </Button>
            
            {!record.verified && (
              <Button 
                type="link" 
                icon={<CheckCircleOutlined />} 
                onClick={() => handleVerify(record)}
                size="small"
                style={{ color: '#52c41a' }}
              >
                验证
              </Button>
            )}
          </Space>
          
          <Space size="small">
            {!record.isFinal && (
              <Button 
                type="link" 
                icon={<TrophyOutlined />} 
                onClick={() => handleSetFinal(record)}
                size="small"
                style={{ color: '#faad14' }}
              >
                设为最终
              </Button>
            )}
            
            <Popconfirm
              title="确定要删除这个成绩吗？"
              onConfirm={() => handleDelete(record.id)}
              okText="确定"
              cancelText="取消"
            >
              <Button 
                type="link" 
                danger 
                icon={<DeleteOutlined />}
                size="small"
              >
                删除
              </Button>
            </Popconfirm>
          </Space>
        </Space>
      )
    }
  ]

  return (
    <div>
      <Card 
        title="成绩录入" 
        extra={
          <Button 
            type="primary" 
            icon={<PlusOutlined />} 
            onClick={handleAdd}
          >
            录入成绩
          </Button>
        }
      >
        {/* 搜索和过滤 */}
        <Row gutter={16} style={{ marginBottom: 16 }}>
          <Col xs={24} sm={8} md={6}>
            <Search
              placeholder="搜索学生姓名或成绩"
              allowClear
              onSearch={setSearchText}
              onChange={(e) => setSearchText(e.target.value)}
            />
          </Col>
          <Col xs={24} sm={8} md={4}>
            <Select
              placeholder="比赛项目"
              allowClear
              style={{ width: '100%' }}
              onChange={(value) => {
                setFilters(prev => ({ ...prev, eventId: value }))
                setSelectedEvent(value)
              }}
            >
              {(events?.items || []).map(event => (
                <Option key={event.id} value={event.id}>
                  {event.name}
                </Option>
              ))}
            </Select>
          </Col>
          <Col xs={24} sm={8} md={4}>
            <Select
              placeholder="验证状态"
              allowClear
              style={{ width: '100%' }}
              onChange={(value) => setFilters(prev => ({ ...prev, verified: value }))}
            >
              <Option value={true}>已验证</Option>
              <Option value={false}>待验证</Option>
            </Select>
          </Col>
          <Col xs={24} sm={8} md={4}>
            <Select
              placeholder="成绩类型"
              allowClear
              style={{ width: '100%' }}
              onChange={(value) => setFilters(prev => ({ ...prev, isFinal: value }))}
            >
              <Option value={true}>最终成绩</Option>
              <Option value={false}>预赛成绩</Option>
            </Select>
          </Col>
        </Row>

        {/* 提示信息 */}
        <Alert
          message="成绩录入提示"
          description="录入成绩后请及时验证，设为最终成绩后将自动计算排名。破纪录的成绩会特别标注。"
          type="info"
          showIcon
          style={{ marginBottom: 16 }}
        />

        <Table
          columns={columns}
          dataSource={filteredResults || []}
          rowKey="id"
          pagination={{
            total: filteredResults.length,
            pageSize: 10,
            showSizeChanger: true,
            showQuickJumper: true,
            showTotal: (total) => `共 ${total} 条记录`
          }}
          scroll={{ x: 1000 }}
        />
      </Card>

      {/* 添加/编辑成绩模态框 */}
      <Modal
        title={editingResult ? '编辑成绩' : '录入成绩'}
        open={isModalVisible}
        onOk={handleSubmit}
        onCancel={() => {
          setIsModalVisible(false)
          form.resetFields()
        }}
        width={600}
        okText="确定"
        cancelText="取消"
      >
        <Form
          form={form}
          layout="vertical"
          initialValues={{
            isFinal: false,
            isRecord: false,
            verified: false
          }}
        >
          <Form.Item
            name="registrationId"
            label="选择参赛选手"
            rules={[{ required: true, message: '请选择参赛选手' }]}
          >
            <Select
              placeholder="请选择参赛选手"
              showSearch
              filterOption={(input, option) =>
                option.children.toLowerCase().indexOf(input.toLowerCase()) >= 0
              }
            >
              {getRegistrationOptions().map(reg => (
                <Option key={reg.id} value={reg.id}>
                  {reg.studentName} - {getEventName(reg.eventId)} ({reg.athleteNumber})
                </Option>
              ))}
            </Select>
          </Form.Item>

          <Row gutter={16}>
            <Col span={12}>
              <Form.Item
                name="performance"
                label="成绩"
                rules={[{ required: true, message: '请输入成绩' }]}
              >
                <Input placeholder="请输入成绩（如：12.34秒、1.85米）" />
              </Form.Item>
            </Col>
            <Col span={12}>
              <Form.Item
                name="scheduleId"
                label="所属赛程"
              >
                <Select placeholder="请选择赛程（可选）">
                  {(schedules?.items || []).map(schedule => (
                    <Option key={schedule.id} value={schedule.id}>
                      {getScheduleName(schedule.id)}
                    </Option>
                  ))}
                </Select>
              </Form.Item>
            </Col>
          </Row>

          <Row gutter={16}>
            <Col span={8}>
              <Form.Item
                name="isFinal"
                label="最终成绩"
                valuePropName="checked"
              >
                <Switch />
              </Form.Item>
            </Col>
            <Col span={8}>
              <Form.Item
                name="isRecord"
                label="破纪录"
                valuePropName="checked"
              >
                <Switch />
              </Form.Item>
            </Col>
            <Col span={8}>
              <Form.Item
                name="verified"
                label="已验证"
                valuePropName="checked"
              >
                <Switch />
              </Form.Item>
            </Col>
          </Row>

          <Form.Item
            name="notes"
            label="备注"
          >
            <Input.TextArea
              rows={3}
              placeholder="请输入备注信息（可选）"
            />
          </Form.Item>
        </Form>
      </Modal>
    </div>
  )
}

export default ResultsEntry