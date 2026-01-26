import React, { useEffect, useState, useMemo } from 'react'
import { Row, Col, Typography, Spin, Empty, Select, Space } from 'antd'
import { useSelector, useDispatch } from 'react-redux'
import { fetchPhysicalTestStatistics } from '../../../store/physicalTestSlice'

// 导入新组件
import ProgressGauges from './components/ProgressGauges'
import ItemProgressGrid from './components/ItemProgressGrid'
import ClassProgressList from './components/ClassProgressList'

// 导入样式
import './PhysicalTestDashboard.css'

const { Title } = Typography

const PhysicalTestDashboard = () => {
  const dispatch = useDispatch()
  const {
    statistics
  } = useSelector(state => state.physicalTest)

  const statisticsLoading = statistics.loading

  // 学年选择状态
  const currentYear = new Date().getFullYear()
  const academicYears = useMemo(() => [
    `${currentYear}-${currentYear + 1}`,
    `${currentYear - 1}-${currentYear}`,
    `${currentYear - 2}-${currentYear - 1}`,
  ], [currentYear])

  const [selectedAcademicYear, setSelectedAcademicYear] = useState(academicYears[0])

  useEffect(() => {
    // 获取统计数据 - 传入学年参数
    // 获取统计数据 - 传入学年参数
    dispatch(fetchPhysicalTestStatistics({ academic_year: selectedAcademicYear }))
  }, [dispatch, selectedAcademicYear])

  const handleAcademicYearChange = (value) => {
    setSelectedAcademicYear(value)
  }

  if (statisticsLoading) {
    return (
      <div className="pt-dashboard-container" style={{ display: 'flex', justifyContent: 'center', alignItems: 'center', height: '100%' }}>
        <Spin size="large" tip="正在加载实时监控数据...">
          <div style={{ padding: 50 }} />
        </Spin>
      </div>
    )
  }

  // 如果没有数据，显示缺省页
  if (!statistics.summary || statistics.summary.total_students === 0) {
    return (
      <div className="pt-dashboard-container">
        <div style={{ marginBottom: 24, display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <div>
            <Title level={2} style={{ margin: 0 }}>体测进度实时看板</Title>
            <Typography.Text type="secondary">实时监控全校体测完成进度与质量</Typography.Text>
          </div>
          <Select
            value={selectedAcademicYear}
            onChange={handleAcademicYearChange}
            style={{ width: 140 }}
            options={academicYears.map(year => ({ value: year, label: year + ' 学年' }))}
          />
        </div>
        <Empty description={`${selectedAcademicYear} 学年暂无体测数据，请先录入成绩`} />
      </div>
    )
  }

  return (
    <div className="pt-dashboard-container">
      <div style={{ marginBottom: 24, display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <div>
          <Title level={2} style={{ margin: 0 }}>体测进度实时看板</Title>
          <Typography.Text type="secondary">实时监控全校体测完成进度与质量</Typography.Text>
        </div>
        <Space>
          <Typography.Text type="secondary">学年：</Typography.Text>
          <Select
            value={selectedAcademicYear}
            onChange={handleAcademicYearChange}
            style={{ width: 140 }}
            options={academicYears.map(year => ({ value: year, label: year + ' 学年' }))}
          />
        </Space>
      </div>

      <Row gutter={[24, 24]} className="dashboard-main-row">
        {/* 左侧主内容区域 */}
        <Col xs={24} lg={16} className="full-height-col">
          <div className="scrollable-left-column">
            {/* 1. 总览进度 (含年级明细) */}
            <div style={{ marginBottom: 16 }}>
              <Title level={4} className="section-title">核心进度概览</Title>
              <ProgressGauges statistics={statistics} />
            </div>

            {/* 2. 单项测试完成度 */}
            <div>
              <Title level={4} className="section-title">测试项目完成占比</Title>
              <ItemProgressGrid items={statistics.itemCompletion} />
            </div>
          </div>
        </Col>

        {/* 右侧侧边栏 */}
        <Col xs={24} lg={8} className="full-height-col">
          <div className="right-sidebar-wrapper">
            {/* 3. 班级进度红黑榜 */}
            <div style={{ flex: '0 0 auto' }}>
              <Title level={4} className="section-title">班级进度排行</Title>
            </div>
            <div style={{ flex: 1, minHeight: 0, display: 'flex', flexDirection: 'column' }}>
              <ClassProgressList classes={statistics.classProgress} />
            </div>
          </div>
        </Col>
      </Row>
    </div>
  )
}

export default PhysicalTestDashboard
