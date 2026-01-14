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
  Tag,
  Popconfirm,
  message,
  Row,
  Col,
  DatePicker,
  Upload,
  Divider,
  Badge,
  Tooltip
} from 'antd'
import { 
  PlusOutlined, 
  EditOutlined, 
  DeleteOutlined, 
  SearchOutlined,
  CheckOutlined,
  CloseOutlined,
  UploadOutlined,
  DownloadOutlined,
  UserOutlined
} from '@ant-design/icons'
import { useSelector, useDispatch } from 'react-redux'
import { 
  addRegistration, 
  updateRegistration, 
  deleteRegistration,
  batchAddRegistrations,
  batchRemoveRegistrations
} from '../../../store/sportsMeetSlice'

const { Option } = Select
const { Search } = Input
const { RangePicker } = DatePicker

const RegistrationTable = () => {
  const dispatch = useDispatch()
  const { registrations = { items: [] }, events = { items: [] }, currentSportsMeet, athletes } = useSelector(state => state.sportsMeet || {})
  const { students } = useSelector(state => state.data)
  
  const [form] = Form.useForm()
  const [isModalVisible, setIsModalVisible] = useState(false)
  const [editingRegistration, setEditingRegistration] = useState(null)
  const [searchText, setSearchText] = useState('')
  const [filteredRegistrations, setFilteredRegistrations] = useState(registrations)
  const [selectedRowKeys, setSelectedRowKeys] = useState([])
  const [filters, setFilters] = useState({
    eventId: '',
    status: '',
    grade: '',
    gender: ''
  })

  // 状态选项
  const statusOptions = [
    { label: '待审核', value: '待审核', color: 'processing' },
    { label: '已通过', value: '已通过', color: 'success' },
    { label: '已拒绝', value: '已拒绝', color: 'error' }
  ]

  // 年级选项
  const gradeOptions = [
    '一年级', '二年级', '三年级', '四年级', '五年级', '六年级',
    '初一', '初二', '初三', '高一', '高二', '高三'
  ]

  useEffect(() => {
    filterRegistrations()
;  }, [registrations, searchText, filters]);

  const filterRegistrations = () => {
    let filtered = registrations

    // 搜索过滤
    if (searchText) {
      filtered = filtered.filter(reg => 
        reg.studentName.toLowerCase().includes(searchText.toLowerCase()) ||
        reg.athleteNumber.toLowerCase().includes(searchText.toLowerCase()) ||
        reg.className.toLowerCase().includes(searchText.toLowerCase())
      )
    }

    // 项目过滤
    if (filters.eventId) {
      filtered = filtered.filter(reg => reg.eventId === filters.eventId)
    }

    // 状态过滤
    if (filters.status) {
      filtered = filtered.filter(reg => reg.status === filters.status)
    }

    // 年级过滤
    if (filters.grade) {
      filtered = filtered.filter(reg => reg.grade === filters.grade)
    }

    // 性别过滤
    if (filters.gender) {
      filtered = filtered.filter(reg => reg.gender === filters.gender)
    }

    setFilteredRegistrations(filtered)
  }

  const handleAdd = () => {
    setEditingRegistration(null)
    form.resetFields()
    setIsModalVisible(true)
  }

  const handleEdit = (record) => {
    setEditingRegistration(record)
    form.setFieldsValue({
      ...record,
      registrationTime: record.registrationTime ? moment(record.registrationTime) : null
    })
    setIsModalVisible(true)
  }

  const handleDelete = (id) => {
    dispatch(deleteRegistration(id))
    message.success('删除成功')
  }

  const handleBatchDelete = () => {
    if (selectedRowKeys.length === 0) {
      message.warning('请选择要删除的记录')
      return
    }
    
    Modal.confirm({
      title: '批量删除确认',
      content: `确定要删除选中的 ${selectedRowKeys.length} 条报名记录吗？`,
      onOk: () => {
        dispatch(batchRemoveRegistrations(selectedRowKeys))
        setSelectedRowKeys([])
        message.success('批量删除成功')
      }
    })
  }

  const handleApprove = (record) => {
    const updatedRecord = {
      ...record,
      status: '已通过',
      reviewedBy: '管理员', // 实际应用中应该从用户信息获取
      reviewedTime: new Date().toISOString()
    }
    dispatch(updateRegistration(updatedRecord))
    message.success('审核通过')
  }

  const handleReject = (record) => {
    const updatedRecord = {
      ...record,
      status: '已拒绝',
      reviewedBy: '管理员',
      reviewedTime: new Date().toISOString()
    }
    dispatch(updateRegistration(updatedRecord))
    message.success('审核拒绝')
  }

  const handleBatchApprove = () => {
    if (selectedRowKeys.length === 0) {
      message.warning('请选择要审核的记录')
      return
    }

    const selectedRegistrations = (registrations?.items || []).filter(reg => 
      selectedRowKeys.includes(reg.id) && reg.status === '待审核'
    )

    if (selectedRegistrations.length === 0) {
      message.warning('没有可审核的记录')
      return
    }

    Modal.confirm({
      title: '批量审核确认',
      content: `确定要通过选中的 ${selectedRegistrations.length} 条报名记录吗？`,
      onOk: () => {
        selectedRegistrations.forEach(reg => {
          const updatedRecord = {
            ...reg,
            status: '已通过',
            reviewedBy: '管理员',
            reviewedTime: new Date().toISOString()
          }
          dispatch(updateRegistration(updatedRecord))
        })
        setSelectedRowKeys([])
        message.success('批量审核成功')
      }
    })
  }

  const handleSubmit = async () => {
    try {
      const values = await form.validateFields()
      
      // 查找选中的学生信息
      const selectedStudent = students.items.find(s => s.id === values.studentId)
      if (!selectedStudent) {
        message.error('学生信息不存在')
        return
      }

      // 生成运动员号码
      const athleteNumber = generateAthleteNumber(selectedStudent)
      
      const registrationData = {
        ...values,
        id: editingRegistration ? editingRegistration.id : Date.now().toString(),
        sportsMeetId: currentSportsMeet?.id || '1',
        studentName: selectedStudent.name,
        grade: selectedStudent.grade,
        className: selectedStudent.className,
        gender: selectedStudent.gender,
        athleteNumber,
        registrationTime: new Date().toISOString(),
        status: editingRegistration ? editingRegistration.status : '待审核',
        createdAt: editingRegistration ? editingRegistration.createdAt : new Date().toISOString(),
        updatedAt: new Date().toISOString()
      }

      if (editingRegistration) {
        dispatch(updateRegistration(registrationData))
        message.success('更新成功')
      } else {
        dispatch(addRegistration(registrationData))
        message.success('报名成功')
      }

      setIsModalVisible(false)
      form.resetFields()
    } catch (error) {
      console.error('表单验证失败:', error)
    }
  }

  // 生成运动员号码
  const generateAthleteNumber = (student) => {
    // 简单的编号生成逻辑，实际应用中可能更复杂
    const gradeCode = student.grade.replace(/[^0-9]/g, '') || '0'
    const classCode = student.className.replace(/[^0-9]/g, '') || '0'
    const genderCode = student.gender === '男' ? '1' : '2'
    const sequence = (registrations?.items?.length || 0 + 1).toString().padStart(2, '0')
    
    return `${gradeCode}${classCode}${genderCode}${sequence}`
  }

  const getEventName = (eventId) => {
    const event = (events?.items || []).find(e => e.id === eventId)
    return event ? event.name : '未知项目'
  }

  const columns = [
    {
      title: '运动员号码',
      dataIndex: 'athleteNumber',
      key: 'athleteNumber',
      width: 120,
      render: (text) => <Badge count={text} style={{ backgroundColor: '#52c41a' }} />
    },
    {
      title: '学生姓名',
      dataIndex: 'studentName',
      key: 'studentName',
      width: 100,
      render: (text) => (
        <Space>
          <UserOutlined />
          <strong>{text}</strong>
        </Space>
      )
    },
    {
      title: '年级班级',
      key: 'gradeClass',
      width: 120,
      render: (_, record) => (
        <div>
          <div>{record.grade}</div>
          <div style={{ fontSize: '12px', color: '#666' }}>{record.className}</div>
        </div>
      )
    },
    {
      title: '性别',
      dataIndex: 'gender',
      key: 'gender',
      width: 60,
      render: (gender) => (
        <Tag color={gender === '男' ? 'blue' : 'pink'}>
          {gender}
        </Tag>
      )
    },
    {
      title: '报名项目',
      dataIndex: 'eventId',
      key: 'eventId',
      width: 150,
      render: (eventId) => (
        <Tag color="purple">{getEventName(eventId)}</Tag>
      )
    },
    {
      title: '报名时间',
      dataIndex: 'registrationTime',
      key: 'registrationTime',
      width: 120,
      render: (time) => time ? new Date(time).toLocaleDateString() : '-'
    },
    {
      title: '状态',
      dataIndex: 'status',
      key: 'status',
      width: 100,
      render: (status) => {
        const statusConfig = statusOptions.find(s => s.value === status)
        return (
          <Tag color={statusConfig?.color || 'default'}>
            {status}
          </Tag>
        )
      }
    },
    {
      title: '审核信息',
      key: 'review',
      width: 120,
      render: (_, record) => (
        record.reviewedBy ? (
          <Tooltip title={`审核时间: ${record.reviewedTime ? new Date(record.reviewedTime).toLocaleString() : '-'}`}>
            <div style={{ fontSize: '12px', color: '#666' }}>
              审核人: {record.reviewedBy}
            </div>
          </Tooltip>
        ) : '-'
      )
    },
    {
      title: '操作',
      key: 'action',
      width: 200,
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
          
          {record.status === '待审核' && (
            <>
              <Button 
                type="link" 
                icon={<CheckOutlined />} 
                onClick={() => handleApprove(record)}
                size="small"
                style={{ color: '#52c41a' }}
              >
                通过
              </Button>
              <Button 
                type="link" 
                icon={<CloseOutlined />} 
                onClick={() => handleReject(record)}
                size="small"
                danger
              >
                拒绝
              </Button>
            </>
          )}
          
          <Popconfirm
            title="确定要删除这条报名记录吗？"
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

  const rowSelection = {
    selectedRowKeys,
    onChange: setSelectedRowKeys,
    getCheckboxProps: (record) => ({
      disabled: false,
      name: record.studentName,
    }),
  }

  return (
    <div>
      <Card 
        title="报名管理" 
        extra={
          <Space>
            <Button 
              type="primary" 
              icon={<PlusOutlined />} 
              onClick={handleAdd}
            >
              添加报名
            </Button>
            <Button 
              icon={<UploadOutlined />}
              onClick={() => message.info('批量导入功能开发中')}
            >
              批量导入
            </Button>
          </Space>
        }
      >
        {/* 搜索和过滤 */}
        <Row gutter={16} style={{ marginBottom: 16 }}>
          <Col xs={24} sm={8} md={6}>
            <Search
              placeholder="搜索学生姓名、号码或班级"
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
              onChange={(value) => setFilters(prev => ({ ...prev, eventId: value }))}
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
              placeholder="审核状态"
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
          <Col xs={24} sm={8} md={4}>
            <Select
              placeholder="年级"
              allowClear
              style={{ width: '100%' }}
              onChange={(value) => setFilters(prev => ({ ...prev, grade: value }))}
            >
              {gradeOptions.map(grade => (
                <Option key={grade} value={grade}>
                  {grade}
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
              <Option value="男">男</Option>
              <Option value="女">女</Option>
            </Select>
          </Col>
        </Row>

        {/* 批量操作 */}
        {selectedRowKeys.length > 0 && (
          <div style={{ marginBottom: 16, padding: 8, background: '#f0f2f5', borderRadius: 4 }}>
            <Space>
              <span>已选择 {selectedRowKeys.length} 项</span>
              <Button 
                type="primary" 
                size="small"
                icon={<CheckOutlined />}
                onClick={handleBatchApprove}
              >
                批量通过
              </Button>
              <Button 
                danger 
                size="small"
                icon={<DeleteOutlined />}
                onClick={handleBatchDelete}
              >
                批量删除
              </Button>
            </Space>
          </div>
        )}

        <Table
          columns={columns}
          dataSource={filteredRegistrations}
          rowKey="id"
          rowSelection={rowSelection}
          pagination={{
            total: filteredRegistrations.length,
            pageSize: 10,
            showSizeChanger: true,
            showQuickJumper: true,
            showTotal: (total) => `共 ${total} 条记录`
          }}
          scroll={{ x: 1200 }}
        />
      </Card>

      {/* 添加/编辑报名模态框 */}
      <Modal
        title={editingRegistration ? '编辑报名' : '添加报名'}
        open={isModalVisible}
        onOk={handleSubmit}
        onCancel={() => {
          setIsModalVisible(false)
          form.resetFields()
        }}
        width={500}
        okText="确定"
        cancelText="取消"
      >
        <Form
          form={form}
          layout="vertical"
        >
          <Form.Item
            name="studentId"
            label="选择学生"
            rules={[{ required: true, message: '请选择学生' }]}
          >
            <Select
              placeholder="请选择学生"
              showSearch
              filterOption={(input, option) =>
                option.children.toLowerCase().indexOf(input.toLowerCase()) >= 0
              }
            >
              {students.items.map(student => (
                <Option key={student.id} value={student.id}>
                  {student.name} - {student.grade} {student.className}
                </Option>
              ))}
            </Select>
          </Form.Item>

          <Form.Item
            name="eventId"
            label="报名项目"
            rules={[{ required: true, message: '请选择报名项目' }]}
          >
            <Select placeholder="请选择报名项目">
              {(events?.items || []).filter(event => event.status === '报名中').map(event => (
                <Option key={event.id} value={event.id}>
                  {event.name} ({event.category} - {event.gender})
                </Option>
              ))}
            </Select>
          </Form.Item>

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

;export default RegistrationTable