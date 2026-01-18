/**
 * 体测数据驾驶舱 V2
 * 完整版本 - 数据驾驶舱风格
 */
import React, { useEffect, useState, useRef } from 'react'
import { Card, Row, Col, Button, Space, Spin, message, Select, Alert } from 'antd'
import { 
  DownloadOutlined, 
  ReloadOutlined, 
  FilterOutlined 
} from '@ant-design/icons'
import { useSelector, useDispatch } from 'react-redux'
import { fetchPhysicalTestStatistics } from '../../store/physicalTestSlice'
import KeyMetricsPanel from '../../components/PhysicalTestV2/Dashboard/components/KeyMetricsPanel'
import ChartsSection from '../../components/PhysicalTestV2/Dashboard/components/ChartsSection'
import DataTable from '../../components/PhysicalTestV2/Dashboard/components/DataTable'
import { exportToPDF } from '../../components/PhysicalTestV2/Dashboard/utils/pdfExporter'
import styles from './DashboardV2.module.css'
import '../../styles/dashboard-fix.css'

const { Option } = Select

const DashboardV2 = () => {
  const dispatch = useDispatch()
  const dashboardRef = useRef(null)
  const [exporting, setExporting] = useState(false)
  const [filters, setFilters] = useState({
    grade: null,
    dateRange: null
  })

  const { statistics, loading } = useSelector(state => state.physicalTest)

  useEffect(() => {
    console.log('✅ 体测数据驾驶舱V2 已加载')
    loadData()
  }, [dispatch, filters])

  const loadData = () => {
    dispatch(fetchPhysicalTestStatistics(filters))
  }

  const handleExportPDF = async () => {
    try {
      setExporting(true)
      message.loading({ content: '正在生成PDF...', key: 'pdf-export', duration: 0 })
      
      await exportToPDF(dashboardRef.current, {
        filename: `体测数据分析报告_${new Date().toLocaleDateString()}.pdf`,
        title: '体测数据分析报告',
        statistics: statistics
      })
      
      message.success({ content: 'PDF导出成功！', key: 'pdf-export' })
    } catch (error) {
      console.error('PDF导出失败:', error)
      message.error({ content: 'PDF导出失败，请重试', key: 'pdf-export' })
    } finally {
      setExporting(false)
    }
  }

  const handleFilterChange = (key, value) => {
    setFilters(prev => ({ ...prev, [key]: value }))
  }

  const handleReset = () => {
    setFilters({ grade: null, dateRange: null })
  }

  if (loading && !statistics.summary) {
    return (
      <div style={{ 
        display: 'flex', 
        justifyContent: 'center', 
        alignItems: 'center',
        minHeight: '60vh' 
      }}>
        <Spin size="large" tip="加载数据中..." />
      </div>
    )
  }

  return (
    <div className={styles.dashboardContainer}>
      {/* 头部工具栏 */}
      <div className={styles.header}>
        <div className={styles.title}>
          <h1>📊 体测数据驾驶舱</h1>
          <p className={styles.subtitle}>
            全面掌握体测数据，科学分析学生体质健康状况
          </p>
        </div>
        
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
            icon={<ReloadOutlined />}
            onClick={loadData}
          >
            刷新
          </Button>

          <Button 
            icon={<FilterOutlined />}
            onClick={handleReset}
          >
            重置筛选
          </Button>

          <Button 
            type="primary"
            icon={<DownloadOutlined />}
            onClick={handleExportPDF}
            loading={exporting}
          >
            导出PDF
          </Button>
        </Space>
      </div>

      {/* 主内容区域 */}
      <div ref={dashboardRef}>
        {/* 关键指标面板 */}
        <KeyMetricsPanel statistics={statistics} />

        {/* 图表区域 */}
        <ChartsSection statistics={statistics} />

        {/* 详细数据表 */}
        <DataTable filters={filters} />
      </div>

      {/* 页脚信息 */}
      <div className={styles.footer}>
        <p>数据更新时间: {new Date().toLocaleString()}</p>
        <p>体育教学辅助系统 © 2026</p>
      </div>
    </div>
  )
}

export default DashboardV2
