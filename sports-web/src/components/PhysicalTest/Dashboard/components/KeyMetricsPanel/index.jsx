/**
 * 关键指标面板
 * 展示6个核心指标卡片
 */
import React from 'react'
import { Row, Col } from 'antd'
import MetricCard from './MetricCard'
import { 
  UserOutlined, 
  CheckCircleOutlined, 
  TrophyOutlined,
  RiseOutlined,
  SmileOutlined,
  PercentageOutlined 
} from '@ant-design/icons'
import styles from './styles.module.css'

const KeyMetricsPanel = ({ statistics }) => {
  const { summary = {} } = statistics

  const metrics = [
    {
      title: '学生总数',
      value: summary.totalStudents || 0,
      suffix: '人',
      icon: <UserOutlined />,
      gradient: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
      color: '#667eea'
    },
    {
      title: '已测试学生',
      value: summary.testedStudents || 0,
      suffix: '人',
      icon: <CheckCircleOutlined />,
      gradient: 'linear-gradient(135deg, #11998e 0%, #38ef7d 100%)',
      color: '#11998e'
    },
    {
      title: '平均分',
      value: summary.averageScore || 0,
      suffix: '分',
      precision: 1,
      icon: <TrophyOutlined />,
      gradient: 'linear-gradient(135deg, #4facfe 0%, #00f2fe 100%)',
      color: '#4facfe'
    },
    {
      title: '优秀率',
      value: summary.excellentRate || 0,
      suffix: '%',
      precision: 1,
      icon: <RiseOutlined />,
      gradient: 'linear-gradient(135deg, #fa709a 0%, #fee140 100%)',
      color: '#fa709a'
    },
    {
      title: '良好率',
      value: summary.goodRate || 0,
      suffix: '%',
      precision: 1,
      icon: <SmileOutlined />,
      gradient: 'linear-gradient(135deg, #30cfd0 0%, #330867 100%)',
      color: '#30cfd0'
    },
    {
      title: '测试完成率',
      value: summary.totalStudents > 0 
        ? (summary.testedStudents / summary.totalStudents * 100) 
        : 0,
      suffix: '%',
      precision: 1,
      icon: <PercentageOutlined />,
      gradient: 'linear-gradient(135deg, #a8edea 0%, #fed6e3 100%)',
      color: '#a8edea'
    }
  ]

  return (
    <div className={styles.panel}>
      <Row gutter={[16, 16]}>
        {metrics.map((metric, index) => (
          <Col xs={24} sm={12} md={8} lg={4} key={index}>
            <MetricCard {...metric} delay={index * 100} />
          </Col>
        ))}
      </Row>
    </div>
  )
}

export default KeyMetricsPanel
