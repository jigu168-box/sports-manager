import React, { useEffect } from 'react'
import { Card, Col, Statistic, Spin } from 'antd'
import { UserOutlined, TeamOutlined, CheckCircleOutlined, LineChartOutlined, TrophyOutlined, SmileOutlined, MehOutlined, FrownOutlined } from '@ant-design/icons'
import { useSelector, useDispatch } from 'react-redux'
import { fetchStatistics } from '../../store/physicalTestSlice'

const StatisticsCards = () => {
  const dispatch = useDispatch()
  const { statistics, statisticsLoading, error } = useSelector(state => state.physicalTest)
  
  useEffect(() => {
    dispatch(fetchStatistics())
  }, [dispatch])
  
  if (statisticsLoading) {
    return (
      <Col span={24} style={{ textAlign: 'center', padding: '50px' }}>
        <Spin size="large" />
      </Col>
    )
  }
  
  if (error) {
    return (
      <Col span={24} style={{ textAlign: 'center', padding: '50px', color: '#ff4d4f' }}>
        加载统计数据失败: {error}
      </Col>
    )
  }
  
  const summary = statistics.summary || {}
  
  return (
    <>
      <Col span={6}>
        <Card hoverable>
          <Statistic
            title="总人数"
            value={summary.totalStudents || 0}
            prefix={<UserOutlined />}
            styles={{ content: { color: "#3f8600" } }}
          />
        </Card>
      </Col>
      
      <Col span={6}>
        <Card hoverable>
          <Statistic
            title="参加测试人数"
            value={summary.testedStudents || 0}
            prefix={<TeamOutlined />}
            styles={{ content: { color: "#1890ff" } }}
          />
        </Card>
      </Col>
      
      <Col span={6}>
        <Card hoverable>
          <Statistic
            title="免测人数"
            value={summary.exemptStudents || 0}
            prefix={<CheckCircleOutlined />}
            styles={{ content: { color: "#722ed1" } }}
          />
        </Card>
      </Col>
      
      <Col span={6}>
        <Card hoverable>
          <Statistic
            title="平均分"
            value={summary.averageScore || 0}
            prefix={<LineChartOutlined />}
            precision={1}
            styles={{ content: { color: "#faad14" } }}
          />
        </Card>
      </Col>
      
      <Col span={6}>
        <Card hoverable>
          <Statistic
            title="优秀率"
            value={summary.excellentRate || 0}
            prefix={<TrophyOutlined />}
            suffix="%"
            precision={1}
            styles={{ content: { color: "#f5222d" } }}
          />
        </Card>
      </Col>
      
      <Col span={6}>
        <Card hoverable>
          <Statistic
            title="良好率"
            value={summary.goodRate || 0}
            prefix={<SmileOutlined />}
            suffix="%"
            precision={1}
            styles={{ content: { color: "#52c41a" } }}
          />
        </Card>
      </Col>
      
      <Col span={6}>
        <Card hoverable>
          <Statistic
            title="及格率"
            value={summary.passRate || 0}
            prefix={<MehOutlined />}
            suffix="%"
            precision={1}
            styles={{ content: { color: "#fa8c16" } }}
          />
        </Card>
      </Col>
      
      <Col span={6}>
        <Card hoverable>
          <Statistic
            title="不及格率"
            value={summary.failRate || 0}
            prefix={<FrownOutlined />}
            suffix="%"
            precision={1}
            styles={{ content: { color: "#13c2c2" } }}
          />
        </Card>
      </Col>
    </>
  )
}

export default StatisticsCards