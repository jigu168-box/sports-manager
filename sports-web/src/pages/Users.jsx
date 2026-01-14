import React, { useEffect, useState } from 'react'
import { useDispatch, useSelector } from 'react-redux'
import {
  Table, Button, Space, Card, message, Modal, Form, Input, Select,
  Popconfirm, Tag, Tooltip, Row, Col, Statistic, Switch
} from 'antd'
import {
  UserOutlined, PlusOutlined, EditOutlined, DeleteOutlined,
  ReloadOutlined, SearchOutlined
} from '@ant-design/icons'

import {
  fetchUsersV2, createUserV2, updateUserV2, deleteUserV2,
  toggleUserStatusV2, setSelectedUser, clearUsersError
} from '../store/adminSlice'

const { Option } = Select

const UsersV2 = () => {
  const dispatch = useDispatch()
  const { users, loading, error, selectedUser } = useSelector(state => state.admin)
  const auth = useSelector(state => state.auth)
  
  const [isModalVisible, setIsModalVisible] = useState(false)
  const [modalType, setModalType] = useState('create')
  const [searchText, setSearchText] = useState('')
  const [filterRole, setFilterRole] = useState('')
  const [filterStatus, setFilterStatus] = useState('')
  const [form] = Form.useForm()

  const fetchUsers = (params = {}) => {
    const searchParams = {
      page: users.page || 1,
      page_size: users.pageSize || 10,
      ...params
    }
    if (searchText) searchParams.search = searchText
    if (filterRole) searchParams.role = filterRole
    if (filterStatus) searchParams.status = filterStatus
    dispatch(fetchUsersV2(searchParams))
  }

  useEffect(() => { fetchUsers() }, [])

  useEffect(() => {
    if (error) {
      message.error(`操作失败: ${error}`)
      dispatch(clearUsersError())
    }
  }, [error, dispatch])

  const columns = [
    {
      title: 'ID',
      dataIndex: 'id',
      key: 'id',
      width: 60,
      sorter: true
    },
    {
      title: '用户名',
      dataIndex: 'username',
      key: 'username',
      width: 120,
      render: (text, record) => (
        <Space size="small">
          <UserOutlined />
          <span>{text}</span>
          {record.id === auth.user?.id && <Tag color="blue" style={{ marginLeft: 4 }}>我</Tag>}
        </Space>
      )
    },
    {
      title: '真实姓名',
      dataIndex: 'real_name',
      key: 'real_name',
      width: 100,
      render: (text) => text || <span style={{ color: '#ccc' }}>未设置</span>
    },
    {
      title: '邮箱',
      dataIndex: 'email',
      key: 'email',
      width: 160,
      ellipsis: true,
      render: (text) => text || <span style={{ color: '#ccc' }}>未设置</span>
    },
    {
      title: '角色',
      dataIndex: 'role',
      key: 'role',
      width: 90,
      render: (role) => {
        const config = {
          admin: { color: 'red', text: '管理员' },
          teacher: { color: 'blue', text: '教师' },
          student: { color: 'green', text: '学生' }
        }[role] || { color: 'default', text: role }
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
      width: 90,
      render: (status, record) => (
        <Switch
          checked={status === 'active'}
          onChange={(checked) => handleToggleStatus(record.id, checked ? 'active' : 'inactive')}
          checkedChildren="启用"
          unCheckedChildren="禁用"
          size="small"
          disabled={record.id === auth.user?.id}
        />
      )
    },
    {
      title: '最后登录',
      dataIndex: 'last_login_at',
      key: 'last_login_at',
      width: 100,
      render: (time) => time ? new Date(time).toLocaleDateString() : <span style={{ color: '#ccc' }}>从未</span>
    },
    {
      title: '操作',
      key: 'actions',
      width: 100,
      fixed: 'right',
      render: (_, record) => (
        <Space size="small">
          <Tooltip title="编辑">
            <Button type="link" icon={<EditOutlined />} onClick={() => handleEdit(record)} size="small" />
          </Tooltip>
          <Popconfirm
            title="确定删除此用户？"
            onConfirm={() => handleDelete(record.id)}
            disabled={record.id === auth.user?.id}
          >
            <Tooltip title="删除">
              <Button type="link" danger icon={<DeleteOutlined />} size="small" disabled={record.id === auth.user?.id} />
            </Tooltip>
          </Popconfirm>
        </Space>
      )
    }
  ]

  const handleCreate = () => {
    setModalType('create')
    setIsModalVisible(true)
    form.resetFields()
  }

  const handleEdit = (record) => {
    setModalType('edit')
    setIsModalVisible(true)
    dispatch(setSelectedUser(record))
    form.setFieldsValue(record)
  }

  const handleDelete = async (userId) => {
    try {
      await dispatch(deleteUserV2(userId)).unwrap()
      message.success('删除成功')
      fetchUsers()
    } catch (err) {
      message.error(`删除失败: ${err}`)
    }
  }

  const handleToggleStatus = async (userId, status) => {
    try {
      await dispatch(toggleUserStatusV2({ userId, status })).unwrap()
      message.success(`已${status === 'active' ? '启用' : '禁用'}`)
    } catch (err) {
      message.error(`操作失败: ${err}`)
    }
  }

  const handleSubmit = async (values) => {
    try {
      if (modalType === 'create') {
        await dispatch(createUserV2(values)).unwrap()
        message.success('创建成功')
      } else {
        await dispatch(updateUserV2({ userId: selectedUser.id, userData: values })).unwrap()
        message.success('更新成功')
      }
      setIsModalVisible(false)
      form.resetFields()
      fetchUsers()
    } catch (err) {
      message.error(`操作失败: ${err}`)
    }
  }

  const handleSearch = () => fetchUsers({ page: 1 })

  const handleTableChange = (pagination, filters, sorter) => {
    const params = { page: pagination.current, page_size: pagination.pageSize }
    if (filters.role?.length > 0) params.role = filters.role[0]
    if (filters.status?.length > 0) params.status = filters.status[0]
    if (sorter.field) {
      params.sort_by = sorter.field
      params.sort_order = sorter.order === 'ascend' ? 'asc' : 'desc'
    }
    fetchUsers(params)
  }

  // 统计数据
  const adminCount = users.items?.filter(u => u.role === 'admin').length || 0
  const teacherCount = users.items?.filter(u => u.role === 'teacher').length || 0
  const activeCount = users.items?.filter(u => u.status === 'active').length || 0

  return (
    <div style={{ display: 'flex', flexDirection: 'column', height: '100%', padding: '16px', overflow: 'hidden' }}>
      {/* 页面标题 */}
      <div style={{ marginBottom: '16px', flexShrink: 0 }}>
        <h1 style={{ margin: 0, fontSize: '20px', fontWeight: 'bold' }}>
          <UserOutlined style={{ marginRight: '8px' }} />
          用户管理
        </h1>
      </div>

      {/* 统计信息 */}
      <Row gutter={16} style={{ marginBottom: '16px', flexShrink: 0 }}>
        <Col xs={12} sm={6}>
          <Card size="small"><Statistic title="用户总数" value={users.total} prefix={<UserOutlined />} /></Card>
        </Col>
        <Col xs={12} sm={6}>
          <Card size="small"><Statistic title="管理员" value={adminCount} valueStyle={{ color: '#cf1322' }} /></Card>
        </Col>
        <Col xs={12} sm={6}>
          <Card size="small"><Statistic title="教师" value={teacherCount} valueStyle={{ color: '#1890ff' }} /></Card>
        </Col>
        <Col xs={12} sm={6}>
          <Card size="small"><Statistic title="已启用" value={activeCount} valueStyle={{ color: '#52c41a' }} /></Card>
        </Col>
      </Row>

      {/* 搜索和操作区域 */}
      <Card size="small" style={{ marginBottom: '16px', flexShrink: 0 }}>
        <div style={{ display: 'flex', flexWrap: 'wrap', gap: '12px', alignItems: 'center' }}>
          <Input
            placeholder="搜索用户名或姓名"
            value={searchText}
            onChange={(e) => setSearchText(e.target.value)}
            onPressEnter={handleSearch}
            prefix={<SearchOutlined />}
            allowClear
            style={{ width: 180 }}
          />
          <Select placeholder="角色" value={filterRole || undefined} onChange={setFilterRole} allowClear style={{ width: 100 }}>
            <Option value="admin">管理员</Option>
            <Option value="teacher">教师</Option>
            <Option value="student">学生</Option>
          </Select>
          <Select placeholder="状态" value={filterStatus || undefined} onChange={setFilterStatus} allowClear style={{ width: 100 }}>
            <Option value="active">启用</Option>
            <Option value="inactive">禁用</Option>
          </Select>
          <Button icon={<SearchOutlined />} type="primary" onClick={handleSearch}>搜索</Button>
          <Button icon={<ReloadOutlined />} onClick={() => { setSearchText(''); setFilterRole(''); setFilterStatus(''); fetchUsers() }}>重置</Button>
          <div style={{ flex: 1 }} />
          <Button type="primary" icon={<PlusOutlined />} onClick={handleCreate}>添加用户</Button>
        </div>
      </Card>

      {/* 用户表格 */}
      <Card size="small" style={{ flex: 1, display: 'flex', flexDirection: 'column', overflow: 'hidden' }} bodyStyle={{ flex: 1, overflow: 'hidden', padding: 0 }}>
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
            showTotal: (total, range) => `${range[0]}-${range[1]} / ${total}`,
            size: 'small'
          }}
          scroll={{ x: 900 }}
          size="small"
        />
      </Card>

      {/* 创建/编辑用户模态框 */}
      <Modal
        title={modalType === 'create' ? '添加用户' : '编辑用户'}
        open={isModalVisible}
        onCancel={() => { setIsModalVisible(false); form.resetFields() }}
        footer={null}
        width={480}
      >
        <Form form={form} layout="vertical" onFinish={handleSubmit}>
          <Row gutter={16}>
            <Col span={12}>
              <Form.Item name="username" label="用户名" rules={[{ required: true, message: '请输入用户名' }, { min: 3, message: '至少3个字符' }]}>
                <Input placeholder="用户名" />
              </Form.Item>
            </Col>
            <Col span={12}>
              <Form.Item name="real_name" label="真实姓名" rules={[{ required: true, message: '请输入姓名' }]}>
                <Input placeholder="真实姓名" />
              </Form.Item>
            </Col>
          </Row>
          <Form.Item name="email" label="邮箱" rules={[{ type: 'email', message: '请输入有效邮箱' }]}>
            <Input placeholder="邮箱地址" />
          </Form.Item>
          {modalType === 'create' && (
            <Form.Item name="password" label="密码" rules={[{ required: true, message: '请输入密码' }, { min: 6, message: '至少6个字符' }]}>
              <Input.Password placeholder="密码" />
            </Form.Item>
          )}
          <Row gutter={16}>
            <Col span={12}>
              <Form.Item name="role" label="角色" rules={[{ required: true, message: '请选择角色' }]}>
                <Select placeholder="选择角色">
                  <Option value="admin">管理员</Option>
                  <Option value="teacher">教师</Option>
                  <Option value="student">学生</Option>
                </Select>
              </Form.Item>
            </Col>
            <Col span={12}>
              <Form.Item name="status" label="状态" initialValue="active" rules={[{ required: true }]}>
                <Select placeholder="选择状态">
                  <Option value="active">启用</Option>
                  <Option value="inactive">禁用</Option>
                </Select>
              </Form.Item>
            </Col>
          </Row>
          <Form.Item style={{ marginBottom: 0, textAlign: 'right' }}>
            <Space>
              <Button onClick={() => setIsModalVisible(false)}>取消</Button>
              <Button type="primary" htmlType="submit" loading={loading}>{modalType === 'create' ? '创建' : '更新'}</Button>
            </Space>
          </Form.Item>
        </Form>
      </Modal>
    </div>
  )
}

export default UsersV2
