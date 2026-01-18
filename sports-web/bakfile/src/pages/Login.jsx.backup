import { useEffect } from 'react'
import { Form, Input, Button, Card, message, Spin } from 'antd'
import { UserOutlined, LockOutlined } from '@ant-design/icons'
import { useNavigate, Link } from 'react-router-dom'
import { useDispatch, useSelector } from 'react-redux'
import { loginUser, clearError } from '../store/authSlice'

const Login = () => {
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
      const result = await dispatch(loginUser(values))
      if (loginUser.fulfilled.match(result)) {
        message.success('登录成功')
        navigate('/')
      }
    } catch (err) {
      console.error('Login error:', err)
    }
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
        style={{
          width: '100%',
          maxWidth: 400,
          borderRadius: 16,
          boxShadow: '0 20px 25px -5px rgba(0, 0, 0, 0.1), 0 10px 10px -5px rgba(0, 0, 0, 0.04)',
          border: 'none',
          overflow: 'hidden'
        }}
      >
        <div style={{
          textAlign: 'center',
          marginBottom: 32,
          padding: '24px 0 0 0'
        }}>
          <div style={{
            width: 80,
            height: 80,
            borderRadius: '50%',
            background: 'linear-gradient(135deg, #1890ff 0%, #52c41a 100%)',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            margin: '0 auto 16px',
            boxShadow: '0 8px 16px rgba(24, 144, 255, 0.3)'
          }}>
            <UserOutlined style={{ fontSize: 32, color: 'white' }} />
          </div>
          <h1 style={{
            fontSize: 24,
            fontWeight: 700,
            color: '#262626',
            margin: '0 0 8px 0'
          }}>
            体育教学辅助系统
          </h1>
          <p style={{
            fontSize: 14,
            color: '#8c8c8c',
            margin: 0
          }}>
            请登录您的账户
          </p>
        </div>

        <Spin spinning={loading}>
          <Form
            name="login"
            onFinish={onFinish}
            autoComplete="off"
            size="large"
            className="enhanced-form"
          >
            <Form.Item
              name="username"
              rules={[
                {
                  required: true,
                  message: '请输入用户名!',
                },
              ]}
            >
              <Input
                prefix={<UserOutlined style={{ color: '#bfbfbf' }} />}
                placeholder="用户名"
                style={{
                  borderRadius: 8,
                  padding: '12px 16px',
                  fontSize: 16
                }}
              />
            </Form.Item>

            <Form.Item
              name="password"
              rules={[
                {
                  required: true,
                  message: '请输入密码!',
                },
              ]}
            >
              <Input.Password
                prefix={<LockOutlined style={{ color: '#bfbfbf' }} />}
                placeholder="密码"
                style={{
                  borderRadius: 8,
                  padding: '12px 16px',
                  fontSize: 16
                }}
              />
            </Form.Item>

            <Form.Item style={{ marginBottom: 16 }}>
              <Button
                type="primary"
                htmlType="submit"
                loading={loading}
                style={{
                  width: '100%',
                  height: 48,
                  borderRadius: 8,
                  fontSize: 16,
                  fontWeight: 600,
                  background: 'linear-gradient(135deg, #1890ff 0%, #52c41a 100%)',
                  border: 'none',
                  boxShadow: '0 4px 12px rgba(24, 144, 255, 0.3)'
                }}
              >
                登录
              </Button>
            </Form.Item>

            <div style={{
              textAlign: 'center',
              fontSize: 14,
              color: '#8c8c8c'
            }}>
              还没有账号？{' '}
              <Link
                to="/register"
                style={{
                  color: '#1890ff',
                  textDecoration: 'none',
                  fontWeight: 500
                }}
              >
                立即注册
              </Link>
            </div>
          </Form>
        </Spin>
      </Card>
    </div>
  )
}

export default Login