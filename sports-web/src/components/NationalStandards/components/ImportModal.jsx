/**
 * 导入对话框组件
 * 支持导入CSV和JSON格式
 */

import { Modal, Upload, Alert, Space, Table, Radio, message, Progress } from 'antd'
import { InboxOutlined, UploadOutlined } from '@ant-design/icons'
import { useState } from 'react'
import { validateScoringTable } from '../utils/dataValidator'
import { updateStandard } from '../services/nationalStandardsService'

const { Dragger } = Upload

const ImportModal = ({ visible, onClose, onSuccess }) => {
  const [file, setFile] = useState(null)
  const [parsedData, setParsedData] = useState([])
  const [validationResults, setValidationResults] = useState([])
  const [importMode, setImportMode] = useState('update') // update | skip | overwrite
  const [importing, setImporting] = useState(false)
  const [importProgress, setImportProgress] = useState(0)
  const [step, setStep] = useState(1) // 1: 上传, 2: 预览, 3: 导入

  // 解析CSV
  const parseCSV = (text) => {
    const lines = text.split('\n').filter(line => line.trim())
    if (lines.length < 2) {
      throw new Error('CSV文件格式错误：至少需要表头和一行数据')
    }

    // 解析表头
    const headers = lines[0].split(',').map(h => h.trim().replace(/^"|"$/g, ''))
    
    // 解析数据行
    const data = []
    for (let i = 1; i < lines.length; i++) {
      const values = lines[i].match(/(".*?"|[^,]+)(?=\s*,|\s*$)/g) || []
      const row = {}
      
      headers.forEach((header, index) => {
        let value = values[index] || ''
        value = value.trim().replace(/^"|"$/g, '').replace(/""/g, '"')
        
        // 映射字段名
        const fieldMap = {
          '项目代码': 'item_code',
          '项目名称': 'item_name',
          '年级': 'grade',
          '性别': 'gender',
          '版本名称': 'version_name',
          '版本代码': 'version_code',
          '评分表': 'scoring_table',
          '更新时间': 'updated_at'
        }
        
        const fieldName = fieldMap[header] || header
        
        // 解析评分表
        if (fieldName === 'scoring_table' && value) {
          try {
            row[fieldName] = JSON.parse(value)
          } catch (e) {
            row[fieldName] = {}
          }
        } else {
          row[fieldName] = value
        }
      })
      
      data.push(row)
    }
    
    return data
  }

  // 解析JSON
  const parseJSON = (text) => {
    return JSON.parse(text)
  }

  // 验证数据
  const validateData = (data) => {
    return data.map((item, index) => {
      const errors = []
      const warnings = []
      
      // 检查必填字段
      if (!item.item_code) errors.push('缺少项目代码')
      if (!item.item_name) errors.push('缺少项目名称')
      if (!item.grade) errors.push('缺少年级')
      if (!item.gender) errors.push('缺少性别')
      
      // 验证评分表
      if (item.scoring_table) {
        const validation = validateScoringTable(item.scoring_table)
        if (!validation.valid) {
          errors.push(...validation.errors)
        }
        warnings.push(...validation.warnings)
      } else {
        errors.push('缺少评分表')
      }
      
      return {
        index: index + 1,
        item,
        valid: errors.length === 0,
        errors,
        warnings
      }
    })
  }

  // 处理文件上传
  const handleFileChange = (info) => {
    const { file } = info
    
    if (file.status === 'done' || file.originFileObj) {
      const fileObj = file.originFileObj || file
      const reader = new FileReader()
      
      reader.onload = (e) => {
        try {
          const text = e.target.result
          let data = []
          
          // 根据文件类型解析
          if (fileObj.name.endsWith('.csv')) {
            data = parseCSV(text)
          } else if (fileObj.name.endsWith('.json')) {
            data = parseJSON(text)
          } else {
            message.error('不支持的文件格式，请上传CSV或JSON文件')
            return
          }
          
          // 验证数据
          const results = validateData(data)
          
          setParsedData(data)
          setValidationResults(results)
          setFile(fileObj)
          setStep(2)
          
          const validCount = results.filter(r => r.valid).length
          message.success(`文件解析成功，共 ${data.length} 条数据，其中 ${validCount} 条有效`)
        } catch (error) {
          console.error('文件解析失败:', error)
          message.error('文件解析失败: ' + error.message)
        }
      }
      
      reader.readAsText(fileObj)
    }
  }

  // 执行导入
  const handleImport = async () => {
    const validItems = validationResults.filter(r => r.valid)
    
    if (validItems.length === 0) {
      message.warning('没有有效的数据可以导入')
      return
    }

    setImporting(true)
    setStep(3)
    setImportProgress(0)

    let successCount = 0
    let failCount = 0
    const total = validItems.length

    for (let i = 0; i < validItems.length; i++) {
      const { item } = validItems[i]
      
      try {
        // 这里需要根据item_code查找对应的id
        // 简化处理：假设item中已有id字段
        if (item.id) {
          await updateStandard(item.id, {
            scoring_table: item.scoring_table
          })
          successCount++
        } else {
          failCount++
        }
      } catch (error) {
        console.error('导入失败:', item, error)
        failCount++
      }
      
      setImportProgress(Math.round(((i + 1) / total) * 100))
    }

    setImporting(false)
    
    if (successCount > 0) {
      message.success(`导入完成：成功 ${successCount} 条，失败 ${failCount} 条`)
      onSuccess?.()
      setTimeout(() => {
        handleClose()
      }, 1000)
    } else {
      message.error('导入失败，请检查数据')
    }
  }

  // 关闭对话框
  const handleClose = () => {
    setFile(null)
    setParsedData([])
    setValidationResults([])
    setStep(1)
    setImportProgress(0)
    onClose()
  }

  // 预览表格列
  const previewColumns = [
    {
      title: '序号',
      dataIndex: 'index',
      width: 60
    },
    {
      title: '项目代码',
      dataIndex: ['item', 'item_code'],
      width: 100
    },
    {
      title: '项目名称',
      dataIndex: ['item', 'item_name'],
      width: 120
    },
    {
      title: '年级',
      dataIndex: ['item', 'grade'],
      width: 100
    },
    {
      title: '性别',
      dataIndex: ['item', 'gender'],
      width: 60
    },
    {
      title: '状态',
      key: 'status',
      width: 80,
      render: (_, record) => (
        record.valid ? 
          <span style={{ color: '#52c41a' }}>✓ 有效</span> : 
          <span style={{ color: '#ff4d4f' }}>✗ 无效</span>
      )
    },
    {
      title: '问题',
      key: 'issues',
      render: (_, record) => (
        <div>
          {record.errors.length > 0 && (
            <div style={{ color: '#ff4d4f' }}>
              {record.errors.join('; ')}
            </div>
          )}
          {record.warnings.length > 0 && (
            <div style={{ color: '#faad14' }}>
              {record.warnings.join('; ')}
            </div>
          )}
        </div>
      )
    }
  ]

  return (
    <Modal
      title="导入数据"
      open={visible}
      onCancel={handleClose}
      onOk={step === 2 ? handleImport : null}
      okText={step === 2 ? '开始导入' : '确定'}
      cancelText="取消"
      confirmLoading={importing}
      width={900}
      footer={step === 3 ? null : undefined}
    >
      <Space direction="vertical" style={{ width: '100%' }} size="large">
        {/* 步骤1: 上传文件 */}
        {step === 1 && (
          <>
            <Alert
              message="导入说明"
              description={
                <div>
                  <div>• 支持CSV和JSON格式文件</div>
                  <div>• CSV文件需包含表头：项目代码、项目名称、年级、性别、评分表等</div>
                  <div>• JSON文件需为标准数组格式</div>
                  <div>• 导入前会进行数据验证</div>
                </div>
              }
              type="info"
              showIcon
            />

            <Dragger
              accept=".csv,.json"
              maxCount={1}
              beforeUpload={() => false}
              onChange={handleFileChange}
            >
              <p className="ant-upload-drag-icon">
                <InboxOutlined />
              </p>
              <p className="ant-upload-text">点击或拖拽文件到此区域上传</p>
              <p className="ant-upload-hint">
                支持CSV和JSON格式文件
              </p>
            </Dragger>
          </>
        )}

        {/* 步骤2: 预览和确认 */}
        {step === 2 && (
          <>
            <Alert
              message={`共 ${parsedData.length} 条数据，其中 ${validationResults.filter(r => r.valid).length} 条有效`}
              type={validationResults.some(r => !r.valid) ? 'warning' : 'success'}
              showIcon
            />

            <div>
              <div style={{ marginBottom: 8, fontWeight: 'bold' }}>导入模式：</div>
              <Radio.Group value={importMode} onChange={(e) => setImportMode(e.target.value)}>
                <Space direction="vertical">
                  <Radio value="update">更新模式 - 更新已存在的数据</Radio>
                  <Radio value="skip">跳过模式 - 跳过已存在的数据</Radio>
                  <Radio value="overwrite" disabled>覆盖模式 - 完全覆盖（暂不支持）</Radio>
                </Space>
              </Radio.Group>
            </div>

            <Table
              columns={previewColumns}
              dataSource={validationResults}
              rowKey="index"
              pagination={{ pageSize: 10 }}
              scroll={{ y: 300 }}
              size="small"
            />
          </>
        )}

        {/* 步骤3: 导入进度 */}
        {step === 3 && (
          <>
            <Alert
              message="正在导入数据"
              description="请勿关闭窗口"
              type="info"
              showIcon
            />

            <Progress percent={importProgress} status={importing ? 'active' : 'success'} />
          </>
        )}
      </Space>
    </Modal>
  )
}

export default ImportModal
