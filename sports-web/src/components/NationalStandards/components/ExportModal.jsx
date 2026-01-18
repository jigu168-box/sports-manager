/**
 * 导出对话框组件
 * 支持导出CSV和JSON格式
 */

import { Modal, Radio, Space, message, Alert } from 'antd'
import { DownloadOutlined } from '@ant-design/icons'
import { useState } from 'react'

const ExportModal = ({ visible, onClose, standards, allStandards }) => {
  const [exportScope, setExportScope] = useState('current') // current | all
  const [exportFormat, setExportFormat] = useState('csv') // csv | json
  const [exporting, setExporting] = useState(false)

  // 导出为CSV
  const exportToCSV = (data) => {
    try {
      // CSV表头
      const headers = [
        '项目代码',
        '项目名称',
        '年级',
        '性别',
        '版本名称',
        '版本代码',
        '评分表',
        '更新时间'
      ]

      // CSV行
      const rows = data.map(item => [
        item.item_code || '',
        item.item_name || '',
        item.grade || '',
        item.gender || '',
        item.version_name || '',
        item.version_code || '',
        JSON.stringify(item.scoring_table || {}),
        item.updated_at || ''
      ])

      // 组合CSV内容
      const csvContent = [
        headers.join(','),
        ...rows.map(row => row.map(cell => `"${String(cell).replace(/"/g, '""')}"`).join(','))
      ].join('\n')

      // 添加BOM以支持中文
      const BOM = '\uFEFF'
      const blob = new Blob([BOM + csvContent], { type: 'text/csv;charset=utf-8;' })
      
      // 下载文件
      const link = document.createElement('a')
      const url = URL.createObjectURL(blob)
      link.setAttribute('href', url)
      link.setAttribute('download', `国家体质健康标准_${new Date().getTime()}.csv`)
      link.style.visibility = 'hidden'
      document.body.appendChild(link)
      link.click()
      document.body.removeChild(link)

      message.success(`成功导出 ${data.length} 条数据`)
    } catch (error) {
      console.error('导出CSV失败:', error)
      message.error('导出CSV失败: ' + error.message)
    }
  }

  // 导出为JSON
  const exportToJSON = (data) => {
    try {
      const jsonContent = JSON.stringify(data, null, 2)
      const blob = new Blob([jsonContent], { type: 'application/json;charset=utf-8;' })
      
      // 下载文件
      const link = document.createElement('a')
      const url = URL.createObjectURL(blob)
      link.setAttribute('href', url)
      link.setAttribute('download', `国家体质健康标准_${new Date().getTime()}.json`)
      link.style.visibility = 'hidden'
      document.body.appendChild(link)
      link.click()
      document.body.removeChild(link)

      message.success(`成功导出 ${data.length} 条数据`)
    } catch (error) {
      console.error('导出JSON失败:', error)
      message.error('导出JSON失败: ' + error.message)
    }
  }

  // 执行导出
  const handleExport = () => {
    setExporting(true)

    try {
      // 选择数据源
      const dataToExport = exportScope === 'current' ? standards : allStandards

      if (!dataToExport || dataToExport.length === 0) {
        message.warning('没有可导出的数据')
        return
      }

      // 根据格式导出
      if (exportFormat === 'csv') {
        exportToCSV(dataToExport)
      } else {
        exportToJSON(dataToExport)
      }

      // 关闭对话框
      setTimeout(() => {
        onClose()
      }, 500)
    } catch (error) {
      console.error('导出失败:', error)
      message.error('导出失败: ' + error.message)
    } finally {
      setExporting(false)
    }
  }

  const currentCount = standards?.length || 0
  const allCount = allStandards?.length || 0

  return (
    <Modal
      title={<Space><DownloadOutlined />导出数据</Space>}
      open={visible}
      onCancel={onClose}
      onOk={handleExport}
      okText="导出"
      cancelText="取消"
      confirmLoading={exporting}
      width={500}
    >
      <Space direction="vertical" style={{ width: '100%' }} size="large">
        <Alert
          message="导出说明"
          description="导出的数据可用于备份、分析或导入到其他系统"
          type="info"
          showIcon
        />

        {/* 导出范围 */}
        <div>
          <div style={{ marginBottom: 8, fontWeight: 'bold' }}>导出范围：</div>
          <Radio.Group value={exportScope} onChange={(e) => setExportScope(e.target.value)}>
            <Space direction="vertical">
              <Radio value="current">
                当前筛选的数据 ({currentCount} 条)
              </Radio>
              <Radio value="all">
                全部数据 ({allCount} 条)
              </Radio>
            </Space>
          </Radio.Group>
        </div>

        {/* 导出格式 */}
        <div>
          <div style={{ marginBottom: 8, fontWeight: 'bold' }}>导出格式：</div>
          <Radio.Group value={exportFormat} onChange={(e) => setExportFormat(e.target.value)}>
            <Space direction="vertical">
              <Radio value="csv">
                CSV格式 (.csv) - 适合Excel打开
              </Radio>
              <Radio value="json">
                JSON格式 (.json) - 适合程序处理
              </Radio>
            </Space>
          </Radio.Group>
        </div>

        {/* 格式说明 */}
        <Alert
          message={exportFormat === 'csv' ? 'CSV格式说明' : 'JSON格式说明'}
          description={
            exportFormat === 'csv'
              ? '评分表将以JSON字符串形式存储在CSV中，可以用Excel打开查看'
              : 'JSON格式保留完整的数据结构，适合程序处理和导入'
          }
          type="info"
          showIcon
        />
      </Space>
    </Modal>
  )
}

export default ExportModal
