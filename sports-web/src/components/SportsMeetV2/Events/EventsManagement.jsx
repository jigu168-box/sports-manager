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
  Switch,
  Tag,
  Popconfirm,
  message,
  Row,
  Col,
  Divider
} from 'antd'
import { 
  PlusOutlined, 
  EditOutlined, 
  DeleteOutlined, 
  SearchOutlined,
  FilterOutlined
} from '@ant-design/icons'
import { useSelector, useDispatch } from 'react-redux'
import { addEvent, updateEvent, deleteEvent } from '../../../store/sportsMeetSlice'

const { Option } = Select
const { Search } = Input

const EventsManagement = () => {
  const dispatch = useDispatch()
  const { events, currentSportsMeet } = useSelector(state => state.sportsMeet || {})
  
  const [form] = Form.useForm()
  const [isModalVisible, setIsModalVisible] = useState(false)
  const [editingEvent, setEditingEvent] = useState(null)
  const [searchText, setSearchText] = useState('')
  const [filteredEvents, setFilteredEvents] = useState(events)
  const [filters, setFilters] = useState({
    category: '',
    gender: '',
    status: ''
  })

  // 项目分类选项
  const categoryOptions = [
    { label: '田径', value: '田径' },
    { label: '球类', value: '球类' },
    { label: '游泳', value: '游泳' },
    { label: '体操', value: '体操' },
    { label: '武术', value: '武术' },
    { label: '其他', value: '其他' }
  ]

  // 性别选项
  const genderOptions = [
    { label: '男', value: '男' },
    { label: '女', value: '女' },
    { label: '男女', value: '男女' }
  ]

  // 状态选项
  const statusOptions = [
    { label: '报名中', value: '报名中' },
    { label: '报名结束', value: '报名结束' },
    { label: '进行中', value: '进行中' },
    { label: '已结束', value: '已结束' }
  ]

  // 年级选项
  const gradeOptions = [
    '一年级', '二年级', '三年级', '四年级', '五年级', '六年级',
    '初一', '初二', '初三', '高一', '高二', '高三'
  ]

  useEffect(() => {
    filterEvents()
  }, [events, searchText, filters])

  const filterEvents = () => {
    let filtered = events

    // 搜索过滤
    if (searchText) {
      filtered = filtered.filter(event => 
        event.name.toLowerCase().includes(searchText.toLowerCase()) ||
        event.category.toLowerCase().includes(searchText.toLowerCase())
      )
    }

    // 分类过滤
    if (filters.category) {
      filtered = filtered.filter(event => event.category === filters.category)
    }

    // 性别过滤
    if (filters.gender) {
      filtered = filtered.filter(event => event.gender === filters.gender)
    }

    // 状态过滤
    if (filters.status) {
      filtered = filtered.filter(event => event.status === filters.status)
    }

    setFilteredEvents(filtered)
  }

  const handleAdd = () => {
    setEditingEvent(null)
    form.resetFields()
    setIsModalVisible(true)
  }

  const handleEdit = (record) => {
    setEditingEvent(record)
    form.setFieldsValue({
      ...record,
      gradeRange: record.gradeRange || []
    })
    setIsModalVisible(true)
  }

  const handleDelete = (id) => {
    dispatch(deleteEvent(id))
    message.success('删除成功')
  }

  const handleSubmit = async () => {
    try {
      const values = await form.validateFields()
      
      const eventData = {
        ...values,
        id: editingEvent ? editingEvent.id : Date.now().toString(),
        sportsMeetId: currentSportsMeet?.id || '1',
        createdAt: editingEvent ? editingEvent.createdAt : new Date().toISOString(),
        updatedAt: new Date().toISOString()
      }

      if (editingEvent) {
        dispatch(updateEvent(eventData))
        message.success('更新成功')
      } else {
        dispatch(addEvent(eventData))
        message.success('添加成功')
      }

      setIsModalVisible(false)
      form.resetFields()
    } catch (error) {
      console.error('表单验证失败:', error)
    }
  }

  const columns = [
    {
      title: '项目名称',
      dataIndex: 'name',
      key: 'name',
      width: 150,
      render: (text) => <strong>{text}</strong>
    },
    {
      title: '分类',
      dataIndex: 'category',
      key: 'category',
      width: 100,
      render: (category) => (
        <Tag color="blue">{category}</Tag>
      )
    },
    {
      title: '性别',
      dataIndex: 'gender',
      key: 'gender',
      width: 80,
      render: (gender) => (
        <Tag color={gender === '男' ? 'cyan' : gender === '女' ? 'pink' : 'purple'}>
          {gender}
        </Tag>
      )
    },
    {
      title: '年级范围',
      dataIndex: 'gradeRange',
      key: 'gradeRange',
      width: 200,
      render: (gradeRange) => (
        <div>
          {gradeRange && gradeRange.length > 0 ? (
            gradeRange.map(grade => (
              <Tag key={grade} size="small">{grade}</Tag>
            ))
          ) : (
            <span style={{ color: '#999' }}>不限</span>
          )}
        </div>
      )
    },
    {
      title: '最大参赛人数',
      dataIndex: 'maxParticipants',
      key: 'maxParticipants',
      width: 120,
      render: (max) => max || '不限'
    },
    {
      title: '团体项目',
      dataIndex: 'isTeamEvent',
      key: 'isTeamEvent',
      width: 100,
      render: (isTeam) => (
        <Tag color={isTeam ? 'green' : 'default'}>
          {isTeam ? '是' : '否'}
        </Tag>
      )
    },
    {
      title: '状态',
      dataIndex: 'status',
      key: 'status',
      width: 100,
      render: (status) => {
        const colorMap = {
          '报名中': 'processing',
          '报名结束': 'warning',
          '进行中': 'success',
          '已结束': 'default'
        }
        return <Tag color={colorMap[status]}>{status}</Tag>
      }
    },
    {
      title: '操作',
      key: 'action',
      width: 150,
      fixed: 'right',
      render: (_, record) => (
        <Space size="small">
          <Button 
            type="link" 
            icon={<EditOutlined />} 
            onClick={() => handleEdit(record)}
            size="small"
          >
            编辑
          </Button>
          <Popconfirm
            title="确定要删除这个项目吗？"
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
      )
    }
  ]

  return (
    <div>
      <Card 
        title="比赛项目管理" 
        extra={
          <Button 
            type="primary" 
            icon={<PlusOutlined />} 
            onClick={handleAdd}
          >
            添加项目
          </Button>
        }
      >
        {/* 搜索和过滤 */}
        <Row gutter={16} style={{ marginBottom: 16 }}>
          <Col xs={24} sm={8} md={6}>
            <Search
              placeholder="搜索项目名称或分类"
              allowClear
              onSearch={setSearchText}
              onChange={(e) => setSearchText(e.target.value)}
            />
          </Col>
          <Col xs={24} sm={8} md={4}>
            <Select
              placeholder="分类"
              allowClear
              style={{ width: '100%' }}
              onChange={(value) => setFilters(prev => ({ ...prev, category: value }))}
            >
              {categoryOptions.map(option => (
                <Option key={option.value} value={option.value}>
                  {option.label}
                </Option>
              ))}
            </Select>
          </Col>
          <Col xs={24} sm={8} md={4}>
            <Select
              placeholder="性别"
              allowClear
              style={{ width: '100%' }}
              onChange={(value) => setFilters(prev => ({ ...prev, gender: value }))}
            >
              {genderOptions.map(option => (
                <Option key={option.value} value={option.value}>
                  {option.label}
                </Option>
              ))}
            </Select>
          </Col>
          <Col xs={24} sm={8} md={4}>
            <Select
              placeholder="状态"
              allowClear
              style={{ width: '100%' }}
              onChange={(value) => setFilters(prev => ({ ...prev, status: value }))}
            >
              {statusOptions.map(option => (
                <Option key={option.value} value={option.value}>
                  {option.label}
                </Option>
              ))}
            </Select>
          </Col>
        </Row>

        <Table
          columns={columns}
          dataSource={filteredEvents || []}
          rowKey="id"
          pagination={{
            total: filteredEvents.length,
            pageSize: 10,
            showSizeChanger: true,
            showQuickJumper: true,
            showTotal: (total) => `共 ${total} 条记录`
          }}
          scroll={{ x: 1000 }}
        />
      </Card>

      {/* 添加/编辑项目模态框 */}
      <Modal
        title={editingEvent ? '编辑项目' : '添加项目'}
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
            status: '报名中',
            isTeamEvent: false,
            teamSize: 1
          }}
        >
          <Row gutter={16}>
            <Col span={12}>
              <Form.Item
                name="name"
                label="项目名称"
                rules={[{ required: true, message: '请输入项目名称' }]}
              >
                <Input placeholder="请输入项目名称" />
              </Form.Item>
            </Col>
            <Col span={12}>
              <Form.Item
                name="category"
                label="项目分类"
                rules={[{ required: true, message: '请选择项目分类' }]}
              >
                <Select placeholder="请选择项目分类">
                  {categoryOptions.map(option => (
                    <Option key={option.value} value={option.value}>
                      {option.label}
                    </Option>
                  ))}
                </Select>
              </Form.Item>
            </Col>
          </Row>

          <Row gutter={16}>
            <Col span={12}>
              <Form.Item
                name="gender"
                label="性别要求"
                rules={[{ required: true, message: '请选择性别要求' }]}
              >
                <Select placeholder="请选择性别要求">
                  {genderOptions.map(option => (
                    <Option key={option.value} value={option.value}>
                      {option.label}
                    </Option>
                  ))}
                </Select>
              </Form.Item>
            </Col>
            <Col span={12}>
              <Form.Item
                name="status"
                label="状态"
                rules={[{ required: true, message: '请选择状态' }]}
              >
                <Select placeholder="请选择状态">
                  {statusOptions.map(option => (
                    <Option key={option.value} value={option.value}>
                      {option.label}
                    </Option>
                  ))}
                </Select>
              </Form.Item>
            </Col>
          </Row>

          <Form.Item
            name="gradeRange"
            label="年级范围"
          >
            <Select
              mode="multiple"
              placeholder="请选择年级范围（不选择表示不限）"
              allowClear
            >
              {gradeOptions.map(grade => (
                <Option key={grade} value={grade}>
                  {grade}
                </Option>
              ))}
            </Select>
          </Form.Item>

          <Row gutter={16}>
            <Col span={12}>
              <Form.Item
                name="maxParticipants"
                label="最大参赛人数"
              >
                <InputNumber
                  min={1}
                  max={1000}
                  placeholder="不填表示不限"
                  style={{ width: '100%' }}
                />
              </Form.Item>
            </Col>
            <Col span={12}>
              <Form.Item
                name="isTeamEvent"
                label="团体项目"
                valuePropName="checked"
              >
                <Switch />
              </Form.Item>
            </Col>
          </Row>

          <Form.Item
            noStyle
            shouldUpdate={(prevValues, currentValues) => 
              prevValues.isTeamEvent !== currentValues.isTeamEvent
            }
          >
            {({ getFieldValue }) =>
              getFieldValue('isTeamEvent') ? (
                <Form.Item
                  name="teamSize"
                  label="团队人数"
                  rules={[{ required: true, message: '请输入团队人数' }]}
                >
                  <InputNumber
                    min={2}
                    max={50}
                    placeholder="请输入团队人数"
                    style={{ width: '100%' }}
                  />
                </Form.Item>
              ) : null
            }
          </Form.Item>

          <Form.Item
            name="description"
            label="项目描述"
          >
            <Input.TextArea
              rows={3}
              placeholder="请输入项目描述（可选）"
            />
          </Form.Item>
        </Form>
      </Modal>
    </div>
  )
}

export default EventsManagement