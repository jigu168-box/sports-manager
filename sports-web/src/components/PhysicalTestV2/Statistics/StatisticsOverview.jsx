import React, { useState, useEffect } from 'react'
import { 
  Card, 
  Row, 
  Col, 
  Select, 
  DatePicker, 
  Button,
  Space,
  Spin
} from 'antd'
import { BarChartOutlined, PieChartOutlined, LineChartOutlined } from '@ant-design/icons'
import { useSelector, useDispatch } from 'react-redux'
import { fetchPhysicalTestStatistics } from '../../../store/physicalTestSlice'
import StatisticsCards from '../Dashboard/StatisticsCards'
import GradeDistributionChart from './GradeDistributionChart'
import ScoreDistributionChart from './ScoreDistributionChart'
import ComparisonCharts from './ComparisonCharts'

const { Option } = Select
const { RangePicker } = DatePicker

const StatisticsOverview = () => {
  const dispatch = useDispatch()
  const { statistics, statisticsLoading } = useSelector(state => state.physicalTest)
  const [filters, setFilters] = useState({})

  useEffect(() => {
    dispatch(fetchPhysicalTestStatistics(filters))
  }, [dispatch, filters])

  const handleFilterChange = (key, value) => {
    setFilters(prev => ({
      ...prev,
      [key]: value
    }))
  }

  const handleReset = () => {
    setFilters({})
  }

  const handleRefresh = () => {
    dispatch(fetchPhysicalTestStatistics(filters))
  }

  if (statisticsLoading) {
    return (
      <div style={{ textAlign: 'center', padding: '50px' }}>
        <Spin size="large" />
      </div>
    )
  }

  return (
    <div>
      {/* 筛选条件 */}
      <Card size="small" style={{ marginBottom: 16 }}>
        <Row gutter={16} align="middle">
          <Col>
            <Space>
              <span>年级：</span>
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
            </Space>
          </Col>
          
          <Col>
            <Space>
              <span>班级：</span>
              <Select
                placeholder="选择班级"
                style={{ width: 120 }}
                allowClear
                value={filters.className}
                onChange={(value) => handleFilterChange('className', value)}
              >
                <Option value="1班">1班</Option>
                <Option value="2班">2班</Option>
                <Option value="3班">3班</Option>
                <Option value="4班">4班</Option>
              </Select>
            </Space>
          </Col>
          
          <Col>
            <Space>
              <span>学年：</span>
              <Select
                placeholder="选择学年"
                style={{ width: 150 }}
                allowClear
                value={filters.schoolYear}
                onChange={(value) => handleFilterChange('schoolYear', value)}
              >
                <Option value="2025-2026">2025-2026学年</Option>
                <Option value="2024-2025">2024-2025学年</Option>
                <Option value="2023-2024">2023-2024学年</Option>
              </Select>
            </Space>
          </Col>
          
          <Col>
            <Space>
              <span>测试日期：</span>
              <RangePicker
                value={filters.dateRange}
                onChange={(dates) => handleFilterChange('dateRange', dates)}
              />
            </Space>
          </Col>
          
          <Col>
            <Space>
              <Button onClick={handleReset}>重置</Button>
              <Button type="primary" onClick={handleRefresh}>刷新</Button>
            </Space>
          </Col>
        </Row>
      </Card>

      {/* 统计卡片 */}
      <StatisticsCards statistics={statistics} loading={statisticsLoading} />

      {/* 图表区域 */}
      <Row gutter={[16, 16]} style={{ marginTop: 16 }}>
        {/* 成绩等级分布 */}
        <Col xs={24} lg={12}>
          <Card 
            title={
              <Space>
                <PieChartOutlined />
                成绩等级分布
              </Space>
            }
            variant="borderless"
          >
            <GradeDistributionChart data={statistics.gradeDistribution} />
          </Card>
        </Col>

        {/* 分数分布 */}
        <Col xs={24} lg={12}>
          <Card 
            title={
              <Space>
                <BarChartOutlined />
                分数分布
              </Space>
            }
            variant="borderless"
          >
            <ScoreDistributionChart data={statistics.scoreDistribution} />
          </Card>
        </Col>
      </Row>

      <Row gutter={[16, 16]} style={{ marginTop: 16 }}>
        {/* 年级对比 */}
        <Col xs={24} lg={12}>
          <Card 
            title={
              <Space>
                <LineChartOutlined />
                年级对比
              </Space>
            }
            variant="borderless"
          >
            <ComparisonCharts 
              data={statistics.gradeComparison} 
              type="grade"
            />
          </Card>
        </Col>

        {/* 性别对比 */}
        <Col xs={24} lg={12}>
          <Card 
            title={
              <Space>
                <BarChartOutlined />
                性别对比
              </Space>
            }
            variant="borderless"
          >
            <ComparisonCharts 
              data={statistics.genderComparison} 
              type="gender"
            />
          </Card>
        </Col>
      </Row>

      {/* 项目分析 */}
      <Row gutter={[16, 16]} style={{ marginTop: 16 }}>
        <Col span={24}>
          <Card 
            title={
              <Space>
                <BarChartOutlined />
                测试项目分析
              </Space>
            }
            variant="borderless"
          >
            <ComparisonCharts 
              data={statistics.itemAnalysis} 
              type="item"
            />
          </Card>
        </Col>
      </Row>
    </div>
  )
}

export default StatisticsOverview