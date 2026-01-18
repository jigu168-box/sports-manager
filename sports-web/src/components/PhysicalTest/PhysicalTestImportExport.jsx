import React, { useState } from 'react'
import { Button, Upload, Modal, Card, Typography, message, Progress, Form, Select, Table, Space, Radio, Checkbox, Row, Col, Alert } from 'antd'
import { UploadOutlined, DownloadOutlined, CheckOutlined, ExclamationCircleOutlined } from '@ant-design/icons'
import * as XLSX from 'xlsx'

const { Title, Text } = Typography
const { Option } = Select

/**
 * 解析时间值，支持多种格式：
 * - 1'36 或 1'36" 或 1'36'' -> 1.36 (1分36秒)
 * - 1′36 或 1′36″ -> 1.36
 * - 1.36 -> 1.36 (直接数字格式)
 * 
 * @param {string|number} value - 输入值
 * @returns {number|null} - 分.秒格式的小数，如 1.36 表示1分36秒
 */
const parseTimeValue = (value) => {
  if (value === null || value === undefined || value === '') {
    return null
  }

  let valueStr = String(value).trim()
  if (!valueStr) return null

  // 替换各种分钟符号为统一的 '
  valueStr = valueStr.replace(/[′']/g, "'")
  // 替换各种秒符号为空
  valueStr = valueStr.replace(/[″""]/g, '').replace(/''/g, '')

  // 检查是否包含分钟符号
  if (valueStr.includes("'")) {
    const parts = valueStr.split("'")
    if (parts.length >= 2) {
      const minutes = parseInt(parts[0]) || 0
      // 获取秒数部分，只保留数字
      const secondsStr = parts[1].replace(/\D/g, '')
      const seconds = parseInt(secondsStr) || 0
      // 返回分.秒格式 (1分36秒 = 1.36)
      return parseFloat(`${minutes}.${seconds.toString().padStart(2, '0')}`)
    }
  }

  // 尝试直接解析为浮点数
  const parsed = parseFloat(valueStr)
  return isNaN(parsed) ? null : parsed
}

/**
 * 安全解析数值，正确处理0值
 * 注意：不能使用 parseFloat(value) || null，因为0会被错误转换为null
 */
const safeParseFloat = (value) => {
  if (value === null || value === undefined || value === '') return null
  const parsed = parseFloat(value)
  return isNaN(parsed) ? null : parsed
}

const safeParseInt = (value) => {
  if (value === null || value === undefined || value === '') return null
  const parsed = parseInt(value)
  return isNaN(parsed) ? null : parsed
}

const PhysicalTestImportExport = ({ onImportComplete }) => {
  const [isModalVisible, setIsModalVisible] = useState(false)
  const [importing, setImporting] = useState(false)
  const [progress, setProgress] = useState(0)
  const [fileData, setFileData] = useState(null)
  const [excelHeaders, setExcelHeaders] = useState([])
  const [mappingConfig, setMappingConfig] = useState({})
  const [mappingStep, setMappingStep] = useState(0) // 0: 选择文件, 1: 配置映射, 2: 导入完成
  const [previewData, setPreviewData] = useState([])
  const [indexField, setIndexField] = useState('student_no') // 索引字段，默认为学籍号
  const [importMode, setImportMode] = useState('overwrite') // 导入模式：skip, overwrite, update
  const [importResult, setImportResult] = useState(null) // 导入结果
  const [availableClasses, setAvailableClasses] = useState([]) // 可选班级列表
  const [selectedClasses, setSelectedClasses] = useState([]) // 已选班级列表

  // 国家标准体测字段映射（严格按照国家体质健康测试网要求）
  const systemFields = [
    { key: 'studentNo', title: '学籍号', required: true, description: '必填：用于匹配学生' },
    { key: 'educationId', title: '教育ID', required: false, description: '可选：备用匹配字段' },
    { key: 'studentName', title: '姓名', required: false },
    { key: 'gender', title: '性别', required: false },
    { key: 'grade', title: '年级', required: false },
    { key: 'className', title: '班级', required: false },
    { key: 'testDate', title: '测试日期', required: false, description: '可选：不填则使用当前日期' },
    { key: 'height', title: '身高', required: false },
    { key: 'weight', title: '体重', required: false },
    { key: 'bmi', title: '体重指数(BMI)', required: false },
    { key: 'vitalCapacity', title: '肺活量', required: false },
    { key: 'run50m', title: '50米跑', required: false },
    { key: 'run1000m', title: '1000米跑', required: false },
    { key: 'run800m', title: '800米跑', required: false },
    { key: 'sitAndReach', title: '坐位体前屈', required: false },
    { key: 'standingLongJump', title: '立定跳远', required: false },
    { key: 'pullUps', title: '引体向上', required: false },
    { key: 'sitUps', title: '一分钟仰卧起坐', required: false },
    { key: 'ropeSkipping', title: '一分钟跳绳', required: false },
    { key: 'run50m8x', title: '50米×8往返跑', required: false },
    { key: 'totalScore', title: '总分', required: false },
    { key: 'gradeLevel', title: '等级', required: false }
  ]

  // 处理文件上传
  const handleFileUpload = (file) => {
    const isExcel = file.type === 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' ||
      file.type === 'application/vnd.ms-excel'
    if (!isExcel) {
      message.error('请上传Excel文件')
      return false
    }

    // 读取文件
    const reader = new FileReader()
    reader.onload = (e) => {
      try {
        const data = new Uint8Array(e.target.result)
        const workbook = XLSX.read(data, { type: 'array' })
        const firstSheetName = workbook.SheetNames[0]
        const worksheet = workbook.Sheets[firstSheetName]

        // 修复：正确读取Excel标题行和数据
        const jsonData = XLSX.utils.sheet_to_json(worksheet, {
          defval: '', // 空值默认为空字符串而不是跳过
          raw: false  // 不使用原始值，确保数据类型一致
        })

        if (jsonData.length === 0) {
          message.error('Excel文件中没有数据')
          return
        }

        // 获取Excel表头 - 从第一行数据的键名获取（这些就是Excel的标题行）
        const headers = Object.keys(jsonData[0]).filter(key => key && !key.startsWith('__EMPTY'))
        console.log('Excel表头:', headers)
        console.log('原始数据示例:', jsonData[0])
        setExcelHeaders(headers)
        setFileData(jsonData)
        setPreviewData(jsonData.slice(0, 5)) // 显示前5行预览

        // 初始化映射配置 - 智能匹配
        const initialMapping = {}
        systemFields.forEach(field => {
          // 尝试自动匹配字段：完全匹配或包含关系
          const matchedHeader = headers.find(header =>
            header === field.title ||
            header.includes(field.title) ||
            field.title.includes(header) ||
            header.replace(/\s*/g, '') === field.title.replace(/\s*/g, '') ||
            // 特殊匹配规则
            (field.key === 'educationId' && (header.includes('教育') || header.includes('ID') || header === 'education_id')) ||
            (field.key === 'studentNo' && (header.includes('学籍') || header === 'student_no'))
          )
          initialMapping[field.key] = matchedHeader || ''
        })
        setMappingConfig(initialMapping)

        // 检查必填字段
        const missingRequired = systemFields
          .filter(f => f.required && !initialMapping[f.key])
          .map(f => f.title)

        if (missingRequired.length > 0) {
          message.warning(`未自动匹配到必填字段: ${missingRequired.join('、')}，请手动配置`)
        }

        // 进入映射配置步骤
        setMappingStep(1)
        message.success('文件解析成功，请配置字段映射')
      } catch (error) {
        message.error('文件解析失败：' + error.message)
      }
    }
    reader.onerror = (error) => {
      message.error('文件读取失败：' + error.message)
    }
    reader.readAsArrayBuffer(file)

    return false // 阻止自动上传
  }

  // 处理映射配置变化
  const handleMappingChange = (field, value) => {
    setMappingConfig(prev => ({
      ...prev,
      [field]: value
    }))
  }

  // 监听班级映射字段变化，自动提取可选班级
  React.useEffect(() => {
    const classHeader = mappingConfig['className'];
    if (classHeader && fileData && fileData.length > 0) {
      // 提取所有班级
      const classes = new Set();
      fileData.forEach(row => {
        const cls = row[classHeader];
        if (cls) {
          classes.add(String(cls).trim());
        }
      });

      const sortedClasses = Array.from(classes).sort();
      setAvailableClasses(sortedClasses);
      setSelectedClasses(sortedClasses); // 默认全选
    } else {
      setAvailableClasses([]);
      setSelectedClasses([]);
    }
  }, [mappingConfig, fileData]);

  // 执行数据导入 - 直接发送到后端，由后端进行学籍号匹配
  const handleImportData = async () => {
    if (!fileData || mappingStep !== 1) {
      message.error('请先选择文件并配置映射')
      return
    }

    if (availableClasses.length > 0 && selectedClasses.length === 0) {
      message.error('请至少选择一个班级')
      return
    }

    setImporting(true)
    setProgress(10)

    try {
      // 转换数据格式 - 只做字段映射，不做学生匹配（由后端完成）
      const mappedData = fileData.map(item => {
        const mappedItem = {}

        // 映射所有字段
        systemFields.forEach(field => {
          const excelHeader = mappingConfig[field.key]
          if (excelHeader && item[excelHeader] !== undefined && item[excelHeader] !== null && item[excelHeader] !== '') {
            const value = item[excelHeader]

            // 处理不同字段类型
            switch (field.key) {
              case 'educationId':
                mappedItem.education_id = String(value).trim()
                break
              case 'studentNo':
                mappedItem.student_no = String(value).trim()
                break
              case 'studentName':
                mappedItem.studentName = value
                break
              case 'testDate':
                mappedItem.test_date = value
                break
              case 'height':
                mappedItem.height = safeParseFloat(value)
                break
              case 'weight':
                mappedItem.weight = safeParseFloat(value)
                break
              case 'vitalCapacity':
                mappedItem.vital_capacity = safeParseInt(value)
                break
              case 'run50m':
                mappedItem.run_50m = safeParseFloat(value)
                break
              case 'run1000m':
                mappedItem.run_1000m = parseTimeValue(value)
                break
              case 'run800m':
                mappedItem.run_800m = parseTimeValue(value)
                break
              case 'sitAndReach':
                // 坐位体前屈可以为0或负数
                mappedItem.sit_and_reach = safeParseFloat(value)
                break
              case 'standingLongJump':
                mappedItem.standing_long_jump = safeParseInt(value)
                break
              case 'pullUps':
                // 引体向上可以为0
                mappedItem.pull_up = safeParseInt(value)
                break
              case 'sitUps':
                // 仰卧起坐可以为0
                mappedItem.sit_up = safeParseInt(value)
                break
              case 'ropeSkipping':
                // 跳绳理论上可以为0
                mappedItem.skip_rope = safeParseInt(value)
                break
              case 'run50m8x':
                mappedItem.run_50m_8x = parseTimeValue(value)
                break
              default:
                break
            }
          }
        })

        // 班级过滤逻辑
        const classHeader = mappingConfig['className'];
        if (classHeader && availableClasses.length > 0) {
          const classVal = String(item[classHeader] || '').trim();
          // 如果这行有班级且不在选中列表中，则跳过
          if (classVal && !selectedClasses.includes(classVal)) {
            return null;
          }
        }

        return mappedItem
      }).filter(item => item !== null) // 过滤掉因班级筛选被置为null的项

      // 过滤掉没有索引字段的记录
      const validData = mappedData.filter(item => {
        const hasIndex = item.student_no || item.education_id
        if (!hasIndex) {
          console.warn('跳过缺少索引字段的记录:', item.studentName)
        }
        return hasIndex
      })

      console.log('准备发送到后端的数据:', validData.length, '条')
      console.log('导入模式:', importMode)
      console.log('索引字段:', indexField)

      setProgress(30)

      // 直接调用后端API，由后端进行学籍号匹配
      const response = await fetch('/api/sports/tests/batch-import', {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('access_token')}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          tests: validData,
          mode: importMode,
          index_field: indexField
        })
      })

      setProgress(80)

      if (!response.ok) {
        const errorData = await response.json().catch(() => ({}))
        throw new Error(errorData.detail || `导入失败: ${response.status}`)
      }

      const result = await response.json()
      console.log('后端返回结果:', result)

      setProgress(100)
      setImporting(false)
      setImportResult(result)
      setMappingStep(2)

      // 显示结果消息
      if (result.success > 0 || result.updated > 0) {
        message.success(`导入完成！新增 ${result.success} 条，更新 ${result.updated || 0} 条，跳过 ${result.skipped || 0} 条，失败 ${result.failed} 条`)
      } else if (result.failed > 0) {
        message.error(`导入失败！${result.failed} 条记录无法导入`)
      }

      // 通知父组件刷新数据
      if (onImportComplete) {
        onImportComplete(result)
      }

    } catch (error) {
      console.error('导入失败:', error)
      setImporting(false)
      setProgress(0)
      message.error('导入失败: ' + error.message)
    }
  }

  // 重置导入流程
  const resetImport = () => {
    setMappingStep(0)
    setFileData(null)
    setExcelHeaders([])
    setMappingConfig({})
    setPreviewData([])
    setImportResult(null)
    setProgress(0)
  }

  // 返回上一步
  const goBack = () => {
    if (mappingStep === 1) {
      setMappingStep(0)
      setFileData(null)
      setExcelHeaders([])
      setMappingConfig({})
      setPreviewData([])
    }
  }

  // 下载国家标准模板
  const handleDownloadTemplate = () => {
    // 优化后的模板，移除冗余学生信息字段，只保留必要的成绩列和索引字段
    // 其他学生信息将通过索引字段自动同步
    const templateData = [
      {
        '教育ID': '20240701001',
        '学籍号': '',
        '测试日期': '2026-01-04',
        '身高': '120',
        '体重': '25',
        '肺活量': '1500',
        '50米跑': '8.5',
        '坐位体前屈': '15',
        '一分钟跳绳': '100'
      },
      {
        '教育ID': '20240701002',
        '学籍号': '',
        '测试日期': '2026-01-04',
        '身高': '115',
        '体重': '22',
        '肺活量': '1400',
        '50米跑': '9.0',
        '坐位体前屈': '18',
        '一分钟跳绳': '110'
      }
    ]

    // 创建工作簿和工作表
    const ws = XLSX.utils.json_to_sheet(templateData)
    const wb = XLSX.utils.book_new()
    XLSX.utils.book_append_sheet(wb, ws, '体测数据模板')

    // 下载文件
    XLSX.writeFile(wb, '国家标准导入导出体测成绩模板.xlsx')
    message.success('模板下载成功')
  }

  // 显示导入导出弹窗
  const showModal = () => {
    setIsModalVisible(true)
  }

  // 关闭弹窗
  const handleCancel = () => {
    setIsModalVisible(false)
    setImporting(false)
    setProgress(0)
    resetImport()
  }

  return (
    <>
      <Button
        type="primary"
        icon={<UploadOutlined />}
        onClick={showModal}
      >
        导入成绩
      </Button>

      <Modal
        title="体测数据导入导出"
        open={isModalVisible}
        onCancel={handleCancel}
        footer={null}
        width={800}
      >
        <Card variant="borderless">
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 20 }}>
            <Title level={5}>体测数据导入</Title>
            <Button
              icon={<DownloadOutlined />}
              onClick={handleDownloadTemplate}
            >
              下载国家标准模板
            </Button>
          </div>

          {mappingStep === 0 && (
            <>
              <Text>请上传Excel文件，系统将自动解析并智能匹配字段</Text>
              <div style={{ marginTop: 20 }}>
                <Upload
                  name="file"
                  accept=".xlsx, .xls"
                  beforeUpload={handleFileUpload}
                  showUploadList={false}
                >
                  <Button icon={<UploadOutlined />} size="large">
                    选择文件
                  </Button>
                </Upload>
              </div>
            </>
          )}

          {mappingStep === 1 && (
            <>
              <Text>请将Excel列与系统字段进行映射配置，系统已尝试智能匹配</Text>

              {/* 预览数据 */}
              <div style={{ marginTop: 20, marginBottom: 20 }}>
                <Title level={5}>数据预览（前5行）</Title>
                <Table
                  columns={excelHeaders.map(header => ({ title: header, dataIndex: header, key: header }))}
                  dataSource={previewData.map((item, index) => ({ ...item, key: index }))}
                  pagination={false}
                  scroll={{ x: 800 }}
                />
              </div>

              {/* 索引字段选择 */}
              <div style={{ marginTop: 20, marginBottom: 20 }}>
                <Title level={5}>索引字段选择</Title>
                <Text type="secondary">请选择用于匹配学生的唯一标识字段，后端将根据该字段自动匹配全部学生</Text>
                <div style={{ marginTop: 10 }}>
                  <Select
                    placeholder="请选择索引字段"
                    value={indexField}
                    onChange={(value) => setIndexField(value)}
                    style={{ width: 300 }}
                  >
                    <Option value="student_no">学籍号 (student_no)</Option>
                    <Option value="education_id">教育ID (education_id)</Option>
                  </Select>
                </div>
              </div>

              {/* 导入模式选择 */}
              <div style={{ marginTop: 20, marginBottom: 20 }}>
                <Title level={5}>导入模式</Title>
                <Alert
                  message="仅限成绩管理 (严格模式)"
                  description="本页面仅用于录入或更新现有学生的体测成绩。系统将严格匹配学籍号/教育ID，绝不会创建新学生档案。如需添加新学生，请前往【学生管理】页面。"
                  type="warning"
                  showIcon
                  style={{ marginBottom: 16 }}
                />
                <div style={{ marginTop: 10 }}>
                  <Radio.Group value={importMode} onChange={(e) => setImportMode(e.target.value)}>
                    <Radio value="overwrite" style={{ display: 'block', marginBottom: 12 }}>
                      <Text strong>覆盖/更新模式 (推荐)</Text>
                      <br />
                      <Text type="secondary" style={{ fontSize: 12 }}>
                        匹配现有学生：如有旧成绩则覆盖，无成绩则新增成绩记录。
                        <br />
                        <span style={{ color: '#ff4d4f' }}>* 如果学生档案不存在，将直接报错并跳过。</span>
                      </Text>
                    </Radio>
                    <Radio value="fill_only" style={{ display: 'block', marginBottom: 12 }}>
                      <Text strong style={{ color: '#1890ff' }}>仅填充缺失项模式</Text>
                      <br />
                      <Text type="secondary" style={{ fontSize: 12 }}>
                        匹配现有学生：仅填充空白的成绩项，保留已有数据。
                        <br />
                        <span style={{ color: '#ff4d4f' }}>* 适用于补录部分项目数据。</span>
                      </Text>
                    </Radio>
                  </Radio.Group>
                </div>
              </div>

              {/* 数据范围选择 (班级过滤) */}
              {availableClasses.length > 0 && (
                <div style={{ marginTop: 20, marginBottom: 20, background: '#f9f9f9', padding: 16, borderRadius: 8, border: '1px solid #eee' }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 12 }}>
                    <div>
                      <Title level={5} style={{ margin: 0 }}>数据筛选</Title>
                      <Text type="secondary" style={{ fontSize: 12 }}>
                        已选 {selectedClasses.length} / 共 {availableClasses.length} 个班级
                      </Text>
                    </div>
                    <Space>
                      <Button size="small" onClick={() => setSelectedClasses(availableClasses)}>全选</Button>
                      <Button size="small" onClick={() => setSelectedClasses([])}>清空</Button>
                    </Space>
                  </div>

                  <div style={{ maxHeight: 200, overflowY: 'auto', padding: 8, background: '#fff', border: '1px solid #f0f0f0', borderRadius: 4 }}>
                    {availableClasses.length > 0 ? (
                      <Checkbox.Group
                        style={{ width: '100%' }}
                        value={selectedClasses}
                        onChange={setSelectedClasses}
                      >
                        <Row gutter={[8, 8]}>
                          {availableClasses.map(cls => (
                            <Col span={8} key={cls}>
                              <Checkbox value={cls}>{cls}</Checkbox>
                            </Col>
                          ))}
                        </Row>
                      </Checkbox.Group>
                    ) : (
                      <div style={{ padding: 20, textAlign: 'center', color: '#999' }}>
                        请先映射"班级"字段以启用筛选
                      </div>
                    )}
                  </div>
                  {selectedClasses.length === 0 && (
                    <div style={{ marginTop: 8, color: '#ff4d4f', fontSize: 12 }}>
                      <ExclamationCircleOutlined /> 请至少选择一个班级，否则无法导入数据
                    </div>
                  )}
                </div>
              )}

              {/* 字段映射配置 */}
              <div style={{ marginTop: 20 }}>
                <Title level={5}>字段映射配置</Title>
                <Text type="secondary" style={{ display: 'block', marginBottom: 16 }}>
                  <span style={{ color: 'red' }}>*</span> 标记为必填字段
                </Text>
                <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 16 }}>
                  {systemFields.map(field => (
                    <div key={field.key} style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
                      <Text strong style={{ minWidth: 120 }}>
                        {field.required && <span style={{ color: 'red' }}>* </span>}
                        {field.title}:
                      </Text>
                      <Select
                        placeholder="请选择Excel列"
                        value={mappingConfig[field.key] || ''}
                        onChange={(value) => handleMappingChange(field.key, value)}
                        style={{ width: '100%' }}
                        status={field.required && !mappingConfig[field.key] ? 'warning' : ''}
                      >
                        <Option value="">不映射</Option>
                        {excelHeaders.map(header => (
                          <Option key={header} value={header}>{header}</Option>
                        ))}
                      </Select>
                    </div>
                  ))}
                </div>
              </div>

              {/* 操作按钮 */}
              <div style={{ marginTop: 30, display: 'flex', gap: 10 }}>
                <Button onClick={goBack}>上一步</Button>
                <Button type="primary" onClick={handleImportData} loading={importing}>
                  {importing ? '导入中...' : '开始导入'}
                </Button>
              </div>

              {importing && (
                <div style={{ marginTop: 20 }}>
                  <Progress percent={progress} status="active" />
                  <Text type="secondary" style={{ display: 'block', marginTop: 10 }}>
                    正在导入数据，请稍候...
                  </Text>
                </div>
              )}
            </>
          )}

          {mappingStep === 2 && (
            <div style={{ textAlign: 'center', padding: 40 }}>
              <div style={{ fontSize: 48, marginBottom: 20 }}>
                {importResult && importResult.failed === 0 ? '✅' : '⚠️'}
              </div>
              <Title level={4}>
                {importResult && importResult.failed === 0 ? '数据导入成功！' : '数据导入完成'}
              </Title>

              {importResult && (
                <div style={{ textAlign: 'left', maxWidth: 400, margin: '20px auto', padding: 20, background: '#f5f5f5', borderRadius: 8 }}>
                  <div style={{ marginBottom: 8 }}>
                    <Text strong>总记录数：</Text>
                    <Text>{importResult.total}</Text>
                  </div>
                  <div style={{ marginBottom: 8 }}>
                    <Text strong style={{ color: '#52c41a' }}>新增成功：</Text>
                    <Text style={{ color: '#52c41a' }}>{importResult.success}</Text>
                  </div>
                  <div style={{ marginBottom: 8 }}>
                    <Text strong style={{ color: '#1890ff' }}>更新成功：</Text>
                    <Text style={{ color: '#1890ff' }}>{importResult.updated || 0}</Text>
                  </div>
                  <div style={{ marginBottom: 8 }}>
                    <Text strong style={{ color: '#faad14' }}>跳过：</Text>
                    <Text style={{ color: '#faad14' }}>{importResult.skipped || 0}</Text>
                  </div>
                  <div style={{ marginBottom: 8 }}>
                    <Text strong style={{ color: '#ff4d4f' }}>失败：</Text>
                    <Text style={{ color: '#ff4d4f' }}>{importResult.failed}</Text>
                  </div>
                  <div>
                    <Text strong>成功率：</Text>
                    <Text>{importResult.success_rate}%</Text>
                  </div>

                  {importResult.errors && importResult.errors.length > 0 && (
                    <div style={{ marginTop: 16 }}>
                      <Text strong style={{ color: '#ff4d4f' }}>错误详情（前{importResult.errors.length}条）：</Text>
                      <div style={{ maxHeight: 150, overflow: 'auto', marginTop: 8 }}>
                        {importResult.errors.map((err, idx) => (
                          <div key={idx} style={{ fontSize: 12, color: '#666', marginBottom: 4 }}>
                            第{err.row}行: {err.error}
                          </div>
                        ))}
                      </div>
                    </div>
                  )}
                </div>
              )}

              <div style={{ marginTop: 30 }}>
                <Space>
                  <Button type="primary" onClick={() => {
                    resetImport()
                    setIsModalVisible(false)
                  }}>
                    关闭
                  </Button>
                  <Button onClick={resetImport}>
                    继续导入
                  </Button>
                </Space>
              </div>
            </div>
          )}
        </Card>
      </Modal>
    </>
  )
}

export default PhysicalTestImportExport