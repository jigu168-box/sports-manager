import React, { useState, useMemo, useCallback } from 'react'
import { Table, Button, Modal, Form, Input, Select, message, Space, Typography, DatePicker, Card, Row, Col, Divider, Checkbox } from 'antd'
import { EditOutlined, DeleteOutlined, SearchOutlined, ExportOutlined, UserOutlined } from '@ant-design/icons'
import { useSelector, useDispatch } from 'react-redux'
import { updateTestRecord, deleteTestRecord, addTestRecord, setTestRecords } from '../../store/physicalTestSlice'
import { fetchStudentsV2 } from '../../store/dataSliceV2'
import { getTestItemsForGrade } from '../../utils/gradeStageMapping'
import PhysicalTestImportExport from './PhysicalTestImportExport'
import dayjs from 'dayjs'
import * as XLSX from 'xlsx'

const { Title, Text } = Typography
const { Option } = Select

const SplitScoreManagement = () => {
  const [loading, setLoading] = useState(false)
  const [isModalVisible, setIsModalVisible] = useState(false)
  const [form] = Form.useForm()
  const [editingId, setEditingId] = useState(null)
  const [searchForm] = Form.useForm()
  const [currentPage, setCurrentPage] = useState(1)
  const [pageSize, setPageSize] = useState(10)
  const [selectedRowKeys, setSelectedRowKeys] = useState([])
  const [selectedRows, setSelectedRows] = useState([])
  
  // 分屏相关状态
  const [selectedStudent, setSelectedStudent] = useState(null)
  const [splitHeight, setSplitHeight] = useState(50) // 上半部分占比
  const [isDragging, setIsDragging] = useState(false)
  const [dragStartY, setDragStartY] = useState(0)
  const [dragStartHeight, setDragStartHeight] = useState(50)

  const dispatch = useDispatch()
  
  // 加载学生数据
  React.useEffect(() => {
    console.log('体测成绩管理：开始加载学生数据')
    dispatch(fetchStudentsV2())
      .unwrap()
      .then((data) => {
        console.log('体测成绩管理：学生数据加载成功', data)
      })
      .catch((error) => {
        console.error('体测成绩管理：学生数据加载失败', error)
        message.error('加载学生数据失败: ' + error)
      })
  }, [dispatch])

  const { testRecords } = useSelector(state => state.physicalTest)
  const { students, schoolInfo = {} } = useSelector(state => state.dataV2)

  // 同步学生数据和体测记录
  const synchronizedData = useMemo(() => {
    const testRecordsMap = new Map()
    testRecords.forEach(record => {
      testRecordsMap.set(record.educationId, record)
    })
    
    return (students.items || []).map(student => {
      const existingRecord = testRecordsMap.get(student.educationId)
      
      if (existingRecord) {
        return {
          ...existingRecord,
          studentName: student.name,
          gender: student.gender,
          grade: student.grade,
          className: student.className
        }
      } else {
        return {
          id: `temp_${student.educationId}`,
          educationId: student.educationId,
          studentName: student.name,
          gender: student.gender,
          grade: student.grade,
          className: student.className,
          testDate: '',
          testItems: {},
          totalScore: 0,
          gradeLevel: '',
          studentStatus: '正常',
          remark: ''
        }
      }
    })
  }, [testRecords, students.items])

  const [searchValues, setSearchValues] = useState({})

  const filteredData = useMemo(() => {
    let result = [...synchronizedData]
    
    if (searchValues.grade) {
      result = result.filter(record => record.grade === searchValues.grade)
    }
    
    if (searchValues.className) {
      result = result.filter(record => record.className === searchValues.className)
    }
    
    if (searchValues.studentSearch) {
      const searchText = searchValues.studentSearch.toLowerCase()
      result = result.filter(record => 
        record.studentName?.toLowerCase().includes(searchText) ||
        record.educationId.includes(searchText)
      )
    }
    
    if (searchValues.studentStatus) {
      result = result.filter(record => record.studentStatus === searchValues.studentStatus)
    }
    
    return result
  }, [synchronizedData, searchValues])

  // 拖拽处理函数
  const handleMouseDown = useCallback((e) => {
    setIsDragging(true)
    setDragStartY(e.clientY)
    setDragStartHeight(splitHeight)
    e.preventDefault()
  }, [splitHeight])

  const handleMouseMove = useCallback((e) => {
    if (!isDragging) return
    
    const containerHeight = window.innerHeight - 200 // 减去头部和其他元素高度
    const deltaY = e.clientY - dragStartY
    const deltaPercent = (deltaY / containerHeight) * 100
    const newHeight = Math.max(20, Math.min(80, dragStartHeight + deltaPercent))
    
    setSplitHeight(newHeight)
  }, [isDragging, dragStartY, dragStartHeight])

  const handleMouseUp = useCallback(() => {
    setIsDragging(false)
  }, [])

  // 添加全局鼠标事件监听
  React.useEffect(() => {
    if (isDragging) {
      document.addEventListener('mousemove', handleMouseMove)
      document.addEventListener('mouseup', handleMouseUp)
      document.body.style.cursor = 'ns-resize'
      document.body.style.userSelect = 'none'
      
      return () => {
        document.removeEventListener('mousemove', handleMouseMove)
        document.removeEventListener('mouseup', handleMouseUp)
        document.body.style.cursor = ''
        document.body.style.userSelect = ''
      }
    }
  }, [isDragging, handleMouseMove, handleMouseUp])

  // 获取测试项目
  const getVisibleTestItems = (grade, gender) => {
    const primaryGrades = ['一年级', '二年级', '三年级', '四年级', '五年级', '六年级']
    const stage = primaryGrades.includes(grade) ? 'primary' : 'secondary'
    
    // 安全获取学校级别，默认为 'primary-middle'
    const schoolLevel = schoolInfo?.schoolLevel || 'primary-middle'
    
    if (schoolLevel === 'primary' && stage !== 'primary') {
      return []
    }
    
    if (schoolLevel === 'middle' && stage === 'primary') {
      return []
    }
    
    return getTestItemsForGrade(grade, gender)
  }

  // 搜索功能
  const handleSearch = () => {
    const values = searchForm.getFieldsValue()
    setSearchValues(values)
    setCurrentPage(1)
    message.success(`找到 ${filteredData.length} 条记录`)
  }

  const handleReset = () => {
    searchForm.resetFields()
    setSearchValues({})
    setCurrentPage(1)
    setSelectedStudent(null)
  }

  // 学生选择处理
  const handleStudentSelect = (record) => {
    setSelectedStudent(record)
  }

  // 双击成绩区域进入编辑
  const handleScoreDoubleClick = () => {
    if (selectedStudent) {
      showModal(selectedStudent)
    }
  }

  // 获取年级和班级选项
  const getGradeOptions = () => {
    const grades = [...new Set(students.items.map(student => student.grade))]
    return grades.map(grade => (
      <Option key={grade} value={grade}>{grade}</Option>
    ))
  }

  const getClassOptions = () => {
    const values = searchForm.getFieldsValue(true)
    let result = [...students.items]
    if (values?.grade) {
      result = result.filter(student => student.grade === values.grade)
    }
    const classNames = [...new Set(result.map(student => student.className))]
    return classNames.map(className => (
      <Option key={className} value={className}>{className}</Option>
    ))
  }

  // 模态框相关函数
  const showModal = (record = null) => {
    if (record) {
      setEditingId(record.id)
      const isExempt = record.studentStatus !== '正常'
      const formValues = {
        ...record,
        testDate: record.testDate ? dayjs(record.testDate) : null,
        isExempt,
        exemptReason: isExempt ? record.studentStatus : undefined,
        remark: record.remark || '',
        ...record.testItems
      }
      form.setFieldsValue(formValues)
    } else {
      setEditingId(null)
      form.resetFields()
    }
    setIsModalVisible(true)
  }

  const handleCancel = () => {
    setIsModalVisible(false)
    setEditingId(null)
  }

  const handleOk = () => {
    form.validateFields()
      .then(values => {
        setLoading(true)
        setTimeout(() => {
          const { 
            testDate, educationId, studentName, gender, grade, className, 
            isExempt, exemptReason, remark, ...itemScores 
          } = values
          
          const testDateStr = testDate ? testDate.format('YYYY-MM-DD') : ''
          const studentStatus = isExempt && exemptReason ? exemptReason : '正常'
          const testItems = isExempt ? {} : { ...itemScores }
          
          const updatedRecord = {
            educationId,
            studentName,
            gender,
            grade,
            className,
            testDate: testDateStr,
            testItems,
            totalScore: 0,
            gradeLevel: '',
            studentStatus,
            remark: remark || ''
          }
          
          if (editingId) {
            const isTempRecord = String(editingId).startsWith('temp_')
            
            if (isTempRecord) {
              const newId = Date.now()
              dispatch(addTestRecord({ ...updatedRecord, id: newId }))
              message.success('体测记录添加成功')
            } else {
              const originalRecord = testRecords.find(record => record.id === editingId)
              if (originalRecord) {
                dispatch(updateTestRecord({ ...updatedRecord, id: editingId }))
                message.success('体测记录更新成功')
              }
            }
          } else {
            const existingRecord = testRecords.find(record => record.educationId === educationId)
            if (existingRecord) {
              dispatch(updateTestRecord({ ...updatedRecord, id: existingRecord.id }))
              message.success('体测记录更新成功')
            } else {
              const newId = Date.now()
              dispatch(addTestRecord({ ...updatedRecord, id: newId }))
              message.success('体测记录添加成功')
            }
          }
          
          // 更新选中的学生数据
          if (selectedStudent && selectedStudent.educationId === educationId) {
            setSelectedStudent({ ...updatedRecord, id: editingId || Date.now() })
          }
          
          setIsModalVisible(false)
          setLoading(false)
          setEditingId(null)
        }, 500)
      })
      .catch(info => {
        console.log('表单验证失败:', info)
        setLoading(false)
      })
  }

  // 学生列表列定义
  const studentColumns = [
    {
      title: '教育ID',
      dataIndex: 'educationId',
      key: 'educationId',
      width: 140,
    },
    {
      title: '姓名',
      dataIndex: 'studentName',
      key: 'studentName',
      width: 100,
    },
    {
      title: '性别',
      dataIndex: 'gender',
      key: 'gender',
      width: 60,
      render: (gender) => gender === 'male' ? '男' : '女'
    },
    {
      title: '年级',
      dataIndex: 'grade',
      key: 'grade',
      width: 80
    },
    {
      title: '班级',
      dataIndex: 'className',
      key: 'className',
      width: 100
    },
    {
      title: '状态',
      dataIndex: 'studentStatus',
      key: 'studentStatus',
      width: 100,
      render: (studentStatus = '正常') => (
        <span style={{ 
          color: studentStatus === '正常' ? '#52c41a' : 
                 studentStatus.includes('免测') ? '#1890ff' : '#faad14' 
        }}>
          {studentStatus}
        </span>
      )
    },
    {
      title: '测试日期',
      dataIndex: 'testDate',
      key: 'testDate',
      width: 100,
      render: (date) => date || '未测试'
    }
  ]

  // 渲染成绩详情
  const renderScoreDetails = () => {
    if (!selectedStudent) {
      return (
        <div style={{ 
          height: '100%', 
          display: 'flex', 
          alignItems: 'center', 
          justifyContent: 'center',
          color: '#999',
          fontSize: 16
        }}>
          <div style={{ textAlign: 'center' }}>
            <UserOutlined style={{ fontSize: 48, marginBottom: 16 }} />
            <div>请选择学生查看成绩详情</div>
            <div style={{ fontSize: 14, marginTop: 8 }}>双击此区域可编辑成绩</div>
          </div>
        </div>
      )
    }

    const testItems = getVisibleTestItems(selectedStudent.grade, selectedStudent.gender)
    
    return (
      <div style={{ padding: '16px', height: '100%', overflow: 'auto' }}>
        {/* 学生基本信息 */}
        <Card size="small" style={{ marginBottom: 16 }}>
          <Title level={4} style={{ margin: 0, marginBottom: 12 }}>学生基本信息</Title>
          <Row gutter={[16, 8]}>
            <Col span={6}>
              <Text strong>学籍号：</Text>
              <Text>{selectedStudent.educationId}</Text>
            </Col>
            <Col span={6}>
              <Text strong>姓名：</Text>
              <Text>{selectedStudent.studentName}</Text>
            </Col>
            <Col span={6}>
              <Text strong>性别：</Text>
              <Text>{selectedStudent.gender === 'male' ? '男' : '女'}</Text>
            </Col>
            <Col span={6}>
              <Text strong>免测：</Text>
              <Text>{selectedStudent.studentStatus === '正常' ? '否' : '是'}</Text>
            </Col>
            <Col span={6}>
              <Text strong>年级：</Text>
              <Text>{selectedStudent.grade}</Text>
            </Col>
            <Col span={6}>
              <Text strong>班级：</Text>
              <Text>{selectedStudent.className}</Text>
            </Col>
            <Col span={6}>
              <Text strong>测试日期：</Text>
              <Text>{selectedStudent.testDate || '未测试'}</Text>
            </Col>
            <Col span={6}>
              <Text strong>总分：</Text>
              <Text>{selectedStudent.totalScore || 0}</Text>
            </Col>
          </Row>
        </Card>

        {/* 学生成绩表 */}
        <Card size="small">
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 12 }}>
            <Title level={4} style={{ margin: 0 }}>学生成绩表</Title>
            <Button type="primary" icon={<EditOutlined />} onClick={() => showModal(selectedStudent)}>
              编辑成绩
            </Button>
          </div>
          
          <div style={{ 
            border: '1px solid #d9d9d9',
            borderRadius: '6px',
            overflow: 'hidden'
          }}>
            {/* 表头 */}
            <div style={{ 
              display: 'flex',
              backgroundColor: '#fafafa',
              borderBottom: '1px solid #d9d9d9'
            }}>
              <div style={{ 
                flex: '0 0 40px',
                padding: '8px 12px',
                borderRight: '1px solid #d9d9d9',
                fontWeight: 'bold',
                textAlign: 'center'
              }}>
                序号
              </div>
              <div style={{ 
                flex: '1',
                padding: '8px 12px',
                borderRight: '1px solid #d9d9d9',
                fontWeight: 'bold'
              }}>
                项目名称
              </div>
              <div style={{ 
                flex: '0 0 120px',
                padding: '8px 12px',
                borderRight: '1px solid #d9d9d9',
                fontWeight: 'bold',
                textAlign: 'center'
              }}>
                测试成绩
              </div>
              <div style={{ 
                flex: '0 0 80px',
                padding: '8px 12px',
                fontWeight: 'bold',
                textAlign: 'center'
              }}>
                单位
              </div>
            </div>
            
            {/* 表格内容 */}
            {testItems.map((item, index) => {
              const score = selectedStudent.testItems[item.code]
              const isSelected = index === 0 // 可以添加选中状态
              
              return (
                <div 
                  key={item.code}
                  style={{ 
                    display: 'flex',
                    backgroundColor: isSelected ? '#e6f7ff' : (index % 2 === 0 ? '#fafafa' : '#fff'),
                    borderBottom: index < testItems.length - 1 ? '1px solid #d9d9d9' : 'none',
                    cursor: 'pointer'
                  }}
                  onClick={() => {
                    // 可以添加行选中逻辑
                  }}
                >
                  <div style={{ 
                    flex: '0 0 40px',
                    padding: '8px 12px',
                    borderRight: '1px solid #d9d9d9',
                    textAlign: 'center'
                  }}>
                    {index + 1}
                  </div>
                  <div style={{ 
                    flex: '1',
                    padding: '8px 12px',
                    borderRight: '1px solid #d9d9d9'
                  }}>
                    {item.name}
                  </div>
                  <div style={{ 
                    flex: '0 0 120px',
                    padding: '8px 12px',
                    borderRight: '1px solid #d9d9d9',
                    textAlign: 'center',
                    color: score ? '#1890ff' : '#999',
                    fontWeight: score ? 'bold' : 'normal'
                  }}>
                    {score || '未测试'}
                  </div>
                  <div style={{ 
                    flex: '0 0 80px',
                    padding: '8px 12px',
                    textAlign: 'center',
                    color: '#666'
                  }}>
                    {item.unit}
                  </div>
                </div>
              )
            })}
          </div>
        </Card>
      </div>
    )
  }

  // 如果学生数据正在加载，显示加载状态
  if (students.loading) {
    return (
      <div style={{ 
        height: 'calc(100vh - 120px)', 
        display: 'flex', 
        alignItems: 'center', 
        justifyContent: 'center' 
      }}>
        <div style={{ textAlign: 'center' }}>
          <div style={{ fontSize: 16, marginBottom: 16 }}>正在加载学生数据...</div>
          <div style={{ color: '#999' }}>请稍候</div>
        </div>
      </div>
    )
  }

  // 如果没有学生数据，显示提示
  if (!students.items || students.items.length === 0) {
    return (
      <div style={{ 
        height: 'calc(100vh - 120px)', 
        display: 'flex', 
        alignItems: 'center', 
        justifyContent: 'center' 
      }}>
        <div style={{ textAlign: 'center' }}>
          <div style={{ fontSize: 16, marginBottom: 16 }}>暂无学生数据</div>
          <div style={{ color: '#999' }}>请先添加学生信息</div>
        </div>
      </div>
    )
  }

  return (
    <div style={{ height: 'calc(100vh - 120px)', display: 'flex', flexDirection: 'column' }}>
      <Title level={3} style={{ margin: '0 0 16px 0' }}>体测成绩管理</Title>
      
      {/* 搜索区域 */}
      <Card size="small" style={{ marginBottom: 16, flexShrink: 0 }}>
        <Form
          form={searchForm}
          layout="horizontal"
          initialValues={{
            grade: '',
            className: '',
            studentSearch: '',
            studentStatus: ''
          }}
        >
          <Row gutter={[8, 8]} align="middle" justify="space-between">
            <Row gutter={[8, 8]} align="middle">
              <Col>
                <Form.Item name="grade" label="年级" style={{ marginBottom: 0 }}>
                  <Select 
                    placeholder="年级" 
                    style={{ width: 120 }}
                    onChange={() => {
                      searchForm.setFieldsValue({ className: '' })
                    }}
                  >
                    <Option value="">全部</Option>
                    {getGradeOptions()}
                  </Select>
                </Form.Item>
              </Col>
              <Col>
                <Form.Item name="className" label="班级" style={{ marginBottom: 0 }}>
                  <Select placeholder="班级" style={{ width: 150 }}>
                    <Option value="">全部</Option>
                    {getClassOptions()}
                  </Select>
                </Form.Item>
              </Col>
              <Col>
                <Form.Item name="studentSearch" label="学生" style={{ marginBottom: 0 }}>
                  <Input placeholder="ID或姓名" allowClear style={{ width: 200 }} />
                </Form.Item>
              </Col>
              <Col>
                <Form.Item name="studentStatus" label="考生状态" style={{ marginBottom: 0 }}>
                  <Select placeholder="考生状态" style={{ width: 150 }}>
                    <Option value="">全部</Option>
                    <Option value="正常">正常</Option>
                    <Option value="因病免体">因病免体</Option>
                    <Option value="因伤免体">因伤免体</Option>
                    <Option value="重疾免测">重疾免测</Option>
                    <Option value="残疾免测">残疾免测</Option>
                    <Option value="其他免测">其他免测</Option>
                  </Select>
                </Form.Item>
              </Col>
              <Col>
                <Button type="primary" icon={<SearchOutlined />} onClick={handleSearch}>
                  搜索
                </Button>
              </Col>
              <Col>
                <Button onClick={handleReset}>
                  重置
                </Button>
              </Col>
            </Row>
            <Row gutter={[8, 8]} align="middle">
              <Col>
                <PhysicalTestImportExport 
                  onImportComplete={(data) => {
                    // 处理导入数据的逻辑
                    message.success('数据导入成功')
                  }}
                />
              </Col>
              <Col>
                <Button type="primary" icon={<ExportOutlined />}>
                  导出成绩
                </Button>
              </Col>
            </Row>
          </Row>
        </Form>
      </Card>

      {/* 分屏内容区域 */}
      <div style={{ flex: 1, display: 'flex', flexDirection: 'column', minHeight: 0 }}>
        {/* 上半部分：学生名单 */}
        <div style={{ 
          height: `${splitHeight}%`, 
          minHeight: '200px',
          display: 'flex',
          flexDirection: 'column'
        }}>
          <Card 
            size="small" 
            title="学生名单" 
            style={{ 
              height: '100%',
              display: 'flex',
              flexDirection: 'column'
            }}
            bodyStyle={{ 
              flex: 1,
              padding: '8px',
              display: 'flex',
              flexDirection: 'column',
              minHeight: 0
            }}
          >
            <Table
              columns={studentColumns}
              dataSource={filteredData.slice((currentPage - 1) * pageSize, currentPage * pageSize)}
              rowKey="id"
              size="small"
              pagination={{
                current: currentPage,
                pageSize: pageSize,
                total: filteredData.length,
                onChange: (page, size) => {
                  setCurrentPage(page)
                  setPageSize(size)
                },
                showSizeChanger: true,
                pageSizeOptions: ['10', '20', '50'],
                showTotal: (total) => `共 ${total} 条记录`,
                size: 'small'
              }}
              scroll={{ y: 'calc(100% - 55px)' }}
              onRow={(record) => ({
                onClick: () => handleStudentSelect(record),
                style: {
                  backgroundColor: selectedStudent?.educationId === record.educationId ? '#e6f7ff' : undefined,
                  cursor: 'pointer'
                }
              })}
            />
          </Card>
        </div>

        {/* 拖拽分隔条 */}
        <div
          style={{
            height: '8px',
            backgroundColor: '#f0f0f0',
            cursor: 'ns-resize',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            borderTop: '1px solid #d9d9d9',
            borderBottom: '1px solid #d9d9d9',
            position: 'relative'
          }}
          onMouseDown={handleMouseDown}
        >
          <div style={{
            width: '40px',
            height: '4px',
            backgroundColor: '#bfbfbf',
            borderRadius: '2px'
          }} />
        </div>

        {/* 下半部分：成绩详情 */}
        <div 
          style={{ 
            height: `${100 - splitHeight}%`,
            minHeight: '200px'
          }}
          onDoubleClick={handleScoreDoubleClick}
        >
          <Card 
            size="small" 
            title="学生成绩详情" 
            style={{ 
              height: '100%',
              display: 'flex',
              flexDirection: 'column'
            }}
            bodyStyle={{ 
              flex: 1,
              padding: 0,
              display: 'flex',
              flexDirection: 'column',
              minHeight: 0
            }}
          >
            {renderScoreDetails()}
          </Card>
        </div>
      </div>

      {/* 编辑成绩模态框 */}
      <Modal
        title="编辑体测成绩"
        open={isModalVisible}
        onOk={handleOk}
        onCancel={handleCancel}
        confirmLoading={loading}
        width={800}
      >
        <Form
          form={form}
          layout="vertical"
        >
          <Row gutter={16}>
            <Col span={8}>
              <Form.Item name="educationId" label="教育ID">
                <Input disabled placeholder="教育ID" />
              </Form.Item>
            </Col>
            <Col span={8}>
              <Form.Item name="studentName" label="学生姓名">
                <Input disabled placeholder="学生姓名" />
              </Form.Item>
            </Col>
            <Col span={8}>
              <Form.Item name="gender" label="性别">
                <Input disabled placeholder="性别" />
              </Form.Item>
            </Col>
          </Row>

          <Row gutter={16}>
            <Col span={8}>
              <Form.Item name="grade" label="年级">
                <Input disabled placeholder="年级" />
              </Form.Item>
            </Col>
            <Col span={8}>
              <Form.Item name="className" label="班级">
                <Input disabled placeholder="班级" />
              </Form.Item>
            </Col>
            <Col span={8}>
              <Form.Item
                name="testDate"
                label="测试日期"
                rules={[
                  ({ getFieldValue }) => ({
                    validator(_, value) {
                      if (!getFieldValue('isExempt') && !value) {
                        return Promise.reject(new Error('请选择测试日期!'));
                      }
                      return Promise.resolve();
                    },
                  })
                ]}
              >
                <DatePicker placeholder="请选择测试日期" style={{ width: '100%' }} />
              </Form.Item>
            </Col>
          </Row>

          <Divider titlePlacement="left">特殊情况</Divider>

          <Form.Item noStyle shouldUpdate>
            {() => {
              const isExempt = form.getFieldValue('isExempt') || false;
              
              return (
                <div style={{ display: 'flex', alignItems: 'center', gap: '12px', marginBottom: '16px' }}>
                  <Form.Item
                    name="isExempt"
                    valuePropName="checked"
                    style={{ marginBottom: 0 }}
                  >
                    <Checkbox 
                      style={{ borderRadius: '50%', marginRight: '8px' }}
                      onChange={(e) => {
                        const checked = e.target.checked;
                        if (!checked) {
                          form.setFieldsValue({ exemptReason: undefined, remark: '' });
                        }
                        form.validateFields(['exemptReason']).catch(() => {});
                        
                        const grade = form.getFieldValue('grade');
                        const gender = form.getFieldValue('gender');
                        if (grade && gender) {
                          const items = getVisibleTestItems(grade, gender);
                          const itemCodes = items.map(item => item.code);
                          if (checked) {
                            form.validateFields(itemCodes).catch(() => {});
                          }
                        }
                      }}
                    >
                      免测申请
                    </Checkbox>
                  </Form.Item>
                  
                  <Form.Item
                    name="exemptReason"
                    rules={[
                      ({ getFieldValue }) => ({
                        validator(_, value) {
                          if (getFieldValue('isExempt') && !value) {
                            return Promise.reject(new Error('请选择免测原因!'));
                          }
                          return Promise.resolve();
                        },
                      })
                    ]}
                    style={{ marginBottom: 0, minWidth: '180px' }}
                  >
                    <Select 
                      placeholder="请选择免测原因" 
                      style={{ width: '180px' }} 
                      disabled={!isExempt}
                      onChange={() => {
                        form.validateFields(['exemptReason']);
                      }}
                    >
                      <Option value="因病免体">因病免体</Option>
                      <Option value="因伤免体">因伤免体</Option>
                      <Option value="重疾免测">重疾免测</Option>
                      <Option value="残疾免测">残疾免测</Option>
                      <Option value="其他免测">其他免测</Option>
                    </Select>
                  </Form.Item>
                  
                  <span>备注说明</span>
                  
                  <Form.Item
                    name="remark"
                    style={{ marginBottom: 0, minWidth: '300px' }}
                  >
                    <Input 
                      placeholder="请输入备注说明（非必填）" 
                      style={{ width: '300px' }} 
                      showCount 
                      maxLength={200} 
                      disabled={!isExempt}
                    />
                  </Form.Item>
                </div>
              );
            }}
          </Form.Item>

          <Divider titlePlacement="left">测试项目</Divider>

          <Form.Item noStyle shouldUpdate={(prevValues, currentValues) => 
            prevValues.grade !== currentValues.grade || 
            prevValues.gender !== currentValues.gender ||
            prevValues.isExempt !== currentValues.isExempt
          }>
            {() => {
              const grade = form.getFieldValue('grade')
              const gender = form.getFieldValue('gender')
              const isExempt = form.getFieldValue('isExempt') || false
              
              if (!grade || !gender) {
                return null
              }
              
              const items = getVisibleTestItems(grade, gender)
              const rows = []
              
              for (let i = 0; i < items.length; i += 2) {
                const item1 = items[i]
                const item2 = items[i + 1]
                
                rows.push(
                  <Row gutter={16} key={i}>
                    <Col span={12}>
                      <Form.Item
                        name={item1.code}
                        label={item1.name}
                        rules={[
                          ({ getFieldValue }) => ({
                            validator(_, value) {
                              const isExempt = getFieldValue('isExempt');
                              if (isExempt) {
                                return Promise.resolve();
                              }
                              if (!value && value !== 0) {
                                return Promise.reject(new Error(`请输入${item1.name}!`));
                              }
                              if (isNaN(Number(value))) {
                                return Promise.reject(new Error('请输入数字!'));
                              }
                              return Promise.resolve();
                            },
                          })
                        ]}
                      >
                        <Input 
                          type="number" 
                          placeholder={`请输入${item1.name}`} 
                          step="0.1" 
                          style={{ width: '100%' }} 
                          disabled={isExempt} 
                        />
                      </Form.Item>
                    </Col>
                    {item2 && (
                      <Col span={12}>
                        <Form.Item
                          name={item2.code}
                          label={item2.name}
                          rules={[
                            ({ getFieldValue }) => ({
                              validator(_, value) {
                                const isExempt = getFieldValue('isExempt');
                                if (isExempt) {
                                  return Promise.resolve();
                                }
                                if (!value && value !== 0) {
                                  return Promise.reject(new Error(`请输入${item2.name}!`));
                                }
                                if (isNaN(Number(value))) {
                                  return Promise.reject(new Error('请输入数字!'));
                                }
                                return Promise.resolve();
                              },
                            })
                          ]}
                        >
                          <Input 
                            type="number" 
                            placeholder={`请输入${item2.name}`} 
                            step="0.1" 
                            style={{ width: '100%' }} 
                            disabled={isExempt} 
                          />
                        </Form.Item>
                      </Col>
                    )}
                  </Row>
                )
              }
              return rows
            }}
          </Form.Item>
        </Form>
      </Modal>
    </div>
  )
}

export default SplitScoreManagement