import { useEffect, useState } from 'react'
import { Form, Input, Button, Card, message, Spin, Switch, Alert } from 'antd'
import { UserOutlined, LockOutlined, ApiOutlined } from '@ant-design/icons'
import { useNavigate, Link } from 'react-router-dom'
import { useDispatch, useSelector } from 'react-redux'

// V1 imports
import { loginUser as loginUserV1, clearError as clearErrorV1 } from '../store/authSlice'

// V2 imports
import { loginUserV2, clearError as clearErrorV2, switchApiVersion } from '../store/authSliceV2'

const LoginV2 = () => {
  const navigate = useNavigate()
  const dispatch = useDispatch()
  
  // 本地状态管理API版本
  const [useV2Api, setUseV2Api] = useState(true)
  
  // 安全地获取认证状态
  const authV1 = useSelector(state => {
    try {
      return state?.auth || { loading: false, error: null, isAuthenticated: false }
    } catch (error) {
      console.warn('获取authV1状态失败:', error)
      return { loading: false, error: null, isAuthenticated: false }
    }
  })
  
  const authV2 = useSelector(state => {
    try {
      return state?.authV2 || { loading: false, error: null, isAuthenticated: false }
    } catch (error) {
      console.warn('获取authV2状态失败:', error)
      return { loading: false, error: null, isAuthenticated: false }
    }
  })
  
  const currentAuth = useV2Api ? authV2 : authV1
  const { 
    loading = false, 
    error = null, 
    isAuthenticated = false 
  } = currentAuth || {}

  useEffect(() => {
    // 调试信息
    console.log('LoginV2 组件状态:', {
      useV2Api,
      authV1,
      authV2,
      currentAuth
    })
  }, [useV2Api, authV1, authV2, currentAuth])

  useEffect(() => {
    // 如果已经登录，重定向到首页
    if (isAuthenticated) {
      navigate('/')
    }
  }, [isAuthenticated, navigate])

  useEffect(() => {
    // 清除之前的错误
    if (useV2Api) {
      dispatch(clearErrorV2())
    } else {
      dispatch(clearErrorV1())
    }
  }, [dispatch, useV2Api])

  useEffect(() => {
    // 显示错误消息
    if (error) {
      message.error(error)
    }
  }, [error])

  const onFinish = async (values) => {
    try {
      let result
      if (useV2Api) {
        console.log('使用V2 API登录')
        result = await dispatch(loginUserV2(values))
        if (loginUserV2.fulfilled.match(result)) {
          message.success('登录成功 (API V2)')
          navigate('/')
        }
      } else {
        console.log('使用V1 API登录')
        result = await dispatch(loginUserV1(values))
        if (loginUserV1.fulfilled.match(result)) {
          message.success('登录成功 (API V1)')
          navigate('/')
        }
      }
    } catch (err) {
      console.error('Login error:', err)
    }
  }

  const handleApiVersionChange = (checked) => {
    setUseV2Api(checked)
    dispatch(switchApiVersion(checked ? 'v2' : 'v1'))
    
    // 清除错误状态
    dispatch(clearErrorV1())
    dispatch(clearErrorV2())
    
    message.info(`已切换到 API ${checked ? 'V2' : 'V1'}`)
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
        {/* API版本切换器 */}
        <div style={{
          padding: '16px 24px 0',
          borderBottom: '1px solid #f0f0f0',
          marginBottom: 16
        }}>
          <div style={{
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
            marginBottom: 8
          }}>
            <span style={{
              fontSize: 14,
              color: '#666',
              display: 'flex',
              alignItems: 'center',
              gap: 6
            }}>
              <ApiOutlined />
              API版本:
            </span>
            <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
              <span style={{ fontSize: 12, color: useV2Api ? '#ccc' : '#1890ff' }}>V1</span>
              <Switch
                checked={useV2Api}
                onChange={handleApiVersionChange}
                size="small"
              />
              <span style={{ fontSize: 12, color: useV2Api ? '#1890ff' : '#ccc' }}>V2</span>
            </div>
          </div>
          
          {useV2Api && (
            <Alert
              message="正在使用新版API V2"
              description="新版本提供更好的性能和功能"
              type="info"
              showIcon
              style={{ fontSize: 12 }}
            />
          )}
        </div>

        <div style={{
          textAlign: 'center',
          marginBottom: 32,
          padding: '24px 0 0 0'
        }}>
          <div style={{
            width: 80,
            height: 80,
            borderRadius: '50%',
            background: useV2Api 
              ? 'linear-gradient(135deg, #52c41a 0%, #1890ff 100%)'
              : 'linear-gradient(135deg, #1890ff 0%, #52c41a 100%)',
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
            请登录您的账户 {useV2Api ? '(API V2)' : '(API V1)'}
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
                  background: useV2Api 
                    ? 'linear-gradient(135deg, #52c41a 0%, #1890ff 100%)'
                    : 'linear-gradient(135deg, #1890ff 0%, #52c41a 100%)',
                  border: 'none',
                  boxShadow: '0 4px 12px rgba(24, 144, 255, 0.3)'
                }}
              >
                登录 {useV2Api ? '(V2)' : '(V1)'}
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
            <div>🔧 开发模式</div>
            <div>当前API: {useV2Api ? 'V2 (http://localhost:8001/api/v2)' : 'V1 (http://localhost:8002/api/v1)'}</div>
            <div>测试账号: admin / admin123</div>
          </div>
        )}
      </Card>
    </div>
  )
}

export default LoginV2