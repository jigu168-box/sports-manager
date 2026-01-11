import React, { useEffect } from 'react'
import { Form, Input, Button, Card, message, Select, DatePicker, Spin } from 'antd'
import { UserOutlined, LockOutlined, MailOutlined, PhoneOutlined, IdcardOutlined } from '@ant-design/icons'
import { useNavigate, Link } from 'react-router-dom'
import { useDispatch, useSelector } from 'react-redux'
import { registerUser, clearError } from '../store/authSlice'

const { Option } = Select

const Register = () => {
  const navigate = useNavigate()
  const dispatch = useDispatch()
  const { loading, error, isAuthenticated } = useSelector(state => state.auth)

  useEffect(() => {
    // 如果已经登录，重定向到首页
    if (isAuthenticated) {
      navigate('/')
    }
  }, [isAuthenticated, navigate])

  useEffect(() => {
    // 清除之前的错误
    dispatch(clearError())
  }, [dispatch])

  useEffect(() => {
    // 显示错误消息
    if (error) {
      message.error(error)
    }
  }, [error])

  const onFinish = async (values) => {
    try {
      // 处理表单数据，移除确认密码字段
      const { confirmPassword, ...formData } = values
      
      // 处理日期格式
      if (formData.birth_date) {
        formData.birth_date = formData.birth_date.format('YYYY-MM-DD')
      }
      
      console.log('提交的注册数据:', formData)
      
      const result = await dispatch(registerUser(formData))
      if (registerUser.fulfilled.match(result)) {
        message.success('注册成功，请登录')
        navigate('/login')
      }
    } catch (err) {
      console.error('Register error:', err)
      message.error('注册失败，请重试')
    }
  }

  const onFinishFailed = (errorInfo) => {
    console.log('表单验证失败:', errorInfo)
    message.error('请检查表单信息')
  }

  return (
    <div style={{
      minHeight: '100vh',
      display: 'flex',
      alignItems: 'center',
      justifyContent: 'center',
      background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
      padding: '20px'
    }}>
      <Card
        title="用户注册"
        style={{
          width: 500,
          boxShadow: '0 4px 12px rgba(0,0,0,0.15)'
        }}
        headStyle={{
          textAlign: 'center',
          fontSize: '20px',
          fontWeight: 'bold'
        }}
      >
        <Spin spinning={loading}>
          <Form
            name="register"
            onFinish={onFinish}
            onFinishFailed={onFinishFailed}
            autoComplete="off"
            layout="vertical"
            scrollToFirstError
          >
            <Form.Item
              name="username"
              label="用户名"
              rules={[
                {
                  required: true,
                  message: '请输入用户名!',
                },
                {
                  min: 3,
                  max: 20,
                  message: '用户名长度为3-20个字符!',
                },
                {
                  pattern: /^[a-zA-Z0-9_]+$/,
                  message: '用户名只能包含字母、数字和下划线!',
                },
              ]}
            >
              <Input
                prefix={<UserOutlined />}
                placeholder="用户名"
                maxLength={20}
              />
            </Form.Item>

            <Form.Item
              name="real_name"
              label="真实姓名"
              rules={[
                {
                  required: true,
                  message: '请输入真实姓名!',
                },
                {
                  min: 2,
                  max: 10,
                  message: '姓名长度为2-10个字符!',
                },
              ]}
            >
              <Input
                prefix={<IdcardOutlined />}
                placeholder="真实姓名"
                maxLength={10}
              />
            </Form.Item>

            <Form.Item
              name="email"
              label="邮箱"
              rules={[
                {
                  type: 'email',
                  message: '请输入有效的邮箱地址!',
                },
              ]}
            >
              <Input
                prefix={<MailOutlined />}
                placeholder="邮箱（可选）"
              />
            </Form.Item>

            <Form.Item
              name="phone"
              label="手机号"
              rules={[
                {
                  pattern: /^1[3-9]\d{9}$/,
                  message: '请输入有效的手机号码!',
                },
              ]}
            >
              <Input
                prefix={<PhoneOutlined />}
                placeholder="手机号（可选）"
                maxLength={11}
              />
            </Form.Item>

            <Form.Item
              name="gender"
              label="性别"
            >
              <Select placeholder="请选择性别">
                <Option value="male">男</Option>
                <Option value="female">女</Option>
              </Select>
            </Form.Item>

            <Form.Item
              name="birth_date"
              label="出生日期"
            >
              <DatePicker
                style={{ width: '100%' }}
                placeholder="选择出生日期"
                format="YYYY-MM-DD"
              />
            </Form.Item>

            <Form.Item
              name="role"
              label="角色"
              rules={[
                {
                  required: true,
                  message: '请选择角色!',
                },
              ]}
            >
              <Select placeholder="请选择角色">
                <Option value="teacher">教师</Option>
                <Option value="student">学生</Option>
              </Select>
            </Form.Item>

            <Form.Item
              name="password"
              label="密码"
              rules={[
                {
                  required: true,
                  message: '请输入密码!',
                },
                {
                  min: 6,
                  max: 20,
                  message: '密码长度为6-20个字符!',
                },
              ]}
            >
              <Input.Password
                prefix={<LockOutlined />}
                placeholder="密码"
                maxLength={20}
              />
            </Form.Item>

            <Form.Item
              name="confirmPassword"
              label="确认密码"
              dependencies={['password']}
              rules={[
                {
                  required: true,
                  message: '请确认密码!',
                },
                ({ getFieldValue }) => ({
                  validator(_, value) {
                    if (!value || getFieldValue('password') === value) {
                      return Promise.resolve()
                    }
                    return Promise.reject(new Error('两次输入的密码不一致!'))
                  },
                }),
              ]}
            >
              <Input.Password
                prefix={<LockOutlined />}
                placeholder="确认密码"
                maxLength={20}
              />
            </Form.Item>

            <Form.Item>
              <Button
                type="primary"
                htmlType="submit"
                style={{ width: '100%' }}
                loading={loading}
                size="large"
              >
                注册
              </Button>
            </Form.Item>

            <div style={{ textAlign: 'center' }}>
              已有账号？ <Link to="/login">立即登录</Link>
            </div>
          </Form>
        </Spin>
      </Card>
    </div>
  )
}

export default Register