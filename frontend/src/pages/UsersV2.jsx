// 用户管理V2页面 - 完整的CRUD功能
import React, { useEffect, useState } from 'react'
import { useDispatch, useSelector } from 'react-redux'
import {
  Table, Button, Space, Card, message, Modal, Form, Input, Select,
  Popconfirm, Tag, Tooltip, Row, Col, Statistic, Alert, Switch
} from 'antd'
import {
  UserOutlined, PlusOutlined, EditOutlined, DeleteOutlined,
  ReloadOutlined, SearchOutlined, SettingOutlined, ApiOutlined
} from '@ant-design/icons'

// V2 Redux actions
import {
  fetchUsersV2, createUserV2, updateUserV2, deleteUserV2,
  updateUserRoleV2, toggleUserStatusV2, setSelectedUser, clearUsersError
} from '../store/adminSliceV2'

const { Option } = Select

const UsersV2 = () => {
  const dispatch = useDispatch()
  const { users, loading, error, selectedUser } = useSelector(state => state.adminV2)
  const authV2 = useSelector(state => state.authV2)
  
  // 本地状态
  const [isModalVisible, setIsModalVisible] = useState(false)
  const [modalType, setModalType] = useState('create') // 'create' | 'edit'
  const [searchText, setSearchText] = useState('')
  const [filterRole, setFilterRole] = useState('')
  const [filterStatus, setFilterStatus] = useState('')
  const [form] = Form.useForm()

  console.log('UsersV2 - users:', users)
  console.log('UsersV2 - loading:', loading)
  console.log('UsersV2 - error:', error)

  // 获取用户列表
  const fetchUsers = (params = {}) => {
    const searchParams = {
      page: users.page || 1,
      page_size: users.pageSize || 10,
      ...params
    }
    
    if (searchText) {
      searchParams.search = searchText
    }
    if (filterRole) {
      searchParams.role = filterRole
    }
    if (filterStatus) {
      searchParams.status = filterStatus
    }
    
    console.log('获取用户列表，参数:', searchParams)
    dispatch(fetchUsersV2(searchParams))
  }

  // 初始加载
  useEffect(() => {
    fetchUsers()
  }, [])

  // 错误处理
  useEffect(() => {
    if (error) {
      message.error(`操作失败: ${error}`)
      dispatch(clearUsersError())
    }
  }, [error, dispatch])

  // 表格列定义
  const columns = [
    {
      title: 'ID',
      dataIndex: 'id',
      key: 'id',
      width: 80,
      sorter: true
    },
    {
      title: '用户名',
      dataIndex: 'username',
      key: 'username',
      render: (text, record) => (
        <Space>
          <UserOutlined />
          <span>{text}</span>
          {record.id === authV2.user?.id && <Tag color="blue">当前用户</Tag>}
        </Space>
      )
    },
    {
      title: '真实姓名',
      dataIndex: 'real_name',
      key: 'real_name',
      render: (text) => text || <span style={{ color: '#ccc' }}>未设置</span>
    },
    {
      title: '邮箱',
      dataIndex: 'email',
      key: 'email',
      render: (text) => text || <span style={{ color: '#ccc' }}>未设置</span>
    },
    {
      title: '角色',
      dataIndex: 'role',
      key: 'role',
      render: (role) => {
        const roleConfig = {
          admin: { color: 'red', text: '管理员' },
          teacher: { color: 'blue', text: '教师' },
          student: { color: 'green', text: '学生' }
        }
        const config = roleConfig[role] || { color: 'default', text: role }
        return <Tag color={config.color}>{config.text}</Tag>
      },
      filters: [
        { text: '管理员', value: 'admin' },
        { text: '教师', value: 'teacher' },
        { text: '学生', value: 'student' }
      ]
    },
    {
      title: '状态',
      dataIndex: 'status',
      key: 'status',
      render: (status, record) => {
        const isActive = status === 'active'
        return (
          <Switch
            checked={isActive}
            onChange={(checked) => handleToggleStatus(record.id, checked ? 'active' : 'inactive')}
            checkedChildren="启用"
            unCheckedChildren="禁用"
            loading={loading}
            disabled={record.id === authV2.user?.id} // 不能禁用自己
          />
        )
      },
      filters: [
        { text: '启用', value: 'active' },
        { text: '禁用', value: 'inactive' }
      ]
    },
    {
      title: '最后登录',
      dataIndex: 'last_login_at',
      key: 'last_login_at',
      render: (time) => {
        if (!time) return <span style={{ color: '#ccc' }}>从未登录</span>
        return new Date(time).toLocaleDateString()
      }
    },
    {
      title: '创建时间',
      dataIndex: 'created_at',
      key: 'created_at',
      render: (time) => new Date(time).toLocaleDateString()
    },
    {
      title: '操作',
      key: 'actions',
      width: 200,
      render: (_, record) => (
        <Space>
          <Tooltip title="编辑用户">
            <Button
              type="link"
              icon={<EditOutlined />}
              onClick={() => handleEdit(record)}
              size="small"
            >
              编辑
            </Button>
          </Tooltip>
          
          <Tooltip title="删除用户">
            <Popconfirm
              title="确定要删除这个用户吗？"
              description="删除后无法恢复，请谨慎操作。"
              onConfirm={() => handleDelete(record.id)}
              okText="确定"
              cancelText="取消"
              disabled={record.id === authV2.user?.id} // 不能删除自己
            >
              <Button
                type="link"
                danger
                icon={<DeleteOutlined />}
                size="small"
                disabled={record.id === authV2.user?.id}
              >
                删除
              </Button>
            </Popconfirm>
          </Tooltip>
        </Space>
      )
    }
  ]

  // 处理创建用户
  const handleCreate = () => {
    setModalType('create')
    setIsModalVisible(true)
    form.resetFields()
  }

  // 处理编辑用户
  const handleEdit = (record) => {
    setModalType('edit')
    setIsModalVisible(true)
    dispatch(setSelectedUser(record))
    form.setFieldsValue({
      username: record.username,
      real_name: record.real_name,
      email: record.email,
      role: record.role,
      status: record.status
    })
  }

  // 处理删除用户
  const handleDelete = async (userId) => {
    try {
      await dispatch(deleteUserV2(userId)).unwrap()
      message.success('用户删除成功')
      fetchUsers() // 刷新列表
    } catch (error) {
      message.error(`删除失败: ${error}`)
    }
  }

  // 处理切换用户状态
  const handleToggleStatus = async (userId, status) => {
    try {
      await dispatch(toggleUserStatusV2({ userId, status })).unwrap()
      message.success(`用户状态已${status === 'active' ? '启用' : '禁用'}`)
    } catch (error) {
      message.error(`状态切换失败: ${error}`)
    }
  }

  // 处理表单提交
  const handleSubmit = async (values) => {
    try {
      if (modalType === 'create') {
        await dispatch(createUserV2(values)).unwrap()
        message.success('用户创建成功')
      } else {
        await dispatch(updateUserV2({ 
          userId: selectedUser.id, 
          userData: values 
        })).unwrap()
        message.success('用户更新成功')
      }
      
      setIsModalVisible(false)
      form.resetFields()
      fetchUsers() // 刷新列表
    } catch (error) {
      message.error(`操作失败: ${error}`)
    }
  }

  // 处理搜索
  const handleSearch = () => {
    fetchUsers({ page: 1 }) // 搜索时重置到第一页
  }

  // 处理分页变化
  const handleTableChange = (pagination, filters, sorter) => {
    const params = {
      page: pagination.current,
      page_size: pagination.pageSize
    }
    
    // 处理过滤
    if (filters.role && filters.role.length > 0) {
      params.role = filters.role[0]
    }
    if (filters.status && filters.status.length > 0) {
      params.status = filters.status[0]
    }
    
    // 处理排序
    if (sorter.field) {
      params.sort_by = sorter.field
      params.sort_order = sorter.order === 'ascend' ? 'asc' : 'desc'
    }
    
    fetchUsers(params)
  }

  return (
    <div style={{ padding: '24px' }}>
      {/* 页面标题 */}
      <div style={{ marginBottom: '24px' }}>
        <h1 style={{ margin: 0, fontSize: '24px', fontWeight: 'bold' }}>
          <UserOutlined style={{ marginRight: '8px' }} />
          用户管理 (V2)
        </h1>
        <p style={{ margin: '8px 0 0 0', color: '#666' }}>
          管理系统用户，包括管理员、教师和学生账户
        </p>
      </div>

      {/* 统计信息 */}
      <Row gutter={16} style={{ marginBottom: '24px' }}>
        <Col span={6}>
          <Card>
            <Statistic
              title="用户总数"
              value={users.total}
              prefix={<UserOutlined />}
              valueStyle={{ color: '#1890ff' }}
            />
          </Card>
        </Col>
        <Col span={6}>
          <Card>
            <Statistic
              title="当前页"
              value={users.page}
              suffix={`/ ${Math.ceil(users.total / users.pageSize)}`}
              valueStyle={{ color: '#52c41a' }}
            />
          </Card>
        </Col>
        <Col span={6}>
          <Card>
            <Statistic
              title="每页显示"
              value={users.pageSize}
              suffix="条"
              valueStyle={{ color: '#fa8c16' }}
            />
          </Card>
        </Col>
        <Col span={6}>
          <Card>
            <Statistic
              title="API版本"
              value="V2"
              prefix={<ApiOutlined />}
              valueStyle={{ color: '#eb2f96' }}
            />
          </Card>
        </Col>
      </Row>

      {/* 错误提示 */}
      {error && (
        <Alert
          message="操作失败"
          description={error}
          type="error"
          showIcon
          closable
          style={{ marginBottom: '16px' }}
        />
      )}

      {/* 操作栏 */}
      <Card style={{ marginBottom: '16px' }}>
        <Row gutter={16} align="middle">
          <Col flex="auto">
            <Space>
              <Input
                placeholder="搜索用户名或姓名"
                value={searchText}
                onChange={(e) => setSearchText(e.target.value)}
                onPressEnter={handleSearch}
                style={{ width: 200 }}
                prefix={<SearchOutlined />}
              />
              
              <Select
                placeholder="筛选角色"
                value={filterRole}
                onChange={setFilterRole}
                allowClear
                style={{ width: 120 }}
              >
                <Option value="admin">管理员</Option>
                <Option value="teacher">教师</Option>
                <Option value="student">学生</Option>
              </Select>
              
              <Select
                placeholder="筛选状态"
                value={filterStatus}
                onChange={setFilterStatus}
                allowClear
                style={{ width: 120 }}
              >
                <Option value="active">启用</Option>
                <Option value="inactive">禁用</Option>
              </Select>
              
              <Button
                icon={<SearchOutlined />}
                onClick={handleSearch}
                type="primary"
              >
                搜索
              </Button>
              
              <Button
                icon={<ReloadOutlined />}
                onClick={() => fetchUsers()}
                loading={loading}
              >
                刷新
              </Button>
            </Space>
          </Col>
          
          <Col>
            <Button
              type="primary"
              icon={<PlusOutlined />}
              onClick={handleCreate}
            >
              添加用户
            </Button>
          </Col>
        </Row>
      </Card>

      {/* 用户表格 */}
      <Card>
        <Table
          columns={columns}
          dataSource={users.items}
          loading={loading}
          rowKey="id"
          onChange={handleTableChange}
          pagination={{
            current: users.page,
            pageSize: users.pageSize,
            total: users.total,
            showSizeChanger: true,
            showQuickJumper: true,
            showTotal: (total, range) => 
              `第 ${range[0]}-${range[1]} 条，共 ${total} 条记录`,
            pageSizeOptions: ['10', '20', '50', '100']
          }}
          scroll={{ x: 1200 }}
        />
      </Card>

      {/* 创建/编辑用户模态框 */}
      <Modal
        title={modalType === 'create' ? '添加用户' : '编辑用户'}
        open={isModalVisible}
        onCancel={() => {
          setIsModalVisible(false)
          form.resetFields()
        }}
        footer={null}
        width={600}
      >
        <Form
          form={form}
          layout="vertical"
          onFinish={handleSubmit}
        >
          <Form.Item
            name="username"
            label="用户名"
            rules={[
              { required: true, message: '请输入用户名' },
              { min: 3, message: '用户名至少3个字符' },
              { max: 50, message: '用户名最多50个字符' }
            ]}
          >
            <Input placeholder="请输入用户名" />
          </Form.Item>

          <Form.Item
            name="real_name"
            label="真实姓名"
            rules={[
              { required: true, message: '请输入真实姓名' },
              { max: 100, message: '姓名最多100个字符' }
            ]}
          >
            <Input placeholder="请输入真实姓名" />
          </Form.Item>

          <Form.Item
            name="email"
            label="邮箱"
            rules={[
              { type: 'email', message: '请输入有效的邮箱地址' },
              { max: 255, message: '邮箱最多255个字符' }
            ]}
          >
            <Input placeholder="请输入邮箱地址" />
          </Form.Item>

          {modalType === 'create' && (
            <Form.Item
              name="password"
              label="密码"
              rules={[
                { required: true, message: '请输入密码' },
                { min: 6, message: '密码至少6个字符' }
              ]}
            >
              <Input.Password placeholder="请输入密码" />
            </Form.Item>
          )}

          <Form.Item
            name="role"
            label="角色"
            rules={[{ required: true, message: '请选择角色' }]}
          >
            <Select placeholder="请选择角色">
              <Option value="admin">管理员</Option>
              <Option value="teacher">教师</Option>
              <Option value="student">学生</Option>
            </Select>
          </Form.Item>

          <Form.Item
            name="status"
            label="状态"
            rules={[{ required: true, message: '请选择状态' }]}
            initialValue="active"
          >
            <Select placeholder="请选择状态">
              <Option value="active">启用</Option>
              <Option value="inactive">禁用</Option>
            </Select>
          </Form.Item>

          <Form.Item style={{ marginBottom: 0, textAlign: 'right' }}>
            <Space>
              <Button onClick={() => setIsModalVisible(false)}>
                取消
              </Button>
              <Button type="primary" htmlType="submit" loading={loading}>
                {modalType === 'create' ? '创建' : '更新'}
              </Button>
            </Space>
          </Form.Item>
        </Form>
      </Modal>
    </div>
  )
}

export default UsersV2