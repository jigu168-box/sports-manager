/**
 * 体测统计分析页面 V2
 * 全面优化版本
 */
import React, { useEffect, useState } from 'react'
import { 
  Row, Col, Card, Statistic, Tabs, Spin, Button, Space, 
  Select, DatePicker, message, Empty, Tooltip 
} from 'antd'
import { 
  Bar, Pie, Column, Line 
} from '@ant-design/charts'
import {
  ReloadOutlined,
  DownloadOutlined,
  FilterOutlined,
  TrophyOutlined,
  TeamOutlined,
  CheckCircleOutlined,
  CloseCircleOutlined
} from '@ant-design/icons'
import { useSelector, useDispatch } from 'react-redux'
import { fetchStatistics } from '../../store/physicalTestSlice'
import './StatisticsChartsV2.css'

const { Option } = Select
const { RangePicker } = DatePicker

const StatisticsChartsV2 = () => {
  const dispatch = useDispatch()
  const { statistics, loading } = useSelector(state => state.physicalTest)
  
  // 筛选条件
  const [filters, setFilters] = useState({
    grade: null,
    className: null,
    dateRange: null
  })

  useEffect(() => {
    loadData()
  }, [dispatch, filters])

  const loadData = () => {
    dispatch(fetchStatistics(filters))
  }

  const handleFilterChange = (key, value) => {
    setFilters(prev => ({ ...prev, [key]: value }))
  }

  const handleReset = () => {
    setFilters({ grade: null, className: null, dateRange: null })
  }

  const handleExport = () => {
    message.info('导出功能开发中...')
  }

  // 从Redux状态获取数据
  const summary = statistics.summary || {}
  const charts = statistics.charts || {}
  const scoreDistributionData = charts.scoreDistribution || []
  const gradeDistributionData = charts.gradeDistribution || []
  const gradeComparisonData = charts.gradeComparison || []
  const genderComparisonData = charts.genderComparison || []
  const itemAnalysisData = charts.itemAnalysis || []

  // 加载状态
  if (loading && !statistics.summary) {
    return (
      <div className="statistics-loading">
        <Spin size="large" tip="加载统计数据中..." />
      </div>
    )
  }

  // 图表配置
  const barConfig = {
    data: scoreDistributionData,
    xField: 'range',
    yField: 'count',
    color: '#1890ff',
    label: {
      position: 'top',
      style: {
        fill: '#000',
        fontSize: 12,
      }
    },
    meta: {
      range: { alias: '分数区间' },
      count: { alias: '人数' }
    }
  }

  const pieConfig = {
    data: gradeDistributionData,
    angleField: 'count',
    colorField: 'grade',
    radius: 0.8,
    label: {
      type: 'outer',
      content: '{name} {percentage}'
    },
    interactions: [{ type: 'element-active' }],
    legend: {
      position: 'bottom'
    }
  }

  const gradeColumnConfig = {
    data: gradeComparisonData,
    xField: 'grade',
    yField: 'score',
    color: '#1890ff',
    label: {
      position: 'top',
      style: {
        fill: '#000',
        fontSize: 12,
      }
    },
    meta: {
      grade: { alias: '年级' },
      score: { alias: '平均分' }
    }
  }

  const genderColumnConfig = {
    data: genderComparisonData.map(item => ({
      ...item,
      gender: item.gender === 'male' ? '男生' : item.gender === 'female' ? '女生' : item.gender
    })),
    xField: 'gender',
    yField: 'score',
    seriesField: 'gender',
    color: ({ gender }) => gender === '男生' ? '#1890ff' : '#ff4d4f',
    label: {
      position: 'top',
      style: {
        fill: '#000',
        fontSize: 12,
      }
    },
    meta: {
      gender: { alias: '性别' },
      score: { alias: '平均分' }
    }
  }

  const itemColumnConfig = {
    data: itemAnalysisData,
    xField: 'item',
    yField: 'score',
    color: ({ score }) => {
      if (score >= 90) return '#52c41a'
      if (score >= 80) return '#1890ff'
      if (score >= 60) return '#faad14'
      return '#ff4d4f'
    },
    label: {
      position: 'top',
      style: {
        fill: '#000',
        fontSize: 11,
      }
    },
    meta: {
      item: { alias: '测试项目' },
      score: { alias: '平均分' }
    }
  }

  const itemLineConfig = {
    data: itemAnalysisData,
    xField: 'item',
    yField: 'score',
    point: {
      size: 5,
      shape: 'circle',
    },
    label: {
      style: {
        fill: '#000',
        fontSize: 11,
      }
    },
    meta: {
      item: { alias: '测试项目' },
      score: { alias: '平均分' }
    }
  }

  return (
    <div className="statistics-charts-v2">
      {/* 头部工具栏 */}
      <Card className="toolbar-card" bordered={false}>
        <Row justify="space-between" align="middle">
          <Col>
            <Space size="middle">
              <Select
                placeholder="选择年级"
                style={{ width: 120 }}
                allowClear
                value={filters.grade}
                onChange={(value) => handleFilterChange('grade', value)}
              >
                <Option value="一年级">一年级</Option>
                <Option value="二年级">二年级</Option>
                <Option value="三年级">三年级</Option>
                <Option value="四年级">四年级</Option>
                <Option value="五年级">五年级</Option>
                <Option value="六年级">六年级</Option>
              </Select>

              <Button 
                icon={<FilterOutlined />}
                onClick={handleReset}
              >
                重置筛选
              </Button>
            </Space>
          </Col>

          <Col>
            <Space>
              <Button 
                icon={<ReloadOutlined />}
                onClick={loadData}
                loading={loading}
              >
                刷新
              </Button>
              <Button 
                type="primary"
                icon={<DownloadOutlined />}
                onClick={handleExport}
              >
                导出报告
              </Button>
            </Space>
          </Col>
        </Row>
      </Card>

      {/* 关键指标卡片 */}
      <Row gutter={[16, 16]} className="statistics-cards">
        <Col xs={24} sm={12} lg={6}>
          <Card>
            <Statistic
              title="总测试人数"
              value={summary.testedStudents || 0}
              prefix={<TeamOutlined />}
              suffix="人"
            />
          </Card>
        </Col>
        <Col xs={24} sm={12} lg={6}>
          <Card>
            <Statistic
              title="平均分"
              value={summary.averageScore || 0}
              precision={1}
              prefix={<TrophyOutlined />}
              suffix="分"
              valueStyle={{ color: '#1890ff' }}
            />
          </Card>
        </Col>
        <Col xs={24} sm={12} lg={6}>
          <Card>
            <Statistic
              title="优秀率"
              value={summary.excellentRate || 0}
              precision={1}
              prefix={<CheckCircleOutlined />}
              suffix="%"
              valueStyle={{ color: '#52c41a' }}
            />
          </Card>
        </Col>
        <Col xs={24} sm={12} lg={6}>
          <Card>
            <Statistic
              title="及格率"
              value={summary.passRate || 0}
              precision={1}
              prefix={<CheckCircleOutlined />}
              suffix="%"
              valueStyle={{ color: summary.passRate >= 90 ? '#52c41a' : '#faad14' }}
            />
          </Card>
        </Col>
      </Row>

      {/* 图表区域 */}
      <Card className="charts-card" bordered={false}>
        <Tabs defaultActiveKey="1">
          {/* 总分分布 */}
          <Tabs.TabPane tab="📊 总分分布" key="1">
            <Row gutter={[16, 16]}>
              <Col xs={24} lg={12}>
                <Card title="分数区间分布" bordered={false}>
                  {scoreDistributionData.length > 0 ? (
                    <Bar {...barConfig} height={350} />
                  ) : (
                    <Empty description="暂无分数分布数据" style={{ padding: '80px 0' }} />
                  )}
                </Card>
              </Col>
              <Col xs={24} lg={12}>
                <Card title="等级分布" bordered={false}>
                  {gradeDistributionData.length > 0 ? (
                    <Pie {...pieConfig} height={350} />
                  ) : (
                    <Empty description="暂无等级分布数据" style={{ padding: '80px 0' }} />
                  )}
                </Card>
              </Col>
            </Row>
          </Tabs.TabPane>

          {/* 对比分析 */}
          <Tabs.TabPane tab="📈 对比分析" key="2">
            <Row gutter={[16, 16]}>
              <Col xs={24} lg={12}>
                <Card title="年级成绩对比" bordered={false}>
                  {gradeComparisonData.length > 0 ? (
                    <Column {...gradeColumnConfig} height={350} />
                  ) : (
                    <Empty description="暂无年级对比数据" style={{ padding: '80px 0' }} />
                  )}
                </Card>
              </Col>
              <Col xs={24} lg={12}>
                <Card title="性别成绩对比" bordered={false}>
                  {genderComparisonData.length > 0 ? (
                    <Column {...genderColumnConfig} height={350} />
                  ) : (
                    <Empty description="暂无性别对比数据" style={{ padding: '80px 0' }} />
                  )}
                </Card>
              </Col>
            </Row>
          </Tabs.TabPane>

          {/* 单项分析 */}
          <Tabs.TabPane tab="🎯 单项分析" key="3">
            <Row gutter={[16, 16]}>
              <Col xs={24} lg={12}>
                <Card title="单项成绩柱状图" bordered={false}>
                  {itemAnalysisData.length > 0 ? (
                    <Column {...itemColumnConfig} height={350} />
                  ) : (
                    <Empty description="暂无单项分析数据" style={{ padding: '80px 0' }} />
                  )}
                </Card>
              </Col>
              <Col xs={24} lg={12}>
                <Card title="单项成绩趋势" bordered={false}>
                  {itemAnalysisData.length > 0 ? (
                    <Line {...itemLineConfig} height={350} />
                  ) : (
                    <Empty description="暂无单项分析数据" style={{ padding: '80px 0' }} />
                  )}
                </Card>
              </Col>
            </Row>
          </Tabs.TabPane>
        </Tabs>
      </Card>

      {/* 页脚信息 */}
      <div className="statistics-footer">
        <p>数据更新时间: {new Date().toLocaleString()}</p>
      </div>
    </div>
  )
}

export default StatisticsChartsV2
