import { useState, useEffect } from 'react'
import { Table, Button, Modal, Form, Input, Select, Space, Typography, message, Card, Row, Col, Tag } from 'antd'
import { EditOutlined, DeleteOutlined, PlusOutlined, SearchOutlined, ReloadOutlined, UserOutlined } from '@ant-design/icons'
import { useSelector, useDispatch } from 'react-redux'
import { fetchUsers, createUser, updateUser, deleteUser, resetUserPassword, toggleUserStatus, clearError } from '../store/dataSlice'

const { Title } = Typography
const { Option } = Select

const Users = () => {
  const [form] = Form.useForm()
  const [searchForm] = Form.useForm()
  const [isModalVisible, setIsModalVisible] = useState(false)
  const [editingId, setEditingId] = useState(null)
  const [searchParams, setSearchParams] = useState({})
  
  const dispatch = useDispatch()
  const { users, loading, error } = useSelector(state => state.data)
  
  // 初始化加载用户数据
  useEffect(() => {
    dispatch(fetchUsers())
  }, [dispatch])
  
  // 处理错误信息
  useEffect(() => {
    if (error) {
      message.error(error)
      dispatch(clearError())
    }
  }, [error, dispatch])
  
  // 搜索功能
  const handleSearch = () => {
    const values = searchForm.getFieldsValue()
    const params = {}
    
    // 过滤空值
    Object.keys(values).forEach(key => {
      if (values[key] !== undefined && values[key] !== null && values[key] !== '') {
        params[key] = values[key]
      }
    })
    
    setSearchParams(params)
    dispatch(fetchUsers(params))
  }
  
  // 重置搜索
  const handleReset = () => {
    searchForm.resetFields()
    setSearchParams({})
    dispatch(fetchUsers())
  }
  
  // 刷新数据
  const handleRefresh = () => {
    dispatch(fetchUsers(searchParams))
  }
  
  // 显示创建/编辑模态框
  const showModal = (record = null) => {
    if (record) {
      setEditingId(record.id)
      form.setFieldsValue(record)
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
  
  // 保存用户信息
  const handleOk = async () => {
    try {
      const values = await form.validateFields()
      
      if (editingId) {
        // 更新用户
        const result = await dispatch(updateUser({ id: editingId, data: values }))
        if (updateUser.fulfilled.match(result)) {
          message.success('用户更新成功')
          setIsModalVisible(false)
          setEditingId(null)
          form.resetFields()
          // 刷新用户列表
          dispatch(fetchUsers(searchParams))
        }
      } else {
        // 创建用户
        const result = await dispatch(createUser(values))
        if (createUser.fulfilled.match(result)) {
          message.success('用户创建成功')
          setIsModalVisible(false)
          form.resetFields()
          // 刷新用户列表
          dispatch(fetchUsers(searchParams))
        }
      }
    } catch (error) {
      console.error('保存用户信息失败:', error)
    }
  }
  
  // 删除用户
  const handleDelete = (id) => {
    Modal.confirm({
      title: '确认删除',
      content: '您确定要删除这个用户吗？删除后用户将被禁用但数据会保留。',
      okText: '确认',
      okType: 'danger',
      cancelText: '取消',
      onOk: async () => {
        try {
          const result = await dispatch(deleteUser(id))
          if (deleteUser.fulfilled.match(result)) {
            message.success('用户删除成功')
            // 刷新用户列表
            dispatch(fetchUsers(searchParams))
          }
        } catch (error) {
          console.error('删除用户失败:', error)
        }
      }
    })
  }
  
  // 重置密码
  const handleResetPassword = (record) => {
    Modal.confirm({
      title: '重置密码',
      content: `确定要重置用户 ${record.username} 的密码吗？系统将生成一个临时密码。`,
      okText: '确认',
      cancelText: '取消',
      onOk: async () => {
        try {
          const result = await dispatch(resetUserPassword({ userId: record.id }))
          if (resetUserPassword.fulfilled.match(result)) {
            const { temporary_password } = result.payload
            if (temporary_password) {
              Modal.info({
                title: '密码重置成功',
                content: (
                  <div>
                    <p>临时密码：<strong style={{ color: '#1890ff' }}>{temporary_password}</strong></p>
                    <p style={{ color: '#ff4d4f' }}>请妥善保管并及时通知用户修改密码</p>
                  </div>
                ),
                width: 400
              })
            } else {
              message.success('密码重置成功')
            }
          }
        } catch (error) {
          console.error('重置密码失败:', error)
        }
      }
    })
  }
  
  // 切换用户状态
  const handleToggleStatus = (record) => {
    const newStatus = record.status === 'active' ? 'inactive' : 'active'
    const action = newStatus === 'active' ? '启用' : '禁用'
    
    Modal.confirm({
      title: `${action}用户`,
      content: `确定要${action}用户 ${record.username} 吗？`,
      okText: '确认',
      cancelText: '取消',
      onOk: async () => {
        try {
          const result = await dispatch(toggleUserStatus({ userId: record.id, status: newStatus }))
          if (toggleUserStatus.fulfilled.match(result)) {
            message.success(result.payload.message)
            // 刷新用户列表
            dispatch(fetchUsers(searchParams))
          }
        } catch (error) {
          console.error('切换用户状态失败:', error)
        }
      }
    })
  }
  
  // 角色标签颜色
  const getRoleColor = (role) => {
    const colors = {
      'admin': 'red',
      'teacher': 'blue',
      'student': 'green',
      'parent': 'orange'
    }
    return colors[role] || 'default'
  }
  
  // 角色中文名
  const getRoleName = (role) => {
    const names = {
      'admin': '管理员',
      'teacher': '教师',
      'student': '学生',
      'parent': '家长'
    }
    return names[role] || role
  }
  
  // 表格列配置
  const columns = [
    {
      title: '用户名',
      dataIndex: 'username',
      key: 'username',
      width: 120
    },
    {
      title: '姓名',
      dataIndex: 'real_name',
      key: 'real_name',
      width: 100
    },
    {
      title: '邮箱',
      dataIndex: 'email',
      key: 'email',
      width: 200,
      render: (email) => email || '-'
    },
    {
      title: '角色',
      dataIndex: 'role',
      key: 'role',
      width: 100,
      render: (role) => (
        <Tag color={getRoleColor(role)}>
          {getRoleName(role)}
        </Tag>
      )
    },
    {
      title: '状态',
      dataIndex: 'status',
      key: 'status',
      width: 100,
      render: (status) => (
        <Tag color={status === 'active' ? 'green' : 'red'}>
          {status === 'active' ? '正常' : '禁用'}
        </Tag>
      )
    },
    {
      title: '最后登录',
      dataIndex: 'last_login_at',
      key: 'last_login_at',
      width: 150,
      render: (date) => date ? new Date(date).toLocaleString() : '从未登录'
    },
    {
      title: '创建时间',
      dataIndex: 'created_at',
      key: 'created_at',
      width: 150,
      render: (date) => date ? new Date(date).toLocaleDateString() : '-'
    },
    {
      title: '操作',
      key: 'action',
      width: 200,
      render: (_, record) => (
        <Space size="small">
          <Button type="link" size="small" icon={<EditOutlined />} onClick={() => showModal(record)}>
            编辑
          </Button>
          <Button 
            type="link" 
            size="small" 
            onClick={() => handleResetPassword(record)}
          >
            重置密码
          </Button>
          <Button 
            type="link" 
            size="small" 
            onClick={() => handleToggleStatus(record)}
          >
            {record.status === 'active' ? '禁用' : '启用'}
          </Button>
          <Button 
            type="link" 
            size="small" 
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
    <div className="page-container fade-in-up">
      <div className="page-header">
        <h1 className="page-title">用户管理</h1>
        <p className="page-description">管理系统用户账户和权限</p>
      </div>
      
      <div className="page-content">
        {/* 搜索区域 */}
        <div className="search-container">
          <Form
            form={searchForm}
            layout="horizontal"
            className="enhanced-form"
          >
            <Row gutter={[16, 16]} align="middle">
              <Col>
                <Form.Item name="username" label="用户名" style={{ marginBottom: 0 }}>
                  <Input placeholder="用户名" allowClear style={{ width: 150 }} />
                </Form.Item>
              </Col>
              <Col>
                <Form.Item name="fullName" label="姓名" style={{ marginBottom: 0 }}>
                  <Input placeholder="真实姓名" allowClear style={{ width: 150 }} />
                </Form.Item>
              </Col>
              <Col>
                <Form.Item name="role" label="角色" style={{ marginBottom: 0 }}>
                  <Select placeholder="角色" allowClear style={{ width: 120 }}>
                    <Option value="admin">管理员</Option>
                    <Option value="teacher">教师</Option>
                    <Option value="student">学生</Option>
                    <Option value="parent">家长</Option>
                  </Select>
                </Form.Item>
              </Col>
              <Col>
                <Form.Item name="isActive" label="状态" style={{ marginBottom: 0 }}>
                  <Select placeholder="状态" allowClear style={{ width: 100 }}>
                    <Option value={true}>正常</Option>
                    <Option value={false}>禁用</Option>
                  </Select>
                </Form.Item>
              </Col>
              <Col>
                <Space>
                  <Button type="primary" icon={<SearchOutlined />} onClick={handleSearch}>
                    搜索
                  </Button>
                  <Button onClick={handleReset}>
                    重置
                  </Button>
                  <Button icon={<ReloadOutlined />} onClick={handleRefresh}>
                    刷新
                  </Button>
                </Space>
              </Col>
            </Row>
          </Form>
        </div>
        
        {/* 操作区域 */}
        <div className="action-buttons">
          <Space>
            <Button type="primary" icon={<PlusOutlined />} onClick={() => showModal()}>
              添加用户
            </Button>
          </Space>
          <div style={{ color: '#8c8c8c', fontSize: 14 }}>
            共 {users.total} 个用户
          </div>
        </div>
        
        {/* 用户列表 */}
        <div className="enhanced-table">
          <Table
            columns={columns}
            dataSource={users.items}
            rowKey="id"
            loading={users.loading || loading}
            pagination={{
              current: users.page,
              pageSize: users.pageSize,
              total: users.total,
              showSizeChanger: true,
              showQuickJumper: true,
              showTotal: (total) => `共 ${total} 条记录`,
              onChange: (page, pageSize) => {
                dispatch(fetchUsers({ ...searchParams, page, page_size: pageSize }))
              }
            }}
            scroll={{ x: 1200, y: 'calc(100vh - 500px)' }}
          />
        </div>
      </div>
      
      {/* 创建/编辑模态框 */}
      <Modal
        title={editingId ? "编辑用户" : "添加用户"}
        open={isModalVisible}
        onOk={handleOk}
        onCancel={handleCancel}
        width={600}
        confirmLoading={loading}
        className="enhanced-modal"
      >
        <Form
          form={form}
          layout="vertical"
          className="enhanced-form"
        >
          <Row gutter={16}>
            <Col span={12}>
              <Form.Item
                name="username"
                label="用户名"
                rules={[
                  { required: true, message: '请输入用户名!' },
                  { min: 3, message: '用户名至少3个字符!' }
                ]}
              >
                <Input placeholder="请输入用户名" />
              </Form.Item>
            </Col>
            <Col span={12}>
              <Form.Item
                name="real_name"
                label="真实姓名"
                rules={[{ required: true, message: '请输入真实姓名!' }]}
              >
                <Input placeholder="请输入真实姓名" />
              </Form.Item>
            </Col>
          </Row>
          
          <Row gutter={16}>
            <Col span={12}>
              <Form.Item
                name="email"
                label="邮箱"
                rules={[
                  { required: true, message: '请输入邮箱!' },
                  { type: 'email', message: '请输入有效的邮箱地址!' }
                ]}
              >
                <Input placeholder="请输入邮箱" />
              </Form.Item>
            </Col>
            <Col span={12}>
              <Form.Item
                name="phone"
                label="手机号"
              >
                <Input placeholder="请输入手机号" />
              </Form.Item>
            </Col>
          </Row>
          
          {!editingId && (
            <Row gutter={16}>
              <Col span={12}>
                <Form.Item
                  name="password"
                  label="密码"
                  rules={[
                    { required: true, message: '请输入密码!' },
                    { min: 6, message: '密码至少6个字符!' }
                  ]}
                >
                  <Input.Password placeholder="请输入密码" />
                </Form.Item>
              </Col>
              <Col span={12}>
                <Form.Item
                  name="confirmPassword"
                  label="确认密码"
                  dependencies={['password']}
                  rules={[
                    { required: true, message: '请确认密码!' },
                    ({ getFieldValue }) => ({
                      validator(_, value) {
                        if (!value || getFieldValue('password') === value) {
                          return Promise.resolve()
                        }
                        return Promise.reject(new Error('两次输入的密码不一致!'))
                      }
                    })
                  ]}
                >
                  <Input.Password placeholder="请再次输入密码" />
                </Form.Item>
              </Col>
            </Row>
          )}
          
          <Row gutter={16}>
            <Col span={12}>
              <Form.Item
                name="role"
                label="角色"
                rules={[{ required: true, message: '请选择角色!' }]}
              >
                <Select placeholder="请选择角色">
                  <Option value="admin">管理员</Option>
                  <Option value="teacher">教师</Option>
                  <Option value="student">学生</Option>
                  <Option value="parent">家长</Option>
                </Select>
              </Form.Item>
            </Col>
            <Col span={12}>
              <Form.Item
                name="department"
                label="部门"
              >
                <Input placeholder="请输入部门" />
              </Form.Item>
            </Col>
          </Row>
          
          <Form.Item
            name="isActive"
            label="状态"
            initialValue={true}
          >
            <Select placeholder="请选择状态">
              <Option value={true}>正常</Option>
              <Option value={false}>禁用</Option>
            </Select>
          </Form.Item>
        </Form>
      </Modal>
    </div>
  )
}

export default Users