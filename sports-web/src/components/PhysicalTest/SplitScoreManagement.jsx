import React, { useState, useMemo, useCallback, useRef, useEffect } from 'react'
import { Table, Button, Modal, Form, Input, Select, message, Space, Typography, DatePicker, Card, Row, Col, Divider, Checkbox, Empty } from 'antd'
import { EditOutlined, SearchOutlined, ExportOutlined, UserOutlined, ReloadOutlined } from '@ant-design/icons'
import { useSelector, useDispatch } from 'react-redux'
import { updateTestRecord, createTestRecord } from '../../store/physicalTestSlice'
import { fetchStudents, fetchClasses } from '../../store/dataSlice'
import { getTestItemsForGrade } from '../../utils/gradeStageMapping'
import PhysicalTestImportExport from './PhysicalTestImportExport'
import dayjs from 'dayjs'

const { Title, Text } = Typography
const { Option } = Select

const SplitScoreManagement = () => {
  const [loading, setLoading] = useState(false)
  const [isModalVisible, setIsModalVisible] = useState(false)
  const [form] = Form.useForm()
  const [editingId, setEditingId] = useState(null)
  const [searchForm] = Form.useForm()
  
  // 服务端分页参数
  const [pagination, setPagination] = useState({ current: 1, pageSize: 20, total: 0 })
  const [filters, setFilters] = useState({ grade: '', class_code: '', search: '' })
  
  // 左右分屏状态
  const [selectedStudent, setSelectedStudent] = useState(null)
  const [leftWidth, setLeftWidth] = useState(35)
  const [isDragging, setIsDragging] = useState(false)
  const containerRef = useRef(null)

  const dispatch = useDispatch()
  const { testRecords } = useSelector(state => state.physicalTest)
  const { students, classes, schoolInfo = {} } = useSelector(state => state.data)

  // 加载学生数据 - 服务端分页
  const loadStudents = useCallback((params = {}) => {
    const queryParams = {
      page: params.page || pagination.current,
      page_size: params.pageSize || pagination.pageSize,
    }
    
    // 添加筛选条件
    if (params.grade || filters.grade) {
      queryParams.grade = params.grade || filters.grade
    }
    if (params.class_code || filters.class_code) {
      queryParams.class_code = params.class_code || filters.class_code
    }
    if (params.search || filters.search) {
      queryParams.search = params.search || filters.search
    }

    dispatch(fetchStudents(queryParams))
      .unwrap()
      .then((response) => {
        setPagination(prev => ({
          ...prev,
          current: response.page || 1,
          total: response.total || 0
        }))
      })
      .catch((error) => {
        message.error('加载学生数据失败: ' + error)
      })
  }, [dispatch, pagination.current, pagination.pageSize, filters])

  // 加载班级列表（用于筛选下拉框）
  useEffect(() => {
    dispatch(fetchClasses({ page_size: 100 }))
    loadStudents({ page: 1 })
  }, [dispatch])

  // 同步学生数据和体测记录
  const synchronizedData = useMemo(() => {
    const testRecordsMap = new Map()
    ;(testRecords.items || []).forEach(record => {
      const eduId = record.educationId || record.education_id
      if (eduId) testRecordsMap.set(eduId, record)
    })
    
    return (students.items || []).map(student => {
      const educationId = student.education_id || student.educationId || student.student_no
      const studentName = student.real_name || student.name || student.studentName
      const className = student.class_name || student.className || ''
      const grade = student.grade || ''
      
      const existingRecord = testRecordsMap.get(educationId)
      
      if (existingRecord) {
        return {
          ...existingRecord,
          id: student.id,
          educationId,
          studentName,
          gender: student.gender,
          grade,
          className
        }
      } else {
        return {
          id: student.id,
          educationId,
          studentName,
          gender: student.gender,
          grade,
          className,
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

  // 拖拽处理
  const handleMouseDown = useCallback((e) => {
    setIsDragging(true)
    e.preventDefault()
  }, [])

  const handleMouseMove = useCallback((e) => {
    if (!isDragging || !containerRef.current) return
    const containerRect = containerRef.current.getBoundingClientRect()
    const newLeftWidth = ((e.clientX - containerRect.left) / containerRect.width) * 100
    setLeftWidth(Math.max(25, Math.min(50, newLeftWidth)))
  }, [isDragging])

  const handleMouseUp = useCallback(() => {
    setIsDragging(false)
  }, [])

  useEffect(() => {
    if (isDragging) {
      document.addEventListener('mousemove', handleMouseMove)
      document.addEventListener('mouseup', handleMouseUp)
      document.body.style.cursor = 'ew-resize'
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
    const schoolLevel = schoolInfo?.schoolLevel || 'primary-middle'
    if (schoolLevel === 'primary' && stage !== 'primary') return []
    if (schoolLevel === 'middle' && stage === 'primary') return []
    return getTestItemsForGrade(grade, gender)
  }

  // 搜索处理 - 服务端筛选
  const handleSearch = () => {
    const values = searchForm.getFieldsValue()
    const newFilters = {
      grade: values.grade || '',
      class_code: values.className || '',
      search: values.studentSearch || ''
    }
    setFilters(newFilters)
    loadStudents({ page: 1, ...newFilters })
  }

  const handleReset = () => {
    searchForm.resetFields()
    setFilters({ grade: '', class_code: '', search: '' })
    setSelectedStudent(null)
    loadStudents({ page: 1, grade: '', class_code: '', search: '' })
  }

  // 分页变化 - 服务端分页
  const handleTableChange = (page, pageSize) => {
    setPagination(prev => ({ ...prev, current: page, pageSize }))
    loadStudents({ page, pageSize })
  }

  const handleStudentSelect = (record) => {
    setSelectedStudent(record)
  }

  // 获取年级选项（从班级数据中提取）
  const gradeOptions = useMemo(() => {
    const grades = [...new Set((classes.items || []).map(c => c.grade).filter(Boolean))]
    return grades
  }, [classes.items])

  // 获取班级选项（根据选中的年级筛选）
  const classOptions = useMemo(() => {
    const selectedGrade = searchForm.getFieldValue('grade')
    let filteredClasses = classes.items || []
    if (selectedGrade) {
      filteredClasses = filteredClasses.filter(c => c.grade === selectedGrade)
    }
    return filteredClasses.map(c => ({ code: c.class_code, name: c.class_name }))
  }, [classes.items, searchForm])

  const showModal = (record = null) => {
    if (record) {
      setEditingId(record.id)
      const isExempt = record.studentStatus !== '正常'
      form.setFieldsValue({
        ...record,
        testDate: record.testDate ? dayjs(record.testDate) : null,
        isExempt,
        exemptReason: isExempt ? record.studentStatus : undefined,
        remark: record.remark || '',
        ...record.testItems
      })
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
    form.validateFields().then(values => {
      setLoading(true)
      setTimeout(() => {
        const { testDate, educationId, studentName, gender, grade, className, isExempt, exemptReason, remark, ...itemScores } = values
        
        const updatedRecord = {
          educationId,
          studentName,
          gender,
          grade,
          className,
          testDate: testDate ? testDate.format('YYYY-MM-DD') : '',
          testItems: isExempt ? {} : { ...itemScores },
          totalScore: 0,
          gradeLevel: '',
          studentStatus: isExempt && exemptReason ? exemptReason : '正常',
          remark: remark || ''
        }
        
        if (editingId) {
          const isTempRecord = String(editingId).startsWith('temp_')
          if (isTempRecord) {
            dispatch(createTestRecord({ ...updatedRecord, id: Date.now() }))
            message.success('体测记录添加成功')
          } else {
            dispatch(updateTestRecord({ ...updatedRecord, id: editingId }))
            message.success('体测记录更新成功')
          }
        }
        
        if (selectedStudent && selectedStudent.educationId === educationId) {
          setSelectedStudent({ ...updatedRecord, id: editingId || Date.now() })
        }
        
        setIsModalVisible(false)
        setLoading(false)
        setEditingId(null)
      }, 500)
    }).catch(() => setLoading(false))
  }

  // 学生列表列定义
  const studentColumns = [
    { title: '姓名', dataIndex: 'studentName', key: 'studentName', width: 80, ellipsis: true },
    { title: '班级', dataIndex: 'className', key: 'className', width: 100, ellipsis: true },
    {
      title: '状态', dataIndex: 'studentStatus', key: 'studentStatus', width: 70,
      render: (status = '正常') => (
        <span style={{ color: status === '正常' ? '#52c41a' : '#1890ff', fontSize: 12 }}>
          {status === '正常' ? '正常' : '免测'}
        </span>
      )
    },
    {
      title: '测试', dataIndex: 'testDate', key: 'testDate', width: 70,
      render: (date) => (
        <span style={{ color: date ? '#52c41a' : '#999', fontSize: 12 }}>
          {date ? '已测' : '未测'}
        </span>
      )
    }
  ]

  // 渲染成绩详情面板
  const renderScoreDetails = () => {
    if (!selectedStudent) {
      return (
        <div style={{ height: '100%', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
          <Empty
            image={<UserOutlined style={{ fontSize: 64, color: '#d9d9d9' }} />}
            description={
              <div>
                <div style={{ color: '#999', marginBottom: 8 }}>请从左侧选择学生</div>
                <div style={{ color: '#bbb', fontSize: 12 }}>点击学生查看成绩详情</div>
              </div>
            }
          />
        </div>
      )
    }

    const testItems = getVisibleTestItems(selectedStudent.grade, selectedStudent.gender)
    
    return (
      <div style={{ height: '100%', display: 'flex', flexDirection: 'column', overflow: 'hidden' }}>
        <Card size="small" style={{ marginBottom: 12, flexShrink: 0 }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
            <div>
              <Title level={4} style={{ margin: 0, marginBottom: 8 }}>{selectedStudent.studentName}</Title>
              <Space size={16} wrap>
                <Text type="secondary">学籍号：{selectedStudent.educationId}</Text>
                <Text type="secondary">性别：{selectedStudent.gender === 'male' ? '男' : '女'}</Text>
                <Text type="secondary">年级：{selectedStudent.grade}</Text>
                <Text type="secondary">班级：{selectedStudent.className}</Text>
              </Space>
            </div>
            <Button type="primary" icon={<EditOutlined />} onClick={() => showModal(selectedStudent)}>
              编辑成绩
            </Button>
          </div>
          <Divider style={{ margin: '12px 0' }} />
          <Row gutter={24}>
            <Col span={6}>
              <Text type="secondary">测试状态：</Text>
              <Text strong style={{ color: selectedStudent.studentStatus === '正常' ? '#52c41a' : '#1890ff' }}>
                {selectedStudent.studentStatus}
              </Text>
            </Col>
            <Col span={6}>
              <Text type="secondary">测试日期：</Text>
              <Text strong>{selectedStudent.testDate || '未测试'}</Text>
            </Col>
            <Col span={6}>
              <Text type="secondary">总分：</Text>
              <Text strong style={{ color: '#1890ff', fontSize: 18 }}>{selectedStudent.totalScore || '--'}</Text>
            </Col>
            <Col span={6}>
              <Text type="secondary">等级：</Text>
              <Text strong>{selectedStudent.gradeLevel || '--'}</Text>
            </Col>
          </Row>
        </Card>

        <Card 
          size="small" 
          title="体测成绩明细" 
          style={{ flex: 1, display: 'flex', flexDirection: 'column', overflow: 'hidden' }}
          styles={{ body: { flex: 1, overflow: 'auto', padding: 0 } }}
        >
          <Table
            size="small"
            dataSource={(testItems.items || []).map((item, index) => ({
              key: item.code,
              index: index + 1,
              name: item.name,
              score: selectedStudent.testItems?.[item.code],
              unit: item.unit
            }))}
            columns={[
              { title: '序号', dataIndex: 'index', width: 60, align: 'center' },
              { title: '测试项目', dataIndex: 'name', width: 150 },
              { 
                title: '成绩', dataIndex: 'score', width: 120, align: 'center',
                render: (score, record) => (
                  <span style={{ color: score ? '#1890ff' : '#999', fontWeight: score ? 'bold' : 'normal' }}>
                    {score ? `${score} ${record.unit}` : '未测试'}
                  </span>
                )
              },
              { title: '单位', dataIndex: 'unit', width: 80, align: 'center' },
              { title: '得分', width: 80, align: 'center', render: () => '--' },
              { title: '等级', width: 80, align: 'center', render: () => '--' }
            ]}
            pagination={false}
            scroll={{ y: 'calc(100% - 55px)' }}
          />
        </Card>
      </div>
    )
  }

  if (students.loading && !students.items?.length) {
    return (
      <div style={{ height: 'calc(100vh - 120px)', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
        <div style={{ textAlign: 'center', fontSize: 16 }}>正在加载学生数据...</div>
      </div>
    )
  }

  return (
    <div style={{ height: 'calc(100vh - 120px)', display: 'flex', flexDirection: 'column' }}>
      {/* 顶部搜索栏 */}
      <Card size="small" style={{ marginBottom: 12, flexShrink: 0 }}>
        <Form form={searchForm} layout="inline" style={{ display: 'flex', flexWrap: 'wrap', gap: 8 }}>
          <Form.Item name="grade" style={{ marginBottom: 0 }}>
            <Select placeholder="年级" style={{ width: 100 }} allowClear onChange={() => searchForm.setFieldsValue({ className: '' })}>
              {gradeOptions.map(grade => <Option key={grade} value={grade}>{grade}</Option>)}
            </Select>
          </Form.Item>
          <Form.Item name="className" style={{ marginBottom: 0 }}>
            <Select placeholder="班级" style={{ width: 120 }} allowClear>
              {classOptions.map(c => <Option key={c.code} value={c.code}>{c.name}</Option>)}
            </Select>
          </Form.Item>
          <Form.Item name="studentSearch" style={{ marginBottom: 0 }}>
            <Input placeholder="姓名/学籍号" allowClear style={{ width: 140 }} onPressEnter={handleSearch} />
          </Form.Item>
          <Button type="primary" icon={<SearchOutlined />} onClick={handleSearch} loading={students.loading}>搜索</Button>
          <Button icon={<ReloadOutlined />} onClick={handleReset}>重置</Button>
          <div style={{ flex: 1 }} />
          <PhysicalTestImportExport onImportComplete={() => { message.success('数据导入成功'); loadStudents({ page: 1 }) }} />
          <Button icon={<ExportOutlined />}>导出</Button>
        </Form>
      </Card>

      {/* 左右分屏内容区 */}
      <div ref={containerRef} style={{ flex: 1, display: 'flex', minHeight: 0 }}>
        {/* 左侧：学生列表 */}
        <div style={{ width: `${leftWidth}%`, display: 'flex', flexDirection: 'column', minWidth: 280 }}>
          <Card
            size="small"
            title={<span>学生列表 <Text type="secondary" style={{ fontWeight: 'normal' }}>({pagination.total}人)</Text></span>}
            style={{ height: '100%', display: 'flex', flexDirection: 'column' }}
            styles={{ body: { flex: 1, padding: 0, overflow: 'hidden' } }}
          >
            <Table
              columns={studentColumns}
              dataSource={synchronizedData}
              rowKey="id"
              size="small"
              loading={students.loading}
              pagination={{
                current: pagination.current,
                pageSize: pagination.pageSize,
                total: pagination.total,
                onChange: handleTableChange,
                showSizeChanger: true,
                pageSizeOptions: ['10', '20', '50'],
                showTotal: (total, range) => `${range[0]}-${range[1]} / ${total}`,
                size: 'small'
              }}
              scroll={{ y: 'calc(100vh - 360px)' }}
              onRow={(record) => ({
                onClick: () => handleStudentSelect(record),
                style: {
                  backgroundColor: selectedStudent?.id === record.id ? '#e6f7ff' : undefined,
                  cursor: 'pointer'
                }
              })}
            />
          </Card>
        </div>

        {/* 拖拽分隔条 */}
        <div
          style={{
            width: 8,
            backgroundColor: isDragging ? '#1890ff' : '#f0f0f0',
            cursor: 'ew-resize',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            flexShrink: 0,
            transition: 'background-color 0.2s'
          }}
          onMouseDown={handleMouseDown}
        >
          <div style={{ width: 4, height: 40, backgroundColor: '#bfbfbf', borderRadius: 2 }} />
        </div>

        {/* 右侧：成绩详情 */}
        <div style={{ flex: 1, minWidth: 400, paddingLeft: 8 }}>
          {renderScoreDetails()}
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
        destroyOnHidden
      >
        <Form form={form} layout="vertical">
          <Row gutter={16}>
            <Col span={8}>
              <Form.Item name="educationId" label="教育ID"><Input disabled /></Form.Item>
            </Col>
            <Col span={8}>
              <Form.Item name="studentName" label="学生姓名"><Input disabled /></Form.Item>
            </Col>
            <Col span={8}>
              <Form.Item name="testDate" label="测试日期" rules={[{ required: true, message: '请选择测试日期' }]}>
                <DatePicker style={{ width: '100%' }} />
              </Form.Item>
            </Col>
          </Row>
          <Row gutter={16}>
            <Col span={8}><Form.Item name="grade" label="年级"><Input disabled /></Form.Item></Col>
            <Col span={8}><Form.Item name="className" label="班级"><Input disabled /></Form.Item></Col>
            <Col span={8}><Form.Item name="gender" label="性别"><Input disabled /></Form.Item></Col>
          </Row>

          <Divider>特殊情况</Divider>
          <Row gutter={16} align="middle">
            <Col>
              <Form.Item name="isExempt" valuePropName="checked" style={{ marginBottom: 0 }}>
                <Checkbox>免测申请</Checkbox>
              </Form.Item>
            </Col>
            <Col>
              <Form.Item noStyle shouldUpdate>
                {() => (
                  <Form.Item name="exemptReason" style={{ marginBottom: 0 }}>
                    <Select placeholder="免测原因" style={{ width: 150 }} disabled={!form.getFieldValue('isExempt')}>
                      <Option value="因病免体">因病免体</Option>
                      <Option value="因伤免体">因伤免体</Option>
                      <Option value="残疾免测">残疾免测</Option>
                      <Option value="其他免测">其他免测</Option>
                    </Select>
                  </Form.Item>
                )}
              </Form.Item>
            </Col>
            <Col flex={1}>
              <Form.Item name="remark" style={{ marginBottom: 0 }}><Input placeholder="备注说明" /></Form.Item>
            </Col>
          </Row>

          <Divider>测试项目</Divider>
          <Form.Item noStyle shouldUpdate>
            {() => {
              const grade = form.getFieldValue('grade')
              const gender = form.getFieldValue('gender')
              const isExempt = form.getFieldValue('isExempt')
              if (!grade || !gender) return null
              
              const items = getVisibleTestItems(grade, gender)
              const rows = []
              for (let i = 0; i < items.length; i += 3) {
                rows.push(
                  <Row gutter={16} key={i}>
                    {[0, 1, 2].map(offset => {
                      const item = items[i + offset]
                      if (!item) return null
                      return (
                        <Col span={8} key={item.code}>
                          <Form.Item name={item.code} label={`${item.name} (${item.unit})`}>
                            <Input type="number" step="0.1" disabled={isExempt} placeholder={`请输入${item.name}`} />
                          </Form.Item>
                        </Col>
                      )
                    })}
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
