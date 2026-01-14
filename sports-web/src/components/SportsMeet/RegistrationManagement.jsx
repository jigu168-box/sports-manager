import React, { useState, useEffect } from 'react'
import { Table, Button, Modal, Form, Select, Space, Typography, message, Card, Row, Col, Input, Spin } from 'antd'
import { PlusOutlined, EditOutlined, DeleteOutlined } from '@ant-design/icons'

const { Title, Text } = Typography
const { Option } = Select

const RegistrationManagement = () => {
  const [loading, setLoading] = useState(false)
  const [registrations, setRegistrations] = useState([])
  const [isModalVisible, setIsModalVisible] = useState(false)
  const [editingRecord, setEditingRecord] = useState(null)
  const [form] = Form.useForm()

  // 模拟数据
  const mockEvents = [
    { id: '1', name: '100米跑', category: '田径', gender: '男', status: '报名中' },
    { id: '2', name: '200米跑', category: '田径', gender: '女', status: '报名中' },
    { id: '3', name: '跳远', category: '田径', gender: '男女', status: '报名中' },
    { id: '4', name: '跳高', category: '田径', gender: '男女', status: '报名中' }
  ]

  const mockClasses = [
    { id: '1', name: '一年级1班', grade: '一年级' },
    { id: '2', name: '一年级2班', grade: '一年级' },
    { id: '3', name: '二年级1班', grade: '二年级' },
    { id: '4', name: '二年级2班', grade: '二年级' }
  ]

  const mockStudents = [
    { id: '1', name: '张三', classId: '1', className: '一年级1班', gender: '男', grade: '一年级' },
    { id: '2', name: '李四', classId: '1', className: '一年级1班', gender: '女', grade: '一年级' },
    { id: '3', name: '王五', classId: '2', className: '一年级2班', gender: '男', grade: '一年级' },
    { id: '4', name: '赵六', classId: '2', className: '一年级2班', gender: '女', grade: '一年级' }
  ]

  // 初始化数据
  useEffect(() => {
    const mockRegistrations = [
      {
        id: '1',
        eventId: '1',
        eventName: '100米跑',
        studentId: '1',
        studentName: '张三',
        className: '一年级1班',
        gender: '男',
        grade: '一年级',
        competitionNumber: '1111',
        status: '已报名',
        createdAt: '2026-01-08'
      },
      {
        id: '2',
        eventId: '2',
        eventName: '200米跑',
        studentId: '2',
        studentName: '李四',
        className: '一年级1班',
        gender: '女',
        createdAt: '2026-01-08',
        competitionNumber: '1122',
        status: '已报名'
      }
    ]
    setRegistrations(mockRegistrations)
;  }, []);

  // 显示添加/编辑模态框
  const showModal = (record = null) => {
    setEditingRecord(record)
    if (record) {
      form.setFieldsValue(record)
    } else {
      form.resetFields()
    }
    setIsModalVisible(true)
  }

  // 关闭模态框
  const handleCancel = () => {
    setIsModalVisible(false)
    setEditingRecord(null)
    form.resetFields()
  }

  // 提交表单
  const handleSubmit = async (values) => {
    try {
      setLoading(true)
      
      // 查找选中的项目和学生信息
      const event = mockEvents.find(e => e.id === values.eventId)
      const student = mockStudents.find(s => s.id === values.studentId)
      
      if (!event || !student) {
        message.error('项目或学生信息不存在')
        return
      }

      const newRegistration = {
        id: editingRecord ? editingRecord.id : Date.now().toString(),
        eventId: values.eventId,
        eventName: event.name,
        studentId: values.studentId,
        studentName: student.name,
        className: student.className,
        gender: student.gender,
        grade: student.grade,
        competitionNumber: values.competitionNumber || generateCompetitionNumber(student),
        status: '已报名',
        createdAt: editingRecord ? editingRecord.createdAt : new Date().toISOString().split('T')[0]
      }

      if (editingRecord) {
        // 更新
        setRegistrations(prev => 
          prev.map(item => item.id === editingRecord.id ? newRegistration : item)
        )
        message.success('更新成功')
      } else {
        // 添加
        setRegistrations(prev => [...prev, newRegistration])
        message.success('报名成功')
      }

      handleCancel()
    } catch (error) {
      message.error('操作失败')
    } finally {
      setLoading(false)
    }
  }

  // 删除报名
  const handleDelete = (id) => {
    Modal.confirm({
      title: '确认删除',
      content: '确定要删除这条报名记录吗？',
      okText: '确认',
      okType: 'danger',
      cancelText: '取消',
      onOk: () => {
        setRegistrations(prev => prev.filter(item => item.id !== id))
        message.success('删除成功')
      }
    })
  }

  // 生成比赛编号
  const generateCompetitionNumber = (student) => {
    const gradeMap = { '一年级': '1', '二年级': '2', '三年级': '3', '四年级': '4', '五年级': '5', '六年级': '6' }
    const gradeNum = gradeMap[student.grade] || '1'
    const classNum = student.className.match(/(\d+)班/)?.[1] || '1'
    const genderNum = student.gender === '男' ? '1' : '2'
    const sequence = Math.floor(Math.random() * 9) + 1
    return gradeNum + classNum + genderNum + sequence
  }

  // 表格列配置
  const columns = [
    {
      title: '序号',
      key: 'index',
      width: 60,
      render: (_, __, index) => index + 1
    },
    {
      title: '比赛编号',
      dataIndex: 'competitionNumber',
      key: 'competitionNumber',
      width: 100,
      render: (text) => (
        <span style={{ fontWeight: 'bold', color: '#1890ff' }}>
          {text || '-'}
        </span>
      )
    },
    {
      title: '项目名称',
      dataIndex: 'eventName',
      key: 'eventName',
      width: 120
    },
    {
      title: '学生姓名',
      dataIndex: 'studentName',
      key: 'studentName',
      width: 100
    },
    {
      title: '班级',
      dataIndex: 'className',
      key: 'className',
      width: 120
    },
    {
      title: '性别',
      dataIndex: 'gender',
      key: 'gender',
      width: 80
    },
    {
      title: '年级',
      dataIndex: 'grade',
      key: 'grade',
      width: 80
    },
    {
      title: '状态',
      dataIndex: 'status',
      key: 'status',
      width: 100
    },
    {
      title: '报名时间',
      dataIndex: 'createdAt',
      key: 'createdAt',
      width: 120
    },
    {
      title: '操作',
      key: 'action',
      width: 150,
      render: (_, record) => (
        <Space size="small">
          <Button 
            type="link" 
            icon={<EditOutlined />}
            onClick={() => showModal(record)}
          >
            编辑
          </Button>
          <Button 
            type="link" 
            danger 
            icon={<DeleteOutlined />}
            onClick={() => handleDelete(record.id)}
          >
            删除
          </Button>
        </Space>
      )
    }
  ]

  return (
    <div style={{ padding: '24px' }}>
      <div style={{ marginBottom: 16, display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <Title level={4} style={{ margin: 0 }}>报名管理</Title>
        <Button 
          type="primary" 
          icon={<PlusOutlined />}
          onClick={() => showModal()}
        >
          新增报名
        </Button>
      </div>

      {/* 统计卡片 */}
      <Row gutter={16} style={{ marginBottom: 24 }}>
        <Col span={6}>
          <Card>
            <div style={{ textAlign: 'center' }}>
              <div style={{ fontSize: '24px', fontWeight: 'bold', color: '#1890ff' }}>
                {registrations.items?.length || 0}
              </div>
              <div>总报名数</div>
            </div>
          </Card>
        </Col>
        <Col span={6}>
          <Card>
            <div style={{ textAlign: 'center' }}>
              <div style={{ fontSize: '24px', fontWeight: 'bold', color: '#52c41a' }}>
                {(registrations.items || []).filter(r => r.gender === '男').length}
              </div>
              <div>男生报名</div>
            </div>
          </Card>
        </Col>
        <Col span={6}>
          <Card>
            <div style={{ textAlign: 'center' }}>
              <div style={{ fontSize: '24px', fontWeight: 'bold', color: '#f5222d' }}>
                {(registrations.items || []).filter(r => r.gender === '女').length}
              </div>
              <div>女生报名</div>
            </div>
          </Card>
        </Col>
        <Col span={6}>
          <Card>
            <div style={{ textAlign: 'center' }}>
              <div style={{ fontSize: '24px', fontWeight: 'bold', color: '#faad14' }}>
                {mockEvents.length}
              </div>
              <div>开放项目</div>
            </div>
          </Card>
        </Col>
      </Row>

      {/* 报名列表 */}
      <Table
        columns={columns}
        dataSource={registrations.items || []}
        rowKey="id"
        bordered
        pagination={{
          pageSize: 10,
          showSizeChanger: true,
          showQuickJumper: true,
          showTotal: (total) => `共 ${total} 条记录`
        }}
      />

      {/* 添加/编辑模态框 */}
      <Modal
        title={editingRecord ? '编辑报名' : '新增报名'}
        open={isModalVisible}
        onOk={() => form.submit()}
        onCancel={handleCancel}
        confirmLoading={loading}
        width={600}
      >
        <Form
          form={form}
          layout="vertical"
          onFinish={handleSubmit}
        >
          <Row gutter={16}>
            <Col span={12}>
              <Form.Item
                name="eventId"
                label="选择项目"
                rules={[{ required: true, message: '请选择项目' }]}
              >
                <Select placeholder="请选择项目">
                  {mockEvents.map(event => (
                    <Option key={event.id} value={event.id}>
                      {event.name} ({event.gender})
                    </Option>
                  ))}
                </Select>
              </Form.Item>
            </Col>
            <Col span={12}>
              <Form.Item
                name="studentId"
                label="选择学生"
                rules={[{ required: true, message: '请选择学生' }]}
              >
                <Select placeholder="请选择学生">
                  {mockStudents.map(student => (
                    <Option key={student.id} value={student.id}>
                      {student.name} - {student.className}
                    </Option>
                  ))}
                </Select>
              </Form.Item>
            </Col>
          </Row>
          <Form.Item
            name="competitionNumber"
            label="比赛编号"
            rules={[
              { pattern: /^\d{4}$/, message: '编号必须为4位数字' }
            ]}
          >
            <Input placeholder="留空自动生成，或输入4位数字编号" />
          </Form.Item>
        </Form>
      </Modal>
    </div>
  )
}

;export default RegistrationManagement