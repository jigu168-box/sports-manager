import { useEffect, useState } from 'react'
import { Form, Input, Button, Card, message, Spin, Switch, Alert } from 'antd'
import { UserOutlined, LockOutlined, ApiOutlined } from '@ant-design/icons'
import { useNavigate, Link } from 'react-router-dom'
import { useDispatch, useSelector } from 'react-redux'

// V2 imports only for simplicity
import { loginUserV2, clearError as clearErrorV2 } from '../store/authSliceV2New'

const LoginV2Simple = () => {
  const navigate = useNavigate()
  const dispatch = useDispatch()
  
  // 只使用V2 API
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  
  // 简化的状态获取
  const authV2State = useSelector(state => {
    console.log('Redux state:', state)
    return state?.authV2 || null
  })
  
  console.log('authV2State:', authV2State)
  
  const isAuthenticated = authV2State?.isAuthenticated || false

  useEffect(() => {
    console.log('LoginV2Simple - isAuthenticated changed:', isAuthenticated)
    // 如果已经登录，重定向到首页
    if (isAuthenticated) {
      console.log('V2已认证，准备跳转到首页')
      navigate('/')
    }
  }, [isAuthenticated, navigate])

  useEffect(() => {
    // 清除之前的错误
    dispatch(clearErrorV2())
  }, [dispatch])

  useEffect(() => {
    // 显示错误消息
    if (error) {
      message.error(error)
    }
  }, [error])

  const onFinish = async (values) => {
    try {
      setLoading(true)
      setError(null)
      
      console.log('开始V2登录:', values)
      const result = await dispatch(loginUserV2(values))
      console.log('登录结果:', result)
      
      if (loginUserV2.fulfilled.match(result)) {
        console.log('登录成功，payload:', result.payload)
        message.success('登录成功 (API V2)')
        
        // 不立即跳转，让useEffect处理
        console.log('等待Redux状态更新...')
      } else {
        console.log('登录失败，payload:', result.payload)
        setError(result.payload || '登录失败')
      }
    } catch (err) {
      console.error('Login error:', err)
      setError(err.message || '登录失败')
    } finally {
      setLoading(false)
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
            background: 'linear-gradient(135deg, #52c41a 0%, #1890ff 100%)',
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
            体育教学辅助系统 V2
          </h1>
          <p style={{
            fontSize: 14,
            color: '#8c8c8c',
            margin: 0
          }}>
            请登录您的账户 (API V2)
          </p>
        </div>

        <Alert
          message="使用新版API V2"
          description="新版本提供更好的性能和功能"
          type="info"
          showIcon
          style={{ marginBottom: 16 }}
        />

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
                  background: 'linear-gradient(135deg, #52c41a 0%, #1890ff 100%)',
                  border: 'none',
                  boxShadow: '0 4px 12px rgba(24, 144, 255, 0.3)'
                }}
              >
                登录 (V2)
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

        {/* 开发环境信息 */}
        {process.env.NODE_ENV === 'development' && (
          <div style={{
            marginTop: 16,
            padding: 16,
            background: '#f5f5f5',
            borderRadius: 8,
            fontSize: 12,
            color: '#666'
          }}>
            <div>🔧 开发模式 - API V2</div>
            <div>API地址: http://localhost:8001/api/v2</div>
            <div>测试账号: admin / admin123</div>
            <div>认证状态: {isAuthenticated ? '已登录' : '未登录'}</div>
          </div>
        )}
      </Card>
    </div>
  )
}

export default LoginV2Simple