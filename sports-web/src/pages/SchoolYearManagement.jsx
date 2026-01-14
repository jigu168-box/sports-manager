import React, { useState } from 'react'
import { Table, Button, Modal, Form, Input, DatePicker, Select, Space, message, Card, Row, Col, Tag, Statistic } from 'antd'
import { EditOutlined, DeleteOutlined, PlusOutlined, CalendarOutlined } from '@ant-design/icons'
import dayjs from 'dayjs'

const { Option } = Select
const { RangePicker } = DatePicker

const SchoolYearManagement = () => {
  const [form] = Form.useForm()
  const [isModalVisible, setIsModalVisible] = useState(false)
  const [editingId, setEditingId] = useState(null)
  const [schoolYears, setSchoolYears] = useState([
    { id: 1, name: '2025-2026学年', startDate: '2025-09-01', endDate: '2026-07-31', status: 'active', description: '当前学年', createdAt: '2025-08-01' },
    { id: 2, name: '2024-2025学年', startDate: '2024-09-01', endDate: '2025-07-31', status: 'completed', description: '已结束学年', createdAt: '2024-08-01' },
    { id: 3, name: '2026-2027学年', startDate: '2026-09-01', endDate: '2027-07-31', status: 'planned', description: '计划中学年', createdAt: '2026-01-01' }
  ])
  
  const showModal = (record = null) => {
    if (record) {
      setEditingId(record.id)
      form.setFieldsValue({ ...record, dateRange: [dayjs(record.startDate), dayjs(record.endDate)] })
    } else {
      setEditingId(null)
      form.resetFields()
    }
    setIsModalVisible(true)
  }
  
  const handleCancel = () => {
    setIsModalVisible(false)
    setEditingId(null)
    form.resetFields()
  }
  
  const handleOk = () => {
    form.validateFields().then(values => {
      const data = {
        name: values.name,
        startDate: values.dateRange[0].format('YYYY-MM-DD'),
        endDate: values.dateRange[1].format('YYYY-MM-DD'),
        status: values.status,
        description: values.description || ''
      }
      
      if (editingId) {
        setSchoolYears(prev => prev.map(item => item.id === editingId ? { ...item, ...data } : item))
        message.success('更新成功')
      } else {
        setSchoolYears(prev => [{ ...data, id: Date.now(), createdAt: dayjs().format('YYYY-MM-DD') }, ...prev])
        message.success('创建成功')
      }
      handleCancel()
    })
  }
  
  const handleDelete = (id) => {
    Modal.confirm({
      title: '确认删除',
      content: '确定要删除这个学年吗？',
      okType: 'danger',
      onOk: () => {
        setSchoolYears(prev => prev.filter(item => item.id !== id))
        message.success('删除成功')
      }
    })
  }
  
  const setCurrentYear = (id) => {
    Modal.confirm({
      title: '设置当前学年',
      content: '确定要将此学年设置为当前学年吗？',
      onOk: () => {
        setSchoolYears(prev => prev.map(item => ({
          ...item,
          status: item.id === id ? 'active' : item.status === 'active' ? 'completed' : item.status
        })))
        message.success('设置成功')
      }
    })
  }
  
  const getStatusTag = (status) => {
    const config = {
      active: { color: 'green', text: '当前学年' },
      completed: { color: 'default', text: '已结束' },
      planned: { color: 'blue', text: '计划中' }
    }[status] || { color: 'default', text: status }
    return <Tag color={config.color}>{config.text}</Tag>
  }
  
  const columns = [
    { title: '学年名称', dataIndex: 'name', key: 'name', width: 140 },
    { title: '开始日期', dataIndex: 'startDate', key: 'startDate', width: 110 },
    { title: '结束日期', dataIndex: 'endDate', key: 'endDate', width: 110 },
    { title: '状态', dataIndex: 'status', key: 'status', width: 100, render: getStatusTag },
    { title: '描述', dataIndex: 'description', key: 'description', ellipsis: true },
    {
      title: '操作', key: 'action', width: 180, fixed: 'right',
      render: (_, record) => (
        <Space size="small">
          <Button type="link" size="small" icon={<EditOutlined />} onClick={() => showModal(record)}>编辑</Button>
          {record.status !== 'active' && <Button type="link" size="small" onClick={() => setCurrentYear(record.id)}>设为当前</Button>}
          <Button type="link" size="small" danger icon={<DeleteOutlined />} onClick={() => handleDelete(record.id)}>删除</Button>
        </Space>
      )
    }
  ]
  
  const activeYear = schoolYears.find(y => y.status === 'active')
  const completedCount = schoolYears.filter(y => y.status === 'completed').length
  const plannedCount = schoolYears.filter(y => y.status === 'planned').length
  
  return (
    <div style={{ display: 'flex', flexDirection: 'column', height: '100%', padding: '16px', overflow: 'hidden' }}>
      {/* 页面标题 */}
      <div style={{ marginBottom: '16px', flexShrink: 0 }}>
        <h1 style={{ margin: 0, fontSize: '20px', fontWeight: 'bold' }}>
          <CalendarOutlined style={{ marginRight: '8px' }} />
          学年管理
        </h1>
      </div>
      
      {/* 统计信息 */}
      <Row gutter={16} style={{ marginBottom: '16px', flexShrink: 0 }}>
        <Col xs={12} sm={6}>
          <Card size="small"><Statistic title="当前学年" value={activeYear?.name || '未设置'} valueStyle={{ fontSize: '16px', color: '#52c41a' }} /></Card>
        </Col>
        <Col xs={12} sm={6}>
          <Card size="small"><Statistic title="学年总数" value={schoolYears.length} /></Card>
        </Col>
        <Col xs={12} sm={6}>
          <Card size="small"><Statistic title="已结束" value={completedCount} valueStyle={{ color: '#999' }} /></Card>
        </Col>
        <Col xs={12} sm={6}>
          <Card size="small"><Statistic title="计划中" value={plannedCount} valueStyle={{ color: '#1890ff' }} /></Card>
        </Col>
      </Row>
      
      {/* 操作区域 */}
      <Card size="small" style={{ marginBottom: '16px', flexShrink: 0 }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <Button type="primary" icon={<PlusOutlined />} onClick={() => showModal()}>添加学年</Button>
          <span style={{ color: '#666' }}>共 {schoolYears.length} 个学年</span>
        </div>
      </Card>
      
      {/* 学年列表 */}
      <Card size="small" style={{ flex: 1, display: 'flex', flexDirection: 'column', overflow: 'hidden' }} bodyStyle={{ flex: 1, overflow: 'hidden', padding: 0 }}>
        <Table
          columns={columns}
          dataSource={schoolYears}
          rowKey="id"
          size="small"
          pagination={{ pageSize: 10, showTotal: (total) => `共 ${total} 条`, size: 'small' }}
          scroll={{ x: 700 }}
        />
      </Card>
      
      {/* 模态框 */}
      <Modal title={editingId ? "编辑学年" : "添加学年"} open={isModalVisible} onOk={handleOk} onCancel={handleCancel} width={500}>
        <Form form={form} layout="vertical">
          <Form.Item name="name" label="学年名称" rules={[{ required: true, message: '请输入学年名称' }]}>
            <Input placeholder="例如：2025-2026学年" />
          </Form.Item>
          <Form.Item name="dateRange" label="学年时间范围" rules={[{ required: true, message: '请选择时间范围' }]}>
            <RangePicker style={{ width: '100%' }} />
          </Form.Item>
          <Form.Item name="status" label="状态" initialValue="planned">
            <Select>
              <Option value="planned">计划中</Option>
              <Option value="active">当前学年</Option>
              <Option value="completed">已结束</Option>
            </Select>
          </Form.Item>
          <Form.Item name="description" label="描述">
            <Input.TextArea placeholder="学年描述" rows={2} />
          </Form.Item>
        </Form>
      </Modal>
    </div>
  )
}

export default SchoolYearManagement
