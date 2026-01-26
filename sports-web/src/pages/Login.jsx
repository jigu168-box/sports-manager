import styles from './Login.module.css'
import loginBg from '../assets/login-bg.png'
import { useEffect } from 'react'
import { useDispatch, useSelector } from 'react-redux'
import { useNavigate, Link } from 'react-router-dom'
import { Form, Input, Button, Typography, Card, Spin, message } from 'antd'
import { UserOutlined, LockOutlined } from '@ant-design/icons'
import { loginUser, clearError } from '../store/authSlice'

const { Title, Text } = Typography

const Login = () => {
  const navigate = useNavigate()
  const dispatch = useDispatch()

  const { loading, error, isAuthenticated } = useSelector(state => state.auth)

  useEffect(() => {
    if (isAuthenticated) {
      navigate('/')
    }
  }, [isAuthenticated, navigate])

  useEffect(() => {
    if (error) {
      message.error(error)
      dispatch(clearError())
    }
  }, [error, dispatch])

  const onFinish = async (values) => {
    try {
      await dispatch(loginUser(values)).unwrap()
      message.success('登录成功')
      navigate('/')
    } catch (err) {
      console.error('登录失败:', err)
    }
  }

  return (
    <div className={styles.loginPage} style={{ backgroundImage: `url(${loginBg})` }}>
      <Card className={styles.loginCard} bordered={false}>
        <div className={styles.header}>
          <Title className={styles.title} level={2}>
            体育教学辅助系统
          </Title>
          <Text className={styles.subtitle}>
            ATHLETIC ASSISTANT SYSTEM
          </Text>
        </div>

        <Spin spinning={loading} tip="正在验证身份...">
          <Form
            name="login"
            onFinish={onFinish}
            autoComplete="off"
            size="large"
            layout="vertical"
          >
            <Form.Item
              name="username"
              rules={[{ required: true, message: '请输入用户名' }]}
              className={styles.inputField}
            >
              <Input
                prefix={<UserOutlined />}
                placeholder="用户名"
                bordered={false}
              />
            </Form.Item>

            <Form.Item
              name="password"
              rules={[{ required: true, message: '请输入密码' }]}
              className={styles.inputField}
            >
              <Input.Password
                prefix={<LockOutlined />}
                placeholder="密码"
                bordered={false}
              />
            </Form.Item>

            <Form.Item style={{ marginBottom: 12 }}>
              <Button type="primary" htmlType="submit" block className={styles.submitBtn}>
                立即登录
              </Button>
            </Form.Item>

            <div style={{ textAlign: 'center' }}>
              <Link to="/register" className={styles.registerLink}>
                还没有账号？点击此处快速注册
              </Link>
            </div>
          </Form>
        </Spin>

        <div className={styles.footer}>
          PROFESSIONAL • RELIABLE • EFFICIENT
        </div>
      </Card>

      <div className={styles.signature}>
        集古
      </div>
    </div>
  )
}

export default Login
