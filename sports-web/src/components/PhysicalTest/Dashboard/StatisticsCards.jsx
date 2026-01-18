import React from 'react'
import { Card, Row, Col, Statistic } from 'antd'
import { 
  UserOutlined, 
  ExperimentOutlined, 
  CheckCircleOutlined, 
  BarChartOutlined,
  TrophyOutlined,
  ClockCircleOutlined
} from '@ant-design/icons'

const StatisticsCards = ({ statistics, loading }) => {
  const {
    totalStudents = 0,
    testedStudents = 0,
    exemptStudents = 0,
    averageScore = 0,
    excellentRate = 0,
    goodRate = 0,
    passRate = 0,
    failRate = 0
  } = statistics.summary || {}

  const cards = [
    {
      title: '学生总数',
      value: totalStudents,
      icon: <UserOutlined />,
      color: '#3f8600'
    },
    {
      title: '已测试学生',
      value: testedStudents,
      icon: <CheckCircleOutlined />,
      color: '#1890ff'
    },
    {
      title: '免测学生',
      value: exemptStudents,
      icon: <ClockCircleOutlined />,
      color: '#faad14'
    },
    {
      title: '平均分',
      value: averageScore.toFixed(1),
      icon: <BarChartOutlined />,
      color: '#722ed1'
    },
    {
      title: '优秀率',
      value: excellentRate,
      suffix: '%',
      icon: <TrophyOutlined />,
      color: '#52c41a'
    },
    {
      title: '良好率',
      value: goodRate,
      suffix: '%',
      icon: <ExperimentOutlined />,
      color: '#1890ff'
    },
    {
      title: '及格率',
      value: passRate,
      suffix: '%',
      icon: <CheckCircleOutlined />,
      color: '#faad14'
    },
    {
      title: '不及格率',
      value: failRate,
      suffix: '%',
      icon: <UserOutlined />,
      color: '#ff4d4f'
    }
  ]

  return (
    <Row gutter={[16, 16]}>
      {cards.map((card, index) => (
        <Col xs={24} sm={12} md={6} key={index}>
          <Card loading={loading}>
            <Statistic
              title={card.title}
              value={card.value}
              suffix={card.suffix}
              prefix={card.icon}
              styles={{ content: { color: card.color } }}
            />
          </Card>
        </Col>
      ))}
    </Row>
  )
}

export default StatisticsCards