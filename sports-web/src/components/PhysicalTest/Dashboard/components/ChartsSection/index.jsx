/**
 * 图表区域
 * 展示4个核心图表
 */
import React from 'react'
import { Row, Col, Card } from 'antd'
import ScoreRadarChart from './ScoreRadarChart'
import GradeTrendChart from './GradeTrendChart'
import ItemAnalysisChart from './ItemAnalysisChart'
import GenderComparisonChart from './GenderComparisonChart'
import styles from './styles.module.css'

const ChartsSection = ({ statistics }) => {
  const { charts = {} } = statistics

  // 调试日志
  console.log('[ChartsSection] statistics:', statistics)
  console.log('[ChartsSection] charts:', charts)
  console.log('[ChartsSection] charts.gradeComparison:', charts.gradeComparison)
  console.log('[ChartsSection] charts.genderComparison:', charts.genderComparison)

  return (
    <div className={styles.chartsSection}>
      <Row gutter={[16, 16]}>
        {/* 成绩分布雷达图 */}
        <Col xs={24} lg={12}>
          <Card 
            title="📊 成绩分布分析" 
            className={styles.chartCard}
            bordered={false}
          >
            <ScoreRadarChart data={charts.scoreDistribution || []} />
          </Card>
        </Col>

        {/* 年级成绩趋势图 */}
        <Col xs={24} lg={12}>
          <Card 
            title="📈 年级成绩趋势" 
            className={styles.chartCard}
            bordered={false}
          >
            <GradeTrendChart data={charts.gradeComparison || []} />
          </Card>
        </Col>

        {/* 项目达标率分析 */}
        <Col xs={24} lg={12}>
          <Card 
            title="🎯 项目达标率分析" 
            className={styles.chartCard}
            bordered={false}
          >
            <ItemAnalysisChart data={charts.itemAnalysis || []} />
          </Card>
        </Col>

        {/* 性别成绩对比 */}
        <Col xs={24} lg={12}>
          <Card 
            title="⚖️ 性别成绩对比" 
            className={styles.chartCard}
            bordered={false}
          >
            <GenderComparisonChart data={charts.genderComparison || []} />
          </Card>
        </Col>
      </Row>
    </div>
  )
}

export default ChartsSection
