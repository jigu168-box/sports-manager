import { useState } from 'react'
import { Button, Upload, Modal, Card, Typography, message, Progress, Select, Table, Radio, Alert, Space, Divider } from 'antd'
import { UploadOutlined, DownloadOutlined } from '@ant-design/icons'
import { useDispatch } from 'react-redux'
import { fetchStudents } from '../../store/dataSlice'
import { academicService } from '../../services'
import * as XLSX from 'xlsx'

const { Title, Text } = Typography

const SmartImportExport = ({ onImportComplete }) => {
  const dispatch = useDispatch()
  const [isModalVisible, setIsModalVisible] = useState(false)
  const [importing, setImporting] = useState(false)
  const [progress, setProgress] = useState(0)
  const [fileData, setFileData] = useState(null)
  const [excelHeaders, setExcelHeaders] = useState([])
  const [mappingConfig, setMappingConfig] = useState({})
  const [mappingStep, setMappingStep] = useState(0) // 0: 选择文件, 1: 配置映射, 2: 导入完成
  const [previewData, setPreviewData] = useState([])
  const [importMode, setImportMode] = useState('incremental') // incremental, overwrite, update
  const [autoCreateClasses, setAutoCreateClasses] = useState(true) // 是否自动创建班级
  const [importResults, setImportResults] = useState(null)

  // 系统支持的字段映射 - 移除身份证号字段，从学籍号中提取
  // 重要：班级编号(class_code)是建立学生-班级关联的关键字段
  const systemFields = {
    students: [
      { key: 'name', title: '姓名', required: true },
      { key: 'gender', title: '性别', required: false },
      { key: 'birthDate', title: '出生日期', required: false },
      { key: 'gradeCode', title: '年级编号', required: false },  // V1编码: 11=一年级, 12=二年级...
      { key: 'classCode', title: '班级编号', required: false },  // V1编码: 11011=小学一年级主校区1班
      { key: 'grade', title: '年级名称', required: false },
      { key: 'className', title: '班级名称', required: false },
      { key: 'studentId', title: '学籍号', required: false },
      { key: 'educationId', title: '教育ID', required: false },
      { key: 'ethnicity', title: '民族', required: false },
      { key: 'homeAddress', title: '家庭住址', required: false },
      { key: 'origin', title: '学生来源', required: false }
    ]
  }

  // 导入模式说明 - 重新设计，逻辑更清晰
  const importModeOptions = [
    {
      value: 'incremental',
      label: '增量导入',
      description: '只添加新学生，已存在的学生跳过不处理（根据索引字段判断）'
    },
    {
      value: 'fill_only',
      label: '填充数据',
      description: '只为已存在的学生填充空字段，不创建新学生，不覆盖已有数据'
    },
    {
      value: 'replace',
      label: '覆盖导入',
      description: '⚠️ 清空所有现有学生，然后导入新数据（全量替换，谨慎操作）'
    }
  ]

  // 索引字段选项 - 用于匹配学生
  const indexFieldOptions = [
    { value: 'student_no', label: '学籍号', description: '全国学籍号（格式：G+身份证号）' },
    { value: 'education_id', label: '教育ID', description: '教育系统分配的唯一ID' }
  ]
  const [indexField, setIndexField] = useState('student_no')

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
        const jsonData = XLSX.utils.sheet_to_json(worksheet)

        if (jsonData.length === 0) {
          message.error('Excel文件中没有数据')
          return
        }

        // 获取Excel表头
        const headers = Object.keys(jsonData[0])
        setExcelHeaders(headers)
        setFileData(jsonData)
        setPreviewData(jsonData.slice(0, 5)) // 显示前5行预览

        // 智能匹配字段
        const initialMapping = {}
        systemFields.students.forEach(field => {
          // 尝试自动匹配字段
          const matchedHeader = headers.find(header => {
            const headerLower = header.toLowerCase()
            const titleLower = field.title.toLowerCase()

            // 精确匹配
            if (header === field.title) return true

            // 包含匹配
            if (headerLower.includes(titleLower) || titleLower.includes(headerLower)) return true

            // 特殊匹配规则
            const specialMatches = {
              '姓名': ['name', '学生姓名', '真实姓名'],
              '性别': ['gender', 'sex'],
              '出生日期': ['birthday', 'birth', '生日'],
              '年级编号': ['grade_code', 'gradecode', '年级代码', '年级编码'],
              '班级编号': ['class_code', 'classcode', '班级代码', '班级编码'],
              '年级名称': ['grade', '年级', 'class_level'],
              '班级名称': ['class', 'className', '班级', '所在班级'],
              '学籍号': ['student_no', 'studentno', '学号', '全国学籍号'],
              '教育ID': ['education_id', 'educationid', '教育编号'],
              '民族': ['ethnicity', 'nation', '民族代码'],
              '家庭住址': ['address', 'home_address', '住址', '地址'],
              '学生来源': ['origin', 'province', '籍贯', '来源地']
            }

            const matches = specialMatches[field.title] || []
            return matches.some(match => headerLower.includes(match) || match.includes(headerLower))
          })

          initialMapping[field.key] = matchedHeader || ''
        })

        setMappingConfig(initialMapping)

        // 进入映射配置步骤
        setMappingStep(1)
        message.success('文件解析成功，请配置字段映射和导入模式')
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

  // 验证映射配置
  const validateMapping = () => {
    const requiredFields = systemFields.students.filter(field => field.required)
    const missingFields = requiredFields.filter(field => !mappingConfig[field.key])

    if (missingFields.length > 0) {
      message.error(`请配置必填字段：${missingFields.map(f => f.title).join('、')}`)
      return false
    }

    return true
  }

  // 执行数据导入
  const handleImportData = async () => {
    if (!fileData || mappingStep !== 1) {
      message.error('请先选择文件并配置映射')
      return
    }

    if (!validateMapping()) {
      return
    }

    setImporting(true)
    setProgress(0)

    try {
      // 字段名映射：前端key -> 后端字段名
      const fieldKeyToBackendName = {
        'name': '姓名',
        'gender': '性别',
        'birthDate': '出生日期',
        'gradeCode': '年级编号',
        'classCode': '班级编号',
        'grade': '年级名称',
        'className': '班级名称',
        'studentId': '学籍号',
        'educationId': '教育ID',
        'ethnicity': '民族',
        'homeAddress': '家庭住址',
        'origin': '学生来源'
      }

      // 转换数据格式 - 使用中文字段名发送到后端
      const mappedData = fileData.map(item => {
        const mappedItem = {}
        systemFields.students.forEach(field => {
          const excelHeader = mappingConfig[field.key]
          if (excelHeader && item[excelHeader] !== undefined && item[excelHeader] !== null) {
            // 使用中文字段名作为键，后端format_student_data_fast函数会处理
            const backendFieldName = fieldKeyToBackendName[field.key] || field.title
            mappedItem[backendFieldName] = item[excelHeader]
          }
        })
        return mappedItem
      })

      console.log('📤 发送到后端的数据样本:', mappedData.slice(0, 2))

      // 调用批量导入API - 创建异步任务
      const createResult = await academicService.students.batchImport({
        students: mappedData,
        mode: importMode,
        index_field: indexField,
        auto_create_classes: autoCreateClasses
      })

      console.log('📋 任务创建结果:', createResult)

      if (!createResult.task_id) {
        // 没有task_id，可能是直接返回结果
        setProgress(100)
        setImportResults(createResult.results || createResult)
        setImporting(false)
        setMappingStep(2)
        dispatch(fetchStudents())
        message.success(createResult.message || '导入成功')
        return
      }

      // 有task_id，开始轮询进度
      const taskId = createResult.task_id
      const totalRecords = createResult.total || mappedData.length

      message.info(`开始处理 ${totalRecords} 条数据...`)

      // 轮询任务状态 - 立即开始第一次轮询
      let pollCount = 0
      const maxPolls = 300 // 最多轮询5分钟

      const pollStatus = async () => {
        pollCount++

        try {
          const statusResult = await academicService.students.getImportStatus(taskId)

          if (!statusResult.data) {
            if (pollCount < maxPolls) {
              setTimeout(pollStatus, 500)
            }
            return
          }

          const taskData = statusResult.data
          const taskProgress = taskData.progress

          // 更新进度条
          if (taskProgress) {
            const percent = Math.round(taskProgress.percentage || 0)
            setProgress(percent)
          }

          // 检查任务状态
          if (taskData.status === 'completed') {
            setProgress(100)

            const result = taskData.result || {}
            console.log('📦 任务完成，原始结果:', JSON.stringify(result, null, 2))
            console.log('📦 taskData完整内容:', JSON.stringify(taskData, null, 2))

            // 设置导入结果 - 确保所有字段都有默认值
            const finalResults = {
              total: result.total || totalRecords,
              created: result.success || result.created || 0,
              updated: result.updated || 0,
              skipped: result.skipped || 0,
              errors: result.errors || [],
              created_classes: result.created_classes || 0,
              relations_created: result.relations_created || 0
            }

            console.log('📊 最终结果:', JSON.stringify(finalResults, null, 2))
            setImportResults(finalResults)

            setImporting(false)
            setMappingStep(2)
            dispatch(fetchStudents())
            message.success(result.message || `导入完成！创建 ${finalResults.created} 个学生`)
            return
          }

          if (taskData.status === 'failed') {
            setImporting(false)
            setProgress(0)
            message.error(taskData.error || '导入失败')
            return
          }

          // 继续轮询 - 根据进度调整轮询间隔
          if (pollCount < maxPolls) {
            const interval = taskProgress && taskProgress.percentage > 90 ? 300 : 500
            setTimeout(pollStatus, interval)
          }

        } catch (error) {
          console.error('轮询失败:', error)
          if (pollCount < maxPolls) {
            setTimeout(pollStatus, 1000)
          }
        }
      }

      // 立即开始第一次轮询
      pollStatus()
    } catch (error) {
      setImporting(false)
      setProgress(0)
      message.error(error.message || error || '导入失败')
    }
  }

  // 重置导入流程
  const resetImport = () => {
    setMappingStep(0)
    setFileData(null)
    setExcelHeaders([])
    setMappingConfig({})
    setPreviewData([])
    setImportResults(null)
    setProgress(0)
    setAutoCreateClasses(true) // 重置为默认值
    setIndexField('student_no') // 重置索引字段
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

  // 导出数据
  const handleExport = () => {
    if (onImportComplete) {
      onImportComplete(null, 'export-students')
    }
  }

  // 下载模板
  const handleDownloadTemplate = () => {
    const headers = [
      '姓名', '性别', '出生日期', '年级编号', '班级编号', '年级名称', '班级名称',
      '学籍号', '教育ID', '民族', '家庭住址', '学生来源'
    ]

    const sampleData = [
      {
        '姓名': '张三',
        '性别': '男',
        '出生日期': '2015-01-01',
        '年级编号': '11',  // V1编码：11=一年级, 12=二年级, 21=七年级...
        '班级编号': '11011',  // V1编码：学段(1)+年级(1)+分隔符(0)+校区(1)+班级(1)
        '年级名称': '一年级',  // 可选，如果有年级编号会自动生成
        '班级名称': '主校区1班',  // 可选，如果有班级编号会自动生成
        '学籍号': 'G110106201501010001',  // 学籍号格式：G+身份证号，可自动提取性别、出生日期、年龄、籍贯
        '教育ID': 'E20200001',
        '民族': '汉族',
        '家庭住址': '北京市朝阳区',
        '学生来源': '北京市'  // 从学籍号自动提取
      },
      {
        '姓名': '李四',
        '性别': '女',
        '出生日期': '2015-02-01',
        '年级编号': '11',  // 同上
        '班级编号': '11022',  // 11022=小学一年级分校区2班
        '年级名称': '一年级',
        '班级名称': '分校区2班',
        '学籍号': 'G110106201502010002',  // 学籍号格式：G+身份证号
        '教育ID': 'E20200002',
        '民族': '汉族',
        '家庭住址': '北京市海淀区',
        '学生来源': '北京市'
      }
    ]

    try {
      const worksheet = XLSX.utils.json_to_sheet(sampleData)
      const workbook = XLSX.utils.book_new()
      XLSX.utils.book_append_sheet(workbook, worksheet, '学生数据')
      XLSX.writeFile(workbook, '学生数据导入模板.xlsx')
      message.success('模板下载成功')
    } catch (error) {
      message.error('模板下载失败：' + error.message)
    }
  }

  // 显示导入导出弹窗
  const showModal = () => {
    setIsModalVisible(true)
  }

  // 关闭弹窗
  const handleCancel = () => {
    setIsModalVisible(false)
    resetImport()
  }

  return (
    <>
      <Button
        type="primary"
        icon={<UploadOutlined />}
        onClick={showModal}
      >
        智能导入
      </Button>

      <Modal
        title="智能学生数据导入"
        open={isModalVisible}
        onCancel={handleCancel}
        footer={null}
        width={900}
        destroyOnHidden
      >
        <Card variant="borderless">
          {mappingStep === 0 && (
            <>
              <Title level={4}>学生数据智能导入</Title>
              <Alert
                title="三种导入模式 + 索引字段选择"
                description={
                  <div>
                    <p><strong>导入模式说明：</strong></p>
                    <ul style={{ marginLeft: 20, marginTop: 5, marginBottom: 10 }}>
                      <li><strong>增量导入：</strong>只添加Excel中不存在的新学生，已存在的学生跳过</li>
                      <li><strong>填充数据：</strong>只为已存在的学生填充空字段（如教育ID、家庭住址），不创建新学生，不覆盖已有数据</li>
                      <li><strong style={{ color: '#ff4d4f' }}>覆盖导入：</strong>⚠️ 先清空所有现有学生，然后导入新数据（谨慎使用）</li>
                    </ul>
                    <p><strong>索引字段：</strong>用于匹配学生的唯一标识，可选择"学籍号"或"教育ID"</p>
                    <p style={{ marginTop: 8, color: '#666' }}>💡 提示：学籍号格式为G+身份证号，系统会自动提取出生日期、性别、籍贯等信息</p>
                  </div>
                }
                type="info"
                showIcon
                style={{ marginBottom: 20 }}
              />

              <Space direction="vertical" style={{ width: '100%' }}>
                <div>
                  <Text strong>第一步：选择导入模式</Text>
                  <Radio.Group
                    value={importMode}
                    onChange={(e) => setImportMode(e.target.value)}
                    style={{ marginTop: 10, width: '100%' }}
                  >
                    <Space direction="vertical" style={{ width: '100%' }}>
                      {importModeOptions.map(option => (
                        <Radio key={option.value} value={option.value}>
                          <div>
                            <Text strong style={{ color: option.value === 'replace' ? '#ff4d4f' : 'inherit' }}>
                              {option.label}
                            </Text>
                            <br />
                            <Text type="secondary" style={{ fontSize: '12px' }}>
                              {option.description}
                            </Text>
                          </div>
                        </Radio>
                      ))}
                    </Space>
                  </Radio.Group>
                </div>

                <div style={{ marginTop: 20 }}>
                  <Text strong>索引字段（用于匹配学生）</Text>
                  <div style={{ marginTop: 10 }}>
                    <Radio.Group
                      value={indexField}
                      onChange={(e) => setIndexField(e.target.value)}
                    >
                      <Space direction="vertical" style={{ width: '100%' }}>
                        {indexFieldOptions.map(option => (
                          <Radio key={option.value} value={option.value}>
                            <div>
                              <Text strong>{option.label}</Text>
                              <br />
                              <Text type="secondary" style={{ fontSize: '12px' }}>
                                {option.description}
                              </Text>
                            </div>
                          </Radio>
                        ))}
                      </Space>
                    </Radio.Group>
                  </div>
                </div>

                <div style={{ marginTop: 20 }}>
                  <Text strong>班级管理选项</Text>
                  <div style={{ marginTop: 10 }}>
                    <Radio.Group
                      value={autoCreateClasses}
                      onChange={(e) => setAutoCreateClasses(e.target.value)}
                    >
                      <Radio value={true}>
                        <div>
                          <Text strong>自动创建班级</Text>
                          <br />
                          <Text type="secondary" style={{ fontSize: '12px' }}>
                            从学生数据中自动提取年级和班级信息，创建不存在的班级
                          </Text>
                        </div>
                      </Radio>
                      <Radio value={false}>
                        <div>
                          <Text strong>仅导入学生</Text>
                          <br />
                          <Text type="secondary" style={{ fontSize: '12px' }}>
                            只导入学生数据，不自动创建班级（需要手动管理班级）
                          </Text>
                        </div>
                      </Radio>
                    </Radio.Group>
                  </div>
                </div>

                <Divider />

                <div>
                  <Text strong>第二步：上传Excel文件</Text>
                  <div style={{ marginTop: 10 }}>
                    <Upload
                      name="file"
                      accept=".xlsx, .xls"
                      beforeUpload={handleFileUpload}
                      showUploadList={false}
                    >
                      <Button icon={<UploadOutlined />} size="large">
                        选择Excel文件
                      </Button>
                    </Upload>
                  </div>
                </div>

                <div style={{ marginTop: 20 }}>
                  <Space>
                    <Button
                      icon={<DownloadOutlined />}
                      onClick={handleDownloadTemplate}
                    >
                      下载导入模板
                    </Button>
                    <Button
                      icon={<DownloadOutlined />}
                      onClick={handleExport}
                    >
                      导出现有数据
                    </Button>
                  </Space>
                </div>
              </Space>
            </>
          )}

          {mappingStep === 1 && (
            <>
              <Title level={4}>字段映射配置</Title>
              <Alert
                title={`当前导入模式：${importModeOptions.find(opt => opt.value === importMode)?.label}`}
                description={importModeOptions.find(opt => opt.value === importMode)?.description}
                type="info"
                showIcon
                style={{ marginBottom: 20 }}
              />

              {/* 预览数据 */}
              <div style={{ marginBottom: 20 }}>
                <Title level={5}>数据预览（前5行）</Title>
                <Table
                  columns={excelHeaders.map(header => ({
                    title: header,
                    dataIndex: header,
                    key: header,
                    width: 120,
                    ellipsis: true
                  }))}
                  dataSource={previewData.map((item, index) => ({ ...item, key: index }))}
                  pagination={false}
                  scroll={{ x: 800, y: 200 }}
                  size="small"
                />
              </div>

              {/* 字段映射配置 */}
              <div>
                <Title level={5}>字段映射配置</Title>
                <Alert
                  title="学籍号信息自动提取"
                  description="如果映射了学籍号字段，系统将自动从学籍号中提取身份证信息（出生日期、性别、年龄和籍贯），无需单独映射这些字段"
                  type="success"
                  showIcon
                  style={{ marginBottom: 16 }}
                />
                <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 16 }}>
                  {systemFields.students.map(field => (
                    <div key={field.key} style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
                      <Text strong style={{ minWidth: 80, color: field.required ? '#ff4d4f' : 'inherit' }}>
                        {field.title}{field.required && ' *'}:
                      </Text>
                      <Select
                        placeholder="请选择Excel列"
                        value={mappingConfig[field.key] || ''}
                        onChange={(value) => handleMappingChange(field.key, value)}
                        style={{ width: '100%' }}
                        status={field.required && !mappingConfig[field.key] ? 'error' : ''}
                      >
                        <Select.Option value="">不映射</Select.Option>
                        {excelHeaders.map(header => (
                          <Select.Option key={header} value={header}>{header}</Select.Option>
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
                  <Progress
                    percent={progress}
                    status="active"
                    strokeColor={{
                      '0%': '#108ee9',
                      '100%': '#87d068',
                    }}
                  />
                  <div style={{ marginTop: 10, textAlign: 'center' }}>
                    <Text type="secondary">
                      {progress < 20 && '正在验证数据格式...'}
                      {progress >= 20 && progress < 40 && '正在创建班级...'}
                      {progress >= 40 && progress < 80 && '正在处理学生数据...'}
                      {progress >= 80 && progress < 95 && '正在建立班级关联...'}
                      {progress >= 95 && '即将完成...'}
                    </Text>
                    <br />
                    <Text type="secondary" style={{ fontSize: 12 }}>
                      处理进度: {progress}%
                    </Text>
                  </div>
                </div>
              )}
            </>
          )}

          {mappingStep === 2 && importResults && (
            <div style={{ textAlign: 'center', padding: 20 }}>
              <div style={{ fontSize: 48, marginBottom: 20 }}>✅</div>
              <Title level={4}>数据导入完成！</Title>

              <div style={{ marginTop: 20, textAlign: 'left' }}>
                <Title level={5}>导入结果统计：</Title>
                <div style={{ background: '#f5f5f5', padding: 16, borderRadius: 8 }}>
                  <p><Text strong>总计处理：</Text> {importResults.total} 条记录</p>
                  <p><Text strong style={{ color: '#52c41a' }}>成功创建：</Text> {importResults.created} 条</p>
                  <p><Text strong style={{ color: '#1890ff' }}>成功更新：</Text> {importResults.updated} 条</p>
                  <p><Text strong style={{ color: '#faad14' }}>跳过重复：</Text> {importResults.skipped} 条</p>
                  <p><Text strong style={{ color: '#ff4d4f' }}>处理失败：</Text> {importResults.errors?.length || 0} 条</p>
                  {importResults.created_classes > 0 && (
                    <p><Text strong style={{ color: '#722ed1' }}>创建班级：</Text> {importResults.created_classes} 个</p>
                  )}
                  {importResults.relations_created > 0 && (
                    <p><Text strong style={{ color: '#13c2c2' }}>建立关联：</Text> {importResults.relations_created} 个</p>
                  )}
                </div>

                {importResults.errors?.length > 0 && (
                  <div style={{ marginTop: 16 }}>
                    <Title level={6}>错误详情：</Title>
                    <div style={{ maxHeight: 200, overflow: 'auto', background: '#fff2f0', padding: 12, borderRadius: 4 }}>
                      {importResults.errors.map((error, index) => (
                        <div key={index} style={{ marginBottom: 8 }}>
                          <Text type="danger">{typeof error === 'string' ? error : `第${error.row}行：${error.error}`}</Text>
                        </div>
                      ))}
                    </div>
                  </div>
                )}
              </div>

              <div style={{ marginTop: 30 }}>
                <Button type="primary" onClick={() => {
                  resetImport()
                  setIsModalVisible(false)
                }}>
                  关闭
                </Button>
                <Button onClick={resetImport} style={{ marginLeft: 10 }}>
                  继续导入
                </Button>
              </div>
            </div>
          )}
        </Card>
      </Modal>
    </>
  )
}

export default SmartImportExport