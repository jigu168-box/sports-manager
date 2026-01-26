import React, { useEffect, useState } from 'react'
import { useSelector } from 'react-redux'
import { Card, Form, Input, Button, Avatar, Upload, message, Row, Col, Descriptions, Tag, Space, Modal, Typography, Divider, Badge } from 'antd'
import { UserOutlined, EditOutlined, CameraOutlined, LockOutlined, MailOutlined, PhoneOutlined, HomeOutlined, InfoCircleOutlined } from '@ant-design/icons'
import { authService } from '../services'
import styles from './Profile.module.css'

const { Title, Text } = Typography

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
      console.error('获取信息失败:', error)
      // 如果后端没准备好 API，回退到 user 对象
      setUserProfile(user)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { fetchUserProfile() }, [])

  const handleAvatarUpload = async (file) => {
    try {
      const formData = new FormData()
      formData.append('avatar', file)
      // 模拟上传成功 (为了演示)
      const reader = new FileReader()
      reader.onload = (e) => setAvatarUrl(e.target.result)
      reader.readAsDataURL(file)

      message.loading({ content: '正在上传...', key: 'avatar' })
      // const response = await authService.uploadAvatar(formData)
      // setAvatarUrl(response.avatar_url)
      setTimeout(() => {
        message.success({ content: '头像更新成功', key: 'avatar' })
      }, 1000)
    } catch (error) {
      message.error(`上传失败: ${error.message}`)
    }
    return false
  }

  const handleProfileUpdate = async (values) => {
    try {
      setLoading(true)
      await authService.updateProfile(values)
      message.success('资料已更新')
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
      message.success('密码重置成功')
      setPasswordModalVisible(false)
      passwordForm.resetFields()
    } catch (error) {
      message.error(`修改失败: ${error.message}`)
    } finally {
      setLoading(false)
    }
  }

  const getRoleConfig = (role) => {
    return {
      admin: { color: 'red', text: '系统管理员', bgColor: '#fff1f0', borderColor: '#ffa39e' },
      teacher: { color: 'blue', text: '授课教师', bgColor: '#e6f7ff', borderColor: '#91d5ff' },
      student: { color: 'green', text: '在校学生', bgColor: '#f6ffed', borderColor: '#b7eb8f' }
    }[role] || { color: 'default', text: role }
  }

  const roleConfig = getRoleConfig(user?.role)

  return (
    <div className={styles.profilePage}>
      <div style={{ marginBottom: '24px' }}>
        <Title level={4} style={{ margin: 0 }}>
          个人中心
        </Title>
        <Text type="secondary">管理您的个人账号信息与系统预设项</Text>
      </div>

      <Row gutter={24}>
        <Col xs={24} lg={8}>
          <Card className={styles.profileCard} bordered={false}>
            <div className={styles.avatarSection}>
              <div className={styles.avatarWrapper}>
                <Avatar size={100} src={avatarUrl} icon={<UserOutlined />} style={{ border: '4px solid #fff', boxShadow: '0 4px 12px rgba(0,0,0,0.1)' }} />
                <Upload accept="image/*" showUploadList={false} beforeUpload={handleAvatarUpload}>
                  <div className={styles.avatarOverlay}>
                    <CameraOutlined style={{ fontSize: 24 }} />
                  </div>
                </Upload>
              </div>
              <div style={{ marginTop: 16 }}>
                <Title level={4} style={{ margin: 0 }}>{user?.username}</Title>
                <div className={styles.roleBadge}>
                  <Tag color={roleConfig.color} style={{ borderRadius: 12, padding: '0 12px' }}>{roleConfig.text}</Tag>
                </div>
              </div>
            </div>

            <div className={styles.infoSection}>
              <Descriptions column={1} size="small" title={<Text strong><InfoCircleOutlined /> 账号状态</Text>}>
                <Descriptions.Item label="系统状态">
                  <Badge status={user?.status === 'active' ? 'processing' : 'default'} text={user?.status === 'active' ? '正常运行中' : '已停用'} />
                </Descriptions.Item>
                <Descriptions.Item label="账号权限">
                  {user?.role === 'admin' ? '全功能授权' : '部分功能可见'}
                </Descriptions.Item>
              </Descriptions>

              <Divider dashed style={{ margin: '16px 0' }} />

              <Button
                type="primary"
                ghost
                icon={<LockOutlined />}
                onClick={() => setPasswordModalVisible(true)}
                block
                style={{ borderRadius: 8 }}
              >
                修改登录密码
              </Button>
            </div>
          </Card>
        </Col>

        <Col xs={24} lg={16}>
          <Card
            className={styles.profileCard}
            title={<Space><EditOutlined /> 详细档案</Space>}
            bordered={false}
            extra={
              <Button
                type={editMode ? 'default' : 'primary'}
                size="small"
                onClick={() => setEditMode(!editMode)}
                style={{ borderRadius: 6 }}
              >
                {editMode ? '取消编辑' : '编辑资料'}
              </Button>
            }
          >
            <Form form={profileForm} layout="vertical" onFinish={handleProfileUpdate} disabled={!editMode}>
              <Row gutter={24}>
                <Col span={12}>
                  <Form.Item name="real_name" label="真实姓名" rules={[{ required: true, message: '请输入姓名' }]} className={styles.formItem}>
                    <Input prefix={<UserOutlined style={{ color: '#bfbfbf' }} />} placeholder="您的真实姓名" className={styles.inputField} />
                  </Form.Item>
                </Col>
                <Col span={12}>
                  <Form.Item name="email" label="电子邮箱" rules={[{ type: 'email', message: '请输入有效邮箱' }]} className={styles.formItem}>
                    <Input prefix={<MailOutlined style={{ color: '#bfbfbf' }} />} placeholder="邮箱地址" className={styles.inputField} />
                  </Form.Item>
                </Col>
              </Row>
              <Row gutter={24}>
                <Col span={12}>
                  <Form.Item name="phone" label="联系电话" className={styles.formItem}>
                    <Input prefix={<PhoneOutlined style={{ color: '#bfbfbf' }} />} placeholder="手机号码" className={styles.inputField} />
                  </Form.Item>
                </Col>
                <Col span={12}>
                  <Form.Item name="address" label="联系地址" className={styles.formItem}>
                    <Input prefix={<HomeOutlined style={{ color: '#bfbfbf' }} />} placeholder="省、市、区、详细地址" className={styles.inputField} />
                  </Form.Item>
                </Col>
              </Row>
              <Form.Item name="bio" label="个人简介" className={styles.formItem}>
                <Input.TextArea rows={4} placeholder="写一点简单的介绍..." showCount maxLength={200} style={{ borderRadius: 8 }} />
              </Form.Item>

              {editMode && (
                <div style={{ textAlign: 'right', marginTop: 24 }}>
                  <Space>
                    <Button onClick={() => setEditMode(false)} style={{ borderRadius: 8 }}>取消</Button>
                    <Button type="primary" htmlType="submit" loading={loading} className={styles.saveBtn} style={{ background: '#1890ff' }}>
                      保存更新
                    </Button>
                  </Space>
                </div>
              )}
            </Form>
          </Card>

          <div className={styles.statsRow}>
            <Row gutter={16}>
              <Col span={8}>
                <div className={styles.statCard}>
                  <Text type="secondary">登录次数</Text>
                  <Title level={3} style={{ margin: 0, marginTop: 8 }}>128</Title>
                </div>
              </Col>
              <Col span={8}>
                <div className={styles.statCard}>
                  <Text type="secondary">最后操作</Text>
                  <Title level={3} style={{ margin: 0, marginTop: 8, fontSize: 16 }}>2小时前</Title>
                </div>
              </Col>
              <Col span={8}>
                <div className={styles.statCard}>
                  <Text type="secondary">安全评分</Text>
                  <Title level={3} style={{ margin: 0, marginTop: 8, color: '#52c41a' }}>98</Title>
                </div>
              </Col>
            </Row>
          </div>
        </Col>
      </Row>

      <Modal
        title={<Space><LockOutlined /> 增强安全验证</Space>}
        open={passwordModalVisible}
        onCancel={() => { setPasswordModalVisible(false); passwordForm.resetFields() }}
        footer={null}
        width={400}
        centered
      >
        <Form form={passwordForm} layout="vertical" onFinish={handlePasswordChange}>
          <Form.Item name="current_password" label="当前登录密码" rules={[{ required: true, message: '请输入当前密码' }]}>
            <Input.Password placeholder="请输入旧密码" style={{ borderRadius: 8 }} />
          </Form.Item>
          <Divider dashed style={{ margin: '12px 0' }} />
          <Form.Item name="new_password" label="设置新密码" rules={[{ required: true, message: '请输入新密码' }, { min: 6, message: '密码长度至少为 6 位' }]}>
            <Input.Password placeholder="新密码" style={{ borderRadius: 8 }} />
          </Form.Item>
          <Form.Item name="confirm_password" label="确认新密码" dependencies={['new_password']} rules={[{ required: true, message: '请再次输入新密码' }, ({ getFieldValue }) => ({ validator(_, value) { if (!value || getFieldValue('new_password') === value) return Promise.resolve(); return Promise.reject(new Error('两次输入的密码不匹配')) } })]}>
            <Input.Password placeholder="确认密码" style={{ borderRadius: 8 }} />
          </Form.Item>
          <Form.Item style={{ marginBottom: 0, textAlign: 'right', marginTop: 24 }}>
            <Space>
              <Button onClick={() => { setPasswordModalVisible(false); passwordForm.resetFields() }} style={{ borderRadius: 8 }}>取消</Button>
              <Button type="primary" htmlType="submit" loading={loading} style={{ borderRadius: 8 }}>确认重置</Button>
            </Space>
          </Form.Item>
        </Form>
      </Modal>
    </div>
  )
}

export default Profile
