import React, { useEffect, useState } from 'react'
import { useSelector } from 'react-redux'
import { Card, Form, Input, Button, Avatar, Upload, message, Row, Col, Descriptions, Tag, Space, Modal } from 'antd'
import { UserOutlined, EditOutlined, CameraOutlined, LockOutlined } from '@ant-design/icons'
import { authService } from '../services'

const Profile = () => {
  const { user } = useSelector(state => state.auth)
  const [loading, setLoading] = useState(false)
  const [editMode, setEditMode] = useState(false)
  const [passwordModalVisible, setPasswordModalVisible] = useState(false)
  const [avatarUrl, setAvatarUrl] = useState('')
  const [userProfile, setUserProfile] = useState(null)
  const [profileForm] = Form.useForm()
  const [passwordForm] = Form.useForm()

  const fetchUserProfile = async () => {
    try {
      setLoading(true)
      const response = await authService.getProfile()
      setUserProfile(response)
      setAvatarUrl(response.avatar_url || '')
      profileForm.setFieldsValue({
        real_name: response.real_name || '',
        email: response.email || '',
        phone: response.phone || '',
        address: response.address || '',
        bio: response.bio || ''
      })
    } catch (error) {
      message.error(`获取信息失败: ${error.message}`)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { fetchUserProfile() }, [])

  const handleAvatarUpload = async (file) => {
    try {
      const formData = new FormData()
      formData.append('avatar', file)
      const response = await authService.uploadAvatar(formData)
      setAvatarUrl(response.avatar_url)
      message.success('头像上传成功')
    } catch (error) {
      message.error(`上传失败: ${error.message}`)
    }
    return false
  }

  const handleProfileUpdate = async (values) => {
    try {
      setLoading(true)
      await authService.updateProfile(values)
      message.success('更新成功')
      setEditMode(false)
      fetchUserProfile()
    } catch (error) {
      message.error(`更新失败: ${error.message}`)
    } finally {
      setLoading(false)
    }
  }

  const handlePasswordChange = async (values) => {
    try {
      setLoading(true)
      await authService.changePassword({ current_password: values.current_password, new_password: values.new_password })
      message.success('密码修改成功')
      setPasswordModalVisible(false)
      passwordForm.resetFields()
    } catch (error) {
      message.error(`修改失败: ${error.message}`)
    } finally {
      setLoading(false)
    }
  }

  const getRoleTag = (role) => {
    const config = { admin: { color: 'red', text: '管理员' }, teacher: { color: 'blue', text: '教师' }, student: { color: 'green', text: '学生' } }[role] || { color: 'default', text: role }
    return <Tag color={config.color}>{config.text}</Tag>
  }

  return (
    <div style={{ display: 'flex', flexDirection: 'column', height: '100%', padding: '16px', overflow: 'auto' }}>
      <div style={{ marginBottom: '16px' }}>
        <h1 style={{ margin: 0, fontSize: '20px', fontWeight: 'bold' }}>
          <UserOutlined style={{ marginRight: '8px' }} />个人资料
        </h1>
      </div>

      <Row gutter={16}>
        <Col xs={24} lg={8}>
          <Card size="small" title="基本信息" loading={loading} 
            extra={<Button type="link" size="small" icon={<EditOutlined />} onClick={() => setEditMode(!editMode)}>{editMode ? '取消' : '编辑'}</Button>}>
            <div style={{ textAlign: 'center', marginBottom: '16px' }}>
              <Avatar size={80} src={avatarUrl} icon={<UserOutlined />} style={{ marginBottom: '8px' }} />
              {editMode && (
                <Upload accept="image/*" showUploadList={false} beforeUpload={handleAvatarUpload}>
                  <Button icon={<CameraOutlined />} size="small">更换头像</Button>
                </Upload>
              )}
            </div>
            <Descriptions column={1} size="small">
              <Descriptions.Item label="用户名"><strong>{user?.username}</strong></Descriptions.Item>
              <Descriptions.Item label="姓名">{userProfile?.real_name || '未设置'}</Descriptions.Item>
              <Descriptions.Item label="角色">{getRoleTag(user?.role)}</Descriptions.Item>
              <Descriptions.Item label="状态"><Tag color={user?.status === 'active' ? 'success' : 'default'}>{user?.status === 'active' ? '正常' : '停用'}</Tag></Descriptions.Item>
            </Descriptions>
            <Button type="primary" icon={<LockOutlined />} onClick={() => setPasswordModalVisible(true)} block style={{ marginTop: '16px' }}>修改密码</Button>
          </Card>
        </Col>

        <Col xs={24} lg={16}>
          <Card size="small" title="详细信息" loading={loading}>
            <Form form={profileForm} layout="vertical" onFinish={handleProfileUpdate} disabled={!editMode}>
              <Row gutter={16}>
                <Col span={12}>
                  <Form.Item name="real_name" label="真实姓名" rules={[{ required: true, message: '请输入姓名' }]}>
                    <Input placeholder="真实姓名" />
                  </Form.Item>
                </Col>
                <Col span={12}>
                  <Form.Item name="email" label="邮箱" rules={[{ type: 'email', message: '请输入有效邮箱' }]}>
                    <Input placeholder="邮箱地址" />
                  </Form.Item>
                </Col>
              </Row>
              <Row gutter={16}>
                <Col span={12}>
                  <Form.Item name="phone" label="手机号">
                    <Input placeholder="手机号码" />
                  </Form.Item>
                </Col>
                <Col span={12}>
                  <Form.Item name="address" label="地址">
                    <Input placeholder="联系地址" />
                  </Form.Item>
                </Col>
              </Row>
              <Form.Item name="bio" label="个人简介">
                <Input.TextArea rows={3} placeholder="个人简介" showCount maxLength={200} />
              </Form.Item>
              {editMode && (
                <Form.Item style={{ marginBottom: 0, textAlign: 'right' }}>
                  <Space>
                    <Button onClick={() => setEditMode(false)}>取消</Button>
                    <Button type="primary" htmlType="submit" loading={loading}>保存</Button>
                  </Space>
                </Form.Item>
              )}
            </Form>
          </Card>
        </Col>
      </Row>

      <Modal title="修改密码" open={passwordModalVisible} onCancel={() => { setPasswordModalVisible(false); passwordForm.resetFields() }} footer={null} width={400}>
        <Form form={passwordForm} layout="vertical" onFinish={handlePasswordChange}>
          <Form.Item name="current_password" label="当前密码" rules={[{ required: true, message: '请输入当前密码' }]}>
            <Input.Password placeholder="当前密码" />
          </Form.Item>
          <Form.Item name="new_password" label="新密码" rules={[{ required: true, message: '请输入新密码' }, { min: 6, message: '至少6个字符' }]}>
            <Input.Password placeholder="新密码" />
          </Form.Item>
          <Form.Item name="confirm_password" label="确认密码" dependencies={['new_password']} rules={[{ required: true, message: '请确认密码' }, ({ getFieldValue }) => ({ validator(_, value) { if (!value || getFieldValue('new_password') === value) return Promise.resolve(); return Promise.reject(new Error('两次密码不一致')) } })]}>
            <Input.Password placeholder="确认新密码" />
          </Form.Item>
          <Form.Item style={{ marginBottom: 0, textAlign: 'right' }}>
            <Space>
              <Button onClick={() => { setPasswordModalVisible(false); passwordForm.resetFields() }}>取消</Button>
              <Button type="primary" htmlType="submit" loading={loading}>确认修改</Button>
            </Space>
          </Form.Item>
        </Form>
      </Modal>
    </div>
  )
}

export default Profile
