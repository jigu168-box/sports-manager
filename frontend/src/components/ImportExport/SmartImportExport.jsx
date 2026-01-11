import { useState } from 'react'
import { Button, Upload, Modal, Card, Tabs, Typography, message, Progress, Form, Select, Table, Radio, Alert, Space, Divider } from 'antd'
import { UploadOutlined, DownloadOutlined, CheckOutlined, InfoCircleOutlined } from '@ant-design/icons'
import { useDispatch } from 'react-redux'
import { batchImportStudents, fetchStudents } from '../../store/dataSlice'
import * as XLSX from 'xlsx'

const { Title, Text } = Typography
const { TabPane } = Tabs

const SmartImportExport = ({ onImportComplete }) => {
  const dispatch = useDispatch()
  const [isModalVisible, setIsModalVisible] = useState(false)
  const [activeTab, setActiveTab] = useState('import-students')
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
  const systemFields = {
    students: [
      { key: 'name', title: '姓名', required: true },
      { key: 'gender', title: '性别', required: false },
      { key: 'birthDate', title: '出生日期', required: false },
      { key: 'grade', title: '年级', required: false },
      { key: 'className', title: '班级', required: false },
      { key: 'studentId', title: '学籍号', required: false },
      { key: 'educationId', title: '教育ID', required: false },
      { key: 'ethnicity', title: '民族', required: false },
      { key: 'homeAddress', title: '家庭住址', required: false },
      { key: 'origin', title: '学生来源', required: false }
    ]
  }

  // 导入模式说明
  const importModeOptions = [
    {
      value: 'incremental',
      label: '增量导入',
      description: '只添加新学生，跳过已存在的学生（根据学籍号或教育ID判断）'
    },
    {
      value: 'update',
      label: '智能更新',
      description: '根据学籍号或教育ID查找现有学生并更新信息，不存在则创建新学生'
    },
    {
      value: 'overwrite',
      label: '全量覆盖',
      description: '删除现有学生并重新创建（谨慎使用）'
    }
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
              '年级': ['grade', '年级', 'class_level', '年级编码', '年级代码'],
              '班级': ['class', 'className', '班级名称', '所在班级', '班级编码', '班级代码'],
              '学籍号': ['student_no', 'studentno', '学号'],
              '教育ID': ['education_id', 'educationid', '教育编号'],
              '民族': ['ethnicity', 'nation'],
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
      // 转换数据格式
      const mappedData = fileData.map(item => {
        const mappedItem = {}
        systemFields.students.forEach(field => {
          const excelHeader = mappingConfig[field.key]
          if (excelHeader && item[excelHeader] !== undefined && item[excelHeader] !== null) {
            mappedItem[field.title] = item[excelHeader]
          }
        })
        return mappedItem
      })

      // 模拟进度更新
      const progressInterval = setInterval(() => {
        setProgress(prev => Math.min(prev + 10, 90))
      }, 100)

      // 调用批量导入API
      const result = await dispatch(batchImportStudents({
        students: mappedData,
        mode: importMode,
        auto_create_classes: autoCreateClasses
      })).unwrap()

      clearInterval(progressInterval)
      setProgress(100)
      setImportResults(result.results)
      setImporting(false)
      setMappingStep(2)

      // 刷新学生列表
      dispatch(fetchStudents())

      message.success(result.message)
    } catch (error) {
      setImporting(false)
      setProgress(0)
      message.error(error || '导入失败')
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
      '姓名', '性别', '出生日期', '年级', '班级', '学籍号', '教育ID', '民族', 
      '家庭住址', '学生来源'
    ]
    
    const sampleData = [
      {
        '姓名': '张三',
        '性别': '男',
        '出生日期': '2015-01-01',
        '年级': '一年级',  // 支持中文：一年级、二年级等，也支持编码：11、12等
        '班级': '主校区1班',  // 支持中文：主校区1班、分校区2班等，也支持编码：11011、11022等
        '学籍号': 'G110106202001010001',  // 学籍号格式：G+身份证号，可自动提取性别、出生日期、年龄、籍贯
        '教育ID': 'E20200001',
        '民族': '汉族',
        '家庭住址': '北京市朝阳区',
        '学生来源': '北京市'  // 从学籍号自动提取
      },
      {
        '姓名': '李四',
        '性别': '女',
        '出生日期': '2015-02-01',
        '年级': '12',  // 编码格式示例：12表示二年级
        '班级': '11022',  // 编码格式示例：11022表示一年级分校区2班
        '学籍号': 'G110106202002010002',  // 学籍号格式：G+身份证号，可自动提取性别、出生日期、年龄、籍贯
        '教育ID': 'E20200002',
        '民族': '汉族',
        '家庭住址': '北京市海淀区',
        '学生来源': '北京市'  // 从学籍号自动提取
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
        destroyOnClose
      >
        <Card bordered={false}>
          {mappingStep === 0 && (
            <>
              <Title level={4}>学生数据智能导入</Title>
              <Alert
                message="支持多种导入模式和学籍号信息自动提取"
                description={
                  <div>
                    <p>• 系统支持增量导入、智能更新和全量覆盖三种模式，可根据学籍号或教育ID智能识别和处理数据</p>
                    <p>• <strong>学籍号信息自动提取：</strong>学籍号格式为G+身份证号，系统将自动从学籍号中提取以下信息：</p>
                    <ul style={{ marginLeft: 20, marginTop: 5 }}>
                      <li>出生日期：从学籍号中的身份证号部分提取准确的出生年月日</li>
                      <li>性别：根据身份证号第17位数字自动判断（奇数为男，偶数为女）</li>
                      <li>年龄：根据出生日期自动计算当前年龄</li>
                      <li>籍贯：根据身份证号前6位地区代码自动识别省份</li>
                    </ul>
                    <p style={{ marginTop: 5, color: '#666' }}>注：学籍号格式必须为G+18位身份证号，信息提取功能会自动填充空白字段，已有数据不会被覆盖</p>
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
                message={`当前导入模式：${importModeOptions.find(opt => opt.value === importMode)?.label}`}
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
                  message="学籍号信息自动提取"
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
                  <Progress percent={progress} status="active" />
                  <Text type="secondary" style={{ display: 'block', marginTop: 10 }}>
                    正在智能处理数据，请稍候...
                  </Text>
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
                  <p><Text strong style={{ color: '#ff4d4f' }}>处理失败：</Text> {importResults.errors.length} 条</p>
                </div>
                
                {importResults.errors.length > 0 && (
                  <div style={{ marginTop: 16 }}>
                    <Title level={6}>错误详情：</Title>
                    <div style={{ maxHeight: 200, overflow: 'auto', background: '#fff2f0', padding: 12, borderRadius: 4 }}>
                      {importResults.errors.map((error, index) => (
                        <div key={index} style={{ marginBottom: 8 }}>
                          <Text type="danger">第{error.row}行：{error.error}</Text>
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