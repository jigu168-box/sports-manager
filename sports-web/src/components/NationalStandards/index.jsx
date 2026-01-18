/**
 * 国家体质健康标准管理 - 主组件
 * 
 * 功能：
 * - 查看和管理国家体质健康标准
 * - 按版本、年级、性别筛选
 * - 编辑评分标准
 * - 导入导出数据
 */

import { useState, useEffect, useCallback, useMemo } from 'react'
import { Card, Typography, message, Spin } from 'antd'

import FilterBar from './components/FilterBar'
import StatisticsPanel from './components/StatisticsPanel'
import StandardsList from './components/StandardsList'
import ExportModal from './components/ExportModal'
import ImportModal from './components/ImportModal'
import DataValidationModal from './components/DataValidationModal'
import { getActiveVersion, getStandards, getStatistics } from './services/nationalStandardsService'

const { Title } = Typography

const NationalStandardsManagement = () => {
  const [loading, setLoading] = useState(false)
  const [activeVersion, setActiveVersion] = useState(null)
  const [standards, setStandards] = useState([])
  const [allStandards, setAllStandards] = useState([]) // 用于导出全部数据
  const [statistics, setStatistics] = useState(null)

  // 对话框状态
  const [exportModalVisible, setExportModalVisible] = useState(false)
  const [importModalVisible, setImportModalVisible] = useState(false)
  const [validationModalVisible, setValidationModalVisible] = useState(false)

  // 筛选条件
  const [filters, setFilters] = useState({
    versionId: null,
    grade: '小学一年级',
    gender: '男'
  })

  // 初始化：获取激活版本
  useEffect(() => {
    fetchActiveVersion()
  }, [])

  // 当筛选条件变化时，重新获取数据
  useEffect(() => {
    if (filters.versionId) {
      fetchStandards()
    }
  }, [filters])

  // 获取激活版本
  const fetchActiveVersion = useCallback(async () => {
    try {
      const version = await getActiveVersion()
      setActiveVersion(version)
      setFilters(prev => ({ ...prev, versionId: version.id }))
    } catch (error) {
      message.error('获取激活版本失败: ' + error.message)
    }
  }, [])

  // 获取标准数据
  const fetchStandards = useCallback(async () => {
    setLoading(true)
    try {
      const data = await getStandards(filters)
      setStandards(data)

      // 获取统计信息
      const stats = await getStatistics(filters.versionId)
      setStatistics(stats)
    } catch (error) {
      message.error('加载数据失败: ' + error.message)
    } finally {
      setLoading(false)
    }
  }, [filters])

  // 获取全部数据（用于导出和验证）
  const fetchAllStandards = useCallback(async () => {
    try {
      const data = await getStandards({ versionId: filters.versionId })
      setAllStandards(data)
    } catch (error) {
      console.error('获取全部数据失败:', error)
    }
  }, [filters.versionId])

  // 刷新数据
  const handleRefresh = useCallback(() => {
    fetchStandards()
    fetchAllStandards()
  }, [fetchStandards, fetchAllStandards])

  // 导出数据
  const handleExport = useCallback(() => {
    if (!allStandards || allStandards.length === 0) {
      fetchAllStandards()
    }
    setExportModalVisible(true)
  }, [allStandards, fetchAllStandards])

  // 导入数据
  const handleImport = useCallback(() => {
    setImportModalVisible(true)
  }, [])

  // 数据验证
  const handleValidate = useCallback(() => {
    if (!allStandards || allStandards.length === 0) {
      fetchAllStandards()
    }
    setValidationModalVisible(true)
  }, [allStandards, fetchAllStandards])

  // 导入成功回调
  const handleImportSuccess = useCallback(() => {
    handleRefresh()
  }, [handleRefresh])

  return (
    <div style={{ padding: '24px', background: '#f0f2f5', minHeight: '100vh' }}>
      <Card bordered={false}>
        {/* 页面标题 */}
        <div style={{ marginBottom: 24 }}>
          <Title level={3} style={{ marginBottom: 16 }}>
            国家学生体质健康标准管理
          </Title>

          {/* 筛选栏和操作按钮 */}
          <FilterBar
            filters={filters}
            onFiltersChange={setFilters}
            activeVersion={activeVersion}
            onExport={handleExport}
            onImport={handleImport}
            onValidate={handleValidate}
            onRefresh={handleRefresh}
          />
        </div>

        {/* 统计面板 */}
        <StatisticsPanel
          statistics={statistics}
          currentFilters={filters}
          currentCount={standards.length}
        />

        {/* 标准列表 */}
        <Spin spinning={loading} tip="加载中...">
          {standards.length === 0 && !loading ? (
            <div style={{
              textAlign: 'center',
              padding: '60px 20px',
              background: '#fafafa',
              borderRadius: '8px'
            }}>
              <div style={{ fontSize: '48px', color: '#d9d9d9', marginBottom: '16px' }}>
                📋
              </div>
              <div style={{ fontSize: '16px', color: '#999', marginBottom: '8px' }}>
                暂无数据
              </div>
              <div style={{ fontSize: '14px', color: '#bbb' }}>
                当前筛选条件下没有找到评分标准
              </div>
            </div>
          ) : (
            <StandardsList
              standards={standards}
              onRefresh={fetchStandards}
            />
          )}
        </Spin>
      </Card>

      {/* 导出对话框 */}
      <ExportModal
        visible={exportModalVisible}
        onClose={() => setExportModalVisible(false)}
        standards={standards}
        allStandards={allStandards}
      />

      {/* 导入对话框 */}
      <ImportModal
        visible={importModalVisible}
        onClose={() => setImportModalVisible(false)}
        onSuccess={handleImportSuccess}
      />

      {/* 数据验证对话框 */}
      <DataValidationModal
        visible={validationModalVisible}
        onClose={() => setValidationModalVisible(false)}
        standards={allStandards}
      />
    </div>
  )
}

export default NationalStandardsManagement
