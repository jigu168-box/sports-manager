import React, { useState } from 'react'
import { Table, Button, Modal, Form, Input, DatePicker, Select, Space, Typography, message, Card, Row, Col, Tag } from 'antd'
import { EditOutlined, DeleteOutlined, PlusOutlined, CalendarOutlined } from '@ant-design/icons'
import dayjs from 'dayjs'

const { Title } = Typography
const { Option } = Select
const { RangePicker } = DatePicker

const SchoolYearManagement = () => {
  const [form] = Form.useForm()
  const [isModalVisible, setIsModalVisible] = useState(false)
  const [editingId, setEditingId] = useState(null)
  const [schoolYears, setSchoolYears] = useState([
    {
      id: 1,
      name: '2025-2026学年',
      startDate: '2025-09-01',
      endDate: '2026-07-31',
      status: 'active',
      description: '当前学年',
      createdAt: '2025-08-01'
    },
    {
      id: 2,
      name: '2024-2025学年',
      startDate: '2024-09-01',
      endDate: '2025-07-31',
      status: 'completed',
      description: '已结束学年',
      createdAt: '2024-08-01'
    },
    {
      id: 3,
      name: '2026-2027学年',
      startDate: '2026-09-01',
      endDate: '2027-07-31',
      status: 'planned',
      description: '计划中学年',
      createdAt: '2026-01-01'
    }
  ])
  
  // 显示创建/编辑模态框
  const showModal = (record = null) => {
    if (record) {
      setEditingId(record.id)
      form.setFieldsValue({
        ...record,
        dateRange: [dayjs(record.startDate), dayjs(record.endDate)]
      })
    } else {
      setEditingId(null)
      form.resetFields()
    }
    setIsModalVisible(true)
  }
  
  // 关闭模态框
  const handleCancel = () => {
    setIsModalVisible(false)
    setEditingId(null)
    form.resetFields()
  }
  
  // 保存学年信息
  const handleOk = () => {
    form.validateFields()
      .then(values => {
        const schoolYearData = {
          name: values.name,
          startDate: values.dateRange[0].format('YYYY-MM-DD'),
          endDate: values.dateRange[1].format('YYYY-MM-DD'),
          status: values.status,
          description: values.description || ''
        }
        
        if (editingId) {
          // 更新学年
          setSchoolYears(prev => prev.map(item => 
            item.id === editingId 
              ? { ...item, ...schoolYearData }
              : item
          ))
          message.success('学年信息更新成功')
        } else {
          // 创建学年
          const newSchoolYear = {
            ...schoolYearData,
            id: Date.now(),
            createdAt: dayjs().format('YYYY-MM-DD')
          }
          setSchoolYears(prev => [newSchoolYear, ...prev])
          message.success('学年创建成功')
        }
        
        setIsModalVisible(false)
        setEditingId(null)
        form.resetFields()
      })
      .catch(info => {
        console.log('表单验证失败:', info)
      })
  }
  
  // 删除学年
  const handleDelete = (id) => {
    Modal.confirm({
      title: '确认删除',
      content: '您确定要删除这个学年吗？删除后相关数据可能受到影响。',
      okText: '确认',
      okType: 'danger',
      cancelText: '取消',
      onOk: () => {
        setSchoolYears(prev => prev.filter(item => item.id !== id))
        message.success('学年删除成功')
      }
    })
  }
  
  // 设置为当前学年
  const setCurrentYear = (id) => {
    Modal.confirm({
      title: '设置当前学年',
      content: '确定要将此学年设置为当前学年吗？',
      okText: '确认',
      cancelText: '取消',
      onOk: () => {
        setSchoolYears(prev => prev.map(item => ({
          ...item,
          status: item.id === id ? 'active' : 
                  item.status === 'active' ? 'completed' : 
                  item.status
        })))
        message.success('当前学年设置成功')
      }
    })
  }
  
  // 获取状态标签颜色
  const getStatusColor = (status) => {
    const colors = {
      'active': 'green',
      'completed': 'default',
      'planned': 'blue'
    }
    return colors[status] || 'default'
  }
  
  // 获取状态文本
  const getStatusText = (status) => {
    const texts = {
      'active': '当前学年',
      'completed': '已结束',
      'planned': '计划中'
    }
    return texts[status] || status
  }
  
  // 表格列配置
  const columns = [
    {
      title: '学年名称',
      dataIndex: 'name',
      key: 'name',
      width: 150
    },
    {
      title: '开始日期',
      dataIndex: 'startDate',
      key: 'startDate',
      width: 120
    },
    {
      title: '结束日期',
      dataIndex: 'endDate',
      key: 'endDate',
      width: 120
    },
    {
      title: '状态',
      dataIndex: 'status',
      key: 'status',
      width: 100,
      render: (status) => (
        <Tag color={getStatusColor(status)}>
          {getStatusText(status)}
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
      title: '创建时间',
      dataIndex: 'createdAt',
      key: 'createdAt',
      width: 120
    },
    {
      title: '操作',
      key: 'action',
      width: 200,
      render: (_, record) => (
        <Space size="small">
          <Button type="link" icon={<EditOutlined />} onClick={() => showModal(record)}>
            编辑
          </Button>
          {record.status !== 'active' && (
            <Button type="link" onClick={() => setCurrentYear(record.id)}>
              设为当前
            </Button>
          )}
          <Button type="link" danger icon={<DeleteOutlined />} onClick={() => handleDelete(record.id)}>
            删除
          </Button>
        </Space>
      )
    }
  ]
  
  // 统计数据
  const activeYear = schoolYears.find(year => year.status === 'active')
  const totalYears = schoolYears.length
  const completedYears = schoolYears.filter(year => year.status === 'completed').length
  
  return (
    <div>
      <Title level={2}>学年管理</Title>
      
      {/* 统计卡片 */}
      <Row gutter={[16, 16]} style={{ marginBottom: 20 }}>
        <Col xs={24} sm={8}>
          <Card>
            <div style={{ textAlign: 'center' }}>
              <div style={{ fontSize: 24, fontWeight: 'bold', color: '#52c41a' }}>
                {activeYear ? activeYear.name : '未设置'}
              </div>
              <div style={{ color: '#666' }}>当前学年</div>
            </div>
          </Card>
        </Col>
        <Col xs={24} sm={8}>
          <Card>
            <div style={{ textAlign: 'center' }}>
              <div style={{ fontSize: 24, fontWeight: 'bold', color: '#1890ff' }}>
                {totalYears}
              </div>
              <div style={{ color: '#666' }}>学年总数</div>
            </div>
          </Card>
        </Col>
        <Col xs={24} sm={8}>
          <Card>
            <div style={{ textAlign: 'center' }}>
              <div style={{ fontSize: 24, fontWeight: 'bold', color: '#faad14' }}>
                {completedYears}
              </div>
              <div style={{ color: '#666' }}>已结束学年</div>
            </div>
          </Card>
        </Col>
      </Row>
      
      {/* 操作区域 */}
      <div style={{ marginBottom: 16, display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <Button type="primary" icon={<PlusOutlined />} onClick={() => showModal()}>
          添加学年
        </Button>
        <div>
          共 {totalYears} 个学年
        </div>
      </div>
      
      {/* 学年列表 */}
      <Table
        columns={columns}
        dataSource={schoolYears}
        rowKey="id"
        pagination={{
          pageSize: 10,
          showSizeChanger: true,
          showQuickJumper: true,
          showTotal: (total) => `共 ${total} 条记录`
        }}
      />
      
      {/* 创建/编辑模态框 */}
      <Modal
        title={editingId ? "编辑学年" : "添加学年"}
        open={isModalVisible}
        onOk={handleOk}
        onCancel={handleCancel}
        width={600}
      >
        <Form
          form={form}
          layout="vertical"
        >
          <Form.Item
            name="name"
            label="学年名称"
            rules={[{ required: true, message: '请输入学年名称!' }]}
          >
            <Input placeholder="例如：2025-2026学年" />
          </Form.Item>
          
          <Form.Item
            name="dateRange"
            label="学年时间范围"
            rules={[{ required: true, message: '请选择学年时间范围!' }]}
          >
            <RangePicker style={{ width: '100%' }} />
          </Form.Item>
          
          <Form.Item
            name="status"
            label="状态"
            initialValue="planned"
          >
            <Select placeholder="请选择状态">
              <Option value="planned">计划中</Option>
              <Option value="active">当前学年</Option>
              <Option value="completed">已结束</Option>
            </Select>
          </Form.Item>
          
          <Form.Item
            name="description"
            label="描述"
          >
            <Input.TextArea placeholder="请输入学年描述" rows={3} />
          </Form.Item>
        </Form>
      </Modal>
    </div>
  )
}

export default SchoolYearManagement