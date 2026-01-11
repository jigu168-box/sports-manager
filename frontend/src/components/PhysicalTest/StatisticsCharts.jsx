import React, { useEffect } from 'react'
import { Row, Col, Typography, Tabs, Spin } from 'antd'
import { Bar, Pie, Radar, Column } from '@ant-design/charts'
import { useSelector, useDispatch } from 'react-redux'
import { fetchPhysicalTestStatistics } from '../../store/physicalTestSlice'

const { Title } = Typography
const { TabPane } = Tabs

const StatisticsCharts = () => {
  const dispatch = useDispatch()
  const { statistics, statisticsLoading, error } = useSelector(state => state.physicalTest)
  
  useEffect(() => {
    dispatch(fetchPhysicalTestStatistics())
  }, [dispatch])
  
  if (statisticsLoading) {
    return (
      <div style={{ textAlign: 'center', padding: '50px' }}>
        <Spin size="large" />
      </div>
    )
  }
  
  if (error) {
    return (
      <div style={{ textAlign: 'center', padding: '50px', color: '#ff4d4f' }}>
        加载图表数据失败: {error}
      </div>
    )
  }
  
  // 从Redux状态获取数据
  const scoreDistributionData = statistics.scoreDistribution || []
  const gradeDistributionData = statistics.gradeDistribution || []
  const gradeComparisonData = statistics.gradeComparison || []
  const genderComparisonData = statistics.genderComparison || []
  const itemAnalysisData = statistics.itemAnalysis || []
  
  // 图表配置
  const barConfig = {
    data: scoreDistributionData,
    xField: 'range',
    yField: 'count',
    seriesField: 'range',
    color: ['#1890ff'],
    label: {
      position: 'middle',
      style: {
        fill: '#FFFFFF',
        opacity: 0.6
      }
    },
    xAxis: {
      label: {
        autoHide: true,
        autoRotate: false
      }
    },
    meta: {
      range: {
        alias: '分数区间'
      },
      count: {
        alias: '人数'
      }
    }
  }
  
  const pieConfig = {
    data: gradeDistributionData,
    angleField: 'count',
    colorField: 'grade',
    radius: 0.8,
    label: {
      type: 'outer'
    },
    interactions: [
      { type: 'element-active' }
    ],
    meta: {
      count: {
        alias: '人数'
      }
    }
  }
  
  const columnConfig = {
    data: gradeComparisonData,
    xField: 'grade',
    yField: 'score',
    color: ['#1890ff'],
    meta: {
      grade: {
        alias: '年级'
      },
      score: {
        alias: '平均分'
      }
    }
  }
  
  const genderColumnConfig = {
    data: genderComparisonData,
    xField: 'gender',
    yField: 'score',
    color: ['#1890ff'],
    meta: {
      gender: {
        alias: '性别'
      },
      score: {
        alias: '平均分'
      }
    }
  }
  
  // 雷达图数据转换
  const radarData = itemAnalysisData.map(item => ({
    subject: item.item,
    '平均成绩': item.score
  }))
  
  const radarConfig = {
    data: radarData,
    xField: 'subject',
    yField: '平均成绩',
    seriesField: 'subject',
    meta: {
      '平均成绩': {
        min: 60,
        max: 100
      }
    }
  }
  
  return (
    <div>
      <Title level={4}>数据图表分析</Title>
      
      <Tabs defaultActiveKey="1">
        <TabPane tab="总分分布" key="1">
          <Row gutter={16}>
            <Col span={12}>
              <div style={{ height: 400 }}>
                {scoreDistributionData.length > 0 ? (
                  <Bar {...barConfig} />
                ) : (
                  <div style={{ textAlign: 'center', paddingTop: '150px' }}>暂无分数分布数据</div>
                )}
              </div>
            </Col>
            <Col span={12}>
              <div style={{ height: 400 }}>
                {gradeDistributionData.length > 0 ? (
                  <Pie {...pieConfig} />
                ) : (
                  <div style={{ textAlign: 'center', paddingTop: '150px' }}>暂无等级分布数据</div>
                )}
              </div>
            </Col>
          </Row>
        </TabPane>
        
        <TabPane tab="对比分析" key="2">
          <Row gutter={16}>
            <Col span={12}>
              <Title level={5}>年级成绩对比</Title>
              <div style={{ height: 400 }}>
                {gradeComparisonData.length > 0 ? (
                  <Column {...columnConfig} />
                ) : (
                  <div style={{ textAlign: 'center', paddingTop: '150px' }}>暂无年级对比数据</div>
                )}
              </div>
            </Col>
            <Col span={12}>
              <Title level={5}>性别成绩对比</Title>
              <div style={{ height: 400 }}>
                {genderComparisonData.length > 0 ? (
                  <Column {...genderColumnConfig} />
                ) : (
                  <div style={{ textAlign: 'center', paddingTop: '150px' }}>暂无性别对比数据</div>
                )}
              </div>
            </Col>
          </Row>
        </TabPane>
        
        <TabPane tab="单项分析" key="3">
          <Row gutter={16}>
            <Col span={12}>
              <Title level={5}>单项成绩雷达图</Title>
              <div style={{ height: 400 }}>
                {itemAnalysisData.length > 0 ? (
                  <Radar {...radarConfig} />
                ) : (
                  <div style={{ textAlign: 'center', paddingTop: '150px' }}>暂无单项分析数据</div>
                )}
              </div>
            </Col>
            <Col span={12}>
              <Title level={5}>单项成绩柱状图</Title>
              <div style={{ height: 400 }}>
                {itemAnalysisData.length > 0 ? (
                  <Column
                    data={itemAnalysisData}
                    xField="item"
                    yField="score"
                    color={['#1890ff']}
                    meta={{
                      item: {
                        alias: '测试项目'
                      },
                      score: {
                        alias: '平均分'
                      }
                    }}
                  />
                ) : (
                  <div style={{ textAlign: 'center', paddingTop: '150px' }}>暂无单项分析数据</div>
                )}
              </div>
            </Col>
          </Row>
        </TabPane>
      </Tabs>
    </div>
  )
}

export default StatisticsCharts