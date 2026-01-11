// Dashboard V2版本 - 使用V2 API
import React, { useEffect, useState } from 'react'
import { useDispatch, useSelector } from 'react-redux'
import { Card, Row, Col, Statistic, Button, Space, Alert, Spin, Switch } from 'antd'
import { 
  UserOutlined, 
  TeamOutlined, 
  BookOutlined, 
  TrophyOutlined,
  ReloadOutlined,
  ApiOutlined
} from '@ant-design/icons'

// V2 Redux actions
import { fetchStudentsV2, fetchClassesV2 } from '../store/dataSliceV2'
import V2UpgradeNotification from '../components/V2UpgradeNotification'

const DashboardV2 = () => {
  const dispatch = useDispatch()
  const [useV2Api, setUseV2Api] = useState(true)
  
  // V2状态
  const authV2 = useSelector(state => state.authV2)
  const dataV2 = useSelector(state => state.dataV2)
  
  // V1状态（用于对比）
  const authV1 = useSelector(state => state.auth)
  const dataV1 = useSelector(state => state.data)
  
  console.log('DashboardV2 - authV2:', authV2)
  console.log('DashboardV2 - dataV2:', dataV2)

  // 获取数据
  const fetchData = async () => {
    if (useV2Api) {
      console.log('使用V2 API获取数据')
      try {
        await Promise.all([
          dispatch(fetchStudentsV2({ page: 1, page_size: 1 })),
          dispatch(fetchClassesV2({ page: 1, page_size: 10 }))
        ])
      } catch (error) {
        console.error('V2 API调用失败:', error)
      }
    } else {
      console.log('使用V1 API获取数据')
      // 这里可以调用V1的actions作为对比
    }
  }

  useEffect(() => {
    fetchData()
  }, [useV2Api])

  // 计算统计数据
  const getStatistics = () => {
    if (useV2Api) {
      return {
        totalStudents: dataV2.students.total || 0,
        totalClasses: dataV2.classes.total || 0,
        loading: dataV2.students.loading || dataV2.classes.loading,
        error: dataV2.students.error || dataV2.classes.error
      }
    } else {
      return {
        totalStudents: dataV1.students?.length || 0,
        totalClasses: dataV1.classes?.length || 0,
        loading: dataV1.loading,
        error: dataV1.error
      }
    }
  }

  const stats = getStatistics()
  const currentUser = useV2Api ? authV2.user : authV1.user

  return (
    <div style={{ padding: '24px' }}>
      {/* V2升级通知 */}
      <V2UpgradeNotification />
      
      {/* 页面标题和API版本切换 */}
      <div style={{ marginBottom: '24px', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <div>
          <h1 style={{ margin: 0, fontSize: '24px', fontWeight: 'bold' }}>
            系统仪表板 {useV2Api ? '(V2)' : '(V1)'}
          </h1>
          <p style={{ margin: '8px 0 0 0', color: '#666' }}>
            欢迎回来，{currentUser?.real_name || currentUser?.username || '用户'}！
          </p>
        </div>
        
        <Space>
          <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
            <ApiOutlined />
            <span>API版本:</span>
            <Switch
              checked={useV2Api}
              onChange={setUseV2Api}
              checkedChildren="V2"
              unCheckedChildren="V1"
            />
          </div>
          <Button 
            icon={<ReloadOutlined />} 
            onClick={fetchData}
            loading={stats.loading}
          >
            刷新数据
          </Button>
        </Space>
      </div>

      {/* 错误提示 */}
      {stats.error && (
        <Alert
          message="数据加载失败"
          description={stats.error}
          type="error"
          showIcon
          closable
          style={{ marginBottom: '24px' }}
        />
      )}

      {/* API状态信息 */}
      <Alert
        message={`当前使用 API ${useV2Api ? 'V2' : 'V1'}`}
        description={
          useV2Api 
            ? '新版API提供更好的性能和功能，支持分页、搜索和高级过滤'
            : '传统API版本，功能稳定但性能较低'
        }
        type={useV2Api ? 'success' : 'warning'}
        showIcon
        style={{ marginBottom: '24px' }}
      />

      {/* 统计卡片 */}
      <Spin spinning={stats.loading}>
        <Row gutter={[16, 16]}>
          <Col xs={24} sm={12} md={6}>
            <Card>
              <Statistic
                title="学生总数"
                value={stats.totalStudents}
                prefix={<UserOutlined />}
                valueStyle={{ color: '#1890ff' }}
              />
              <div style={{ marginTop: '8px', fontSize: '12px', color: '#666' }}>
                {useV2Api ? 'V2 API数据' : 'V1 API数据'}
              </div>
            </Card>
          </Col>
          
          <Col xs={24} sm={12} md={6}>
            <Card>
              <Statistic
                title="班级总数"
                value={stats.totalClasses}
                prefix={<TeamOutlined />}
                valueStyle={{ color: '#52c41a' }}
              />
              <div style={{ marginTop: '8px', fontSize: '12px', color: '#666' }}>
                {useV2Api ? 'V2 API数据' : 'V1 API数据'}
              </div>
            </Card>
          </Col>
          
          <Col xs={24} sm={12} md={6}>
            <Card>
              <Statistic
                title="体测项目"
                value={12}
                prefix={<TrophyOutlined />}
                valueStyle={{ color: '#fa8c16' }}
              />
              <div style={{ marginTop: '8px', fontSize: '12px', color: '#666' }}>
                固定数据
              </div>
            </Card>
          </Col>
          
          <Col xs={24} sm={12} md={6}>
            <Card>
              <Statistic
                title="系统用户"
                value={1}
                prefix={<BookOutlined />}
                valueStyle={{ color: '#eb2f96' }}
              />
              <div style={{ marginTop: '8px', fontSize: '12px', color: '#666' }}>
                当前在线
              </div>
            </Card>
          </Col>
        </Row>
      </Spin>

      {/* 详细信息 */}
      <Row gutter={[16, 16]} style={{ marginTop: '24px' }}>
        <Col xs={24} md={12}>
          <Card title="学生数据详情" extra={<UserOutlined />}>
            {useV2Api ? (
              <div>
                <p><strong>API版本:</strong> V2</p>
                <p><strong>总数:</strong> {dataV2.students.total}</p>
                <p><strong>当前页:</strong> {dataV2.students.page}</p>
                <p><strong>每页数量:</strong> {dataV2.students.pageSize}</p>
                <p><strong>加载状态:</strong> {dataV2.students.loading ? '加载中' : '已完成'}</p>
                <p><strong>数据项数:</strong> {dataV2.students.items.length}</p>
              </div>
            ) : (
              <div>
                <p><strong>API版本:</strong> V1</p>
                <p><strong>数据长度:</strong> {dataV1.students?.length || 0}</p>
                <p><strong>加载状态:</strong> {dataV1.loading ? '加载中' : '已完成'}</p>
              </div>
            )}
          </Card>
        </Col>
        
        <Col xs={24} md={12}>
          <Card title="班级数据详情" extra={<TeamOutlined />}>
            {useV2Api ? (
              <div>
                <p><strong>API版本:</strong> V2</p>
                <p><strong>总数:</strong> {dataV2.classes.total}</p>
                <p><strong>当前页:</strong> {dataV2.classes.page}</p>
                <p><strong>每页数量:</strong> {dataV2.classes.pageSize}</p>
                <p><strong>加载状态:</strong> {dataV2.classes.loading ? '加载中' : '已完成'}</p>
                <p><strong>数据项数:</strong> {dataV2.classes.items.length}</p>
              </div>
            ) : (
              <div>
                <p><strong>API版本:</strong> V1</p>
                <p><strong>数据长度:</strong> {dataV1.classes?.length || 0}</p>
                <p><strong>加载状态:</strong> {dataV1.loading ? '加载中' : '已完成'}</p>
              </div>
            )}
          </Card>
        </Col>
      </Row>

      {/* 认证信息 */}
      <Card title="认证信息" style={{ marginTop: '24px' }}>
        <Row gutter={[16, 16]}>
          <Col xs={24} md={12}>
            <h4>V2认证状态</h4>
            <p><strong>已认证:</strong> {authV2.isAuthenticated ? '是' : '否'}</p>
            <p><strong>用户名:</strong> {authV2.user?.username || '未登录'}</p>
            <p><strong>真实姓名:</strong> {authV2.user?.real_name || '未设置'}</p>
            <p><strong>角色:</strong> {authV2.user?.role || '未设置'}</p>
            <p><strong>Token:</strong> {authV2.token ? `${authV2.token.substring(0, 20)}...` : '无'}</p>
          </Col>
          <Col xs={24} md={12}>
            <h4>V1认证状态</h4>
            <p><strong>已认证:</strong> {authV1.isAuthenticated ? '是' : '否'}</p>
            <p><strong>用户名:</strong> {authV1.user?.username || '未登录'}</p>
            <p><strong>Token:</strong> {authV1.token ? `${authV1.token.substring(0, 20)}...` : '无'}</p>
          </Col>
        </Row>
      </Card>

      {/* 开发信息 */}
      {process.env.NODE_ENV === 'development' && (
        <Card title="开发信息" style={{ marginTop: '24px' }}>
          <Alert
            message="开发模式"
            description="当前处于开发模式，可以切换API版本进行测试对比"
            type="info"
            showIcon
          />
          <div style={{ marginTop: '16px' }}>
            <h4>Redux状态预览:</h4>
            <pre style={{ background: '#f5f5f5', padding: '12px', borderRadius: '4px', fontSize: '12px' }}>
              {JSON.stringify({
                authV2: {
                  isAuthenticated: authV2.isAuthenticated,
                  user: authV2.user?.username,
                  apiVersion: authV2.apiVersion
                },
                dataV2: {
                  students: {
                    total: dataV2.students.total,
                    loading: dataV2.students.loading,
                    itemsCount: dataV2.students.items.length
                  },
                  classes: {
                    total: dataV2.classes.total,
                    loading: dataV2.classes.loading,
                    itemsCount: dataV2.classes.items.length
                  }
                }
              }, null, 2)}
            </pre>
          </div>
        </Card>
      )}
    </div>
  )
}

export default DashboardV2