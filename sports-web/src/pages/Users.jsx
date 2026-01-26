import React, { useEffect, useState } from 'react'
import { useDispatch, useSelector } from 'react-redux'
import {
  Table, Button, Space, Card, message, Modal, Form, Input, Select,
  Popconfirm, Tag, Tooltip, Row, Col, Statistic, Switch, Drawer, Divider, Checkbox, Alert, Typography, Badge
} from 'antd'
import {
  UserOutlined, PlusOutlined, EditOutlined, DeleteOutlined,
  ReloadOutlined, SearchOutlined, SafetyCertificateOutlined, CheckCircleFilled
} from '@ant-design/icons'

import {
  fetchUsersV2, createUserV2, updateUserV2, deleteUserV2,
  toggleUserStatusV2, setSelectedUser, clearUsersError
} from '../store/adminSlice'

const { Option } = Select
const { Title, Text } = Typography

const UsersV2 = () => {
  const dispatch = useDispatch()
  const { users, loading, error, selectedUser } = useSelector(state => state.admin)
  const auth = useSelector(state => state.auth)

  const [isModalVisible, setIsModalVisible] = useState(false)
  const [isAuthDrawerVisible, setIsAuthDrawerVisible] = useState(false)
  const [modalType, setModalType] = useState('create')
  const [searchText, setSearchText] = useState('')
  const [filterRole, setFilterRole] = useState('')
  const [filterStatus, setFilterStatus] = useState('')
  const [form] = Form.useForm()

  // 模拟权限矩阵数据 (对应 MainLayout 中的配置)
  const permissionMatrix = [
    { key: 'dashboard', label: '仪表盘', admin: true, teacher: true, student: true },
    { key: 'students', label: '学生管理', admin: true, teacher: true, student: false },
    { key: 'classes', label: '班级管理', admin: true, teacher: true, student: false },
    { key: 'users', label: '用户管理', admin: true, teacher: false, student: false },
    { key: 'school_info', label: '学校信息', admin: true, teacher: false, student: false },
    { key: 'physical_test', label: '体测系统', admin: true, teacher: true, student: true },
    { key: 'score_calculator', label: '成绩计算器', admin: true, teacher: true, student: true },
    { key: 'sports_meet', label: '运动会系统', admin: true, teacher: true, student: false },
    { key: 'score_mgmt', label: '成绩管理', admin: true, teacher: true, student: false },
    { key: 'reports', label: '报告生成', admin: true, teacher: true, student: false },
  ]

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
      title: '用户名',
      dataIndex: 'username',
      key: 'username',
      render: (text, record) => (
        <Space size="small">
          <UserOutlined />
          <span style={{ fontWeight: 500 }}>{text}</span>
          {record.id === auth.user?.id && <Tag color="blue">我</Tag>}
        </Space>
      )
    },
    {
      title: '真实姓名',
      dataIndex: 'real_name',
      key: 'real_name',
      render: (text) => text || '--'
    },
    {
      title: '角色',
      dataIndex: 'role',
      key: 'role',
      render: (role) => {
        const config = {
          admin: { color: 'red', text: '管理员' },
          teacher: { color: 'blue', text: '教师' },
          student: { color: 'green', text: '学生' }
        }[role] || { color: 'default', text: role }
        return <Tag color={config.color} style={{ borderRadius: 4 }}>{config.text}</Tag>
      }
    },
    {
      title: '状态',
      dataIndex: 'status',
      key: 'status',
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
      title: '操作',
      key: 'actions',
      width: 120,
      align: 'right',
      render: (_, record) => (
        <Space size="small">
          <Button type="text" icon={<EditOutlined />} onClick={() => handleEdit(record)} />
          <Popconfirm
            title="确定删除此用户？"
            onConfirm={() => handleDelete(record.id)}
            disabled={record.id === auth.user?.id}
            okText="确定"
            cancelText="取消"
          >
            <Button type="text" danger icon={<DeleteOutlined />} disabled={record.id === auth.user?.id} />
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

  return (
    <div style={{ padding: '24px', background: '#f5f7fa', minHeight: '100%' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 24 }}>
        <div>
          <Title level={3} style={{ margin: 0 }}>用户管理</Title>
          <Text type="secondary">管理系统用户及其对应的角色权限范围</Text>
        </div>
        <Space>
          <Button
            icon={<SafetyCertificateOutlined />}
            onClick={() => setIsAuthDrawerVisible(true)}
            style={{ borderRadius: 8 }}
          >
            角色权限概览
          </Button>
          <Button
            type="primary"
            icon={<PlusOutlined />}
            onClick={handleCreate}
            style={{ borderRadius: 8, background: '#1890ff' }}
          >
            新增用户
          </Button>
        </Space>
      </div>

      <Row gutter={16} style={{ marginBottom: 24 }}>
        <Col span={6}>
          <Card bordered={false} bodyStyle={{ padding: 16 }}>
            <Statistic title="用户总数" value={users.total} prefix={<UserOutlined />} />
          </Card>
        </Col>
        <Col span={6}>
          <Card bordered={false} bodyStyle={{ padding: 16 }}>
            <Statistic title="在线管理员" value={users.items?.filter(u => u.role === 'admin').length} valueStyle={{ color: '#cf1322' }} />
          </Card>
        </Col>
        <Col span={12}>
          <Card bordered={false} bodyStyle={{ padding: 16 }}>
            <div style={{ display: 'flex', gap: 16, alignItems: 'center', height: 48 }}>
              <Input
                placeholder="搜索用户名或姓名"
                value={searchText}
                onChange={(e) => setSearchText(e.target.value)}
                onPressEnter={handleSearch}
                prefix={<SearchOutlined />}
                allowClear
                style={{ width: 250, borderRadius: 8 }}
              />
              <Select placeholder="状态过滤" value={filterStatus || undefined} onChange={setFilterStatus} allowClear style={{ width: 120 }}>
                <Option value="active">正常</Option>
                <Option value="inactive">禁止</Option>
              </Select>
              <Button type="primary" onClick={handleSearch}>筛选</Button>
            </div>
          </Card>
        </Col>
      </Row>

      <Card bordered={false} bodyStyle={{ padding: 0 }}>
        <Table
          columns={columns}
          dataSource={users.items}
          loading={loading}
          rowKey="id"
          pagination={{
            current: users.page,
            pageSize: users.pageSize,
            total: users.total,
            size: 'default'
          }}
          scroll={{ x: 800 }}
        />
      </Card>

      {/* 权限概览 Drawer */}
      <Drawer
        title={<Space><SafetyCertificateOutlined /> 系统角色功能授权清单</Space>}
        placement="right"
        onClose={() => setIsAuthDrawerVisible(false)}
        open={isAuthDrawerVisible}
        width={600}
      >
        <Alert
          message="权限说明"
          description="超级管理员拥有系统所有权限。教师及学生角色的访问权限由下方矩阵预设。目前版本通过隐藏菜单方式实现。未来版本将支持自定义勾选。"
          type="info"
          showIcon
          style={{ marginBottom: 24 }}
        />

        <Table
          dataSource={permissionMatrix}
          pagination={false}
          size="small"
          bordered
          rowKey="key"
          columns={[
            { title: '系统/功能模块', dataIndex: 'label', key: 'label' },
            {
              title: '管理员',
              key: 'admin',
              align: 'center',
              render: () => <CheckCircleFilled style={{ color: '#52c41a' }} />
            },
            {
              title: '教师',
              dataIndex: 'teacher',
              key: 'teacher',
              align: 'center',
              render: (v) => v ? <CheckCircleFilled style={{ color: '#52c41a' }} /> : <Text type="disabled">--</Text>
            },
            {
              title: '学生',
              dataIndex: 'student',
              key: 'student',
              align: 'center',
              render: (v) => v ? <CheckCircleFilled style={{ color: '#52c41a' }} /> : <Text type="disabled">--</Text>
            },
          ]}
        />
      </Drawer>

      {/* 用户编辑 Modal */}
      <Modal
        title={modalType === 'create' ? '新增系统用户' : '编辑用户信息'}
        open={isModalVisible}
        onCancel={() => setIsModalVisible(false)}
        footer={null}
        width={500}
        centered
      >
        <Form form={form} layout="vertical" onFinish={handleSubmit}>
          <Row gutter={16}>
            <Col span={12}>
              <Form.Item name="username" label="用户名" rules={[{ required: true }]}>
                <Input placeholder="建议使用拼音或英文" style={{ borderRadius: 6 }} />
              </Form.Item>
            </Col>
            <Col span={12}>
              <Form.Item name="real_name" label="真实姓名" rules={[{ required: true }]}>
                <Input placeholder="请输入姓名" style={{ borderRadius: 6 }} />
              </Form.Item>
            </Col>
          </Row>
          <Form.Item name="role" label="分配角色" rules={[{ required: true }]}>
            <Select placeholder="请选择该用户的职能角色">
              <Option value="admin">超级管理员</Option>
              <Option value="teacher">体育教师/裁判</Option>
              <Option value="student">普通学生</Option>
            </Select>
          </Form.Item>
          {modalType === 'create' && (
            <Form.Item name="password" label="初始登录密码" rules={[{ required: true, min: 6 }]}>
              <Input.Password placeholder="至少6位长度" style={{ borderRadius: 6 }} />
            </Form.Item>
          )}
          <Form.Item style={{ textAlign: 'right', marginTop: 32, marginBottom: 0 }}>
            <Space>
              <Button onClick={() => setIsModalVisible(false)}>取消</Button>
              <Button type="primary" htmlType="submit" loading={loading} style={{ padding: '0 24px' }}>保存信息</Button>
            </Space>
          </Form.Item>
        </Form>
      </Modal>
    </div>
  )
}

export default UsersV2
