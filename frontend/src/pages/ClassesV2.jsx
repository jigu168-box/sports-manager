// 班级管理V2页面 - 完整的CRUD功能
import React, { useEffect, useState } from 'react'
import { useDispatch, useSelector } from 'react-redux'
import {
  Table, Button, Space, Card, message, Modal, Form, Input, Select,
  Popconfirm, Tag, Tooltip, Row, Col, Statistic, Alert, InputNumber,
  Descriptions, Badge, Switch
} from 'antd'
import {
  TeamOutlined, PlusOutlined, EditOutlined, DeleteOutlined,
  ReloadOutlined, SearchOutlined, UserOutlined, BookOutlined,
  ApiOutlined, InfoCircleOutlined, ExclamationCircleOutlined,
  DownloadOutlined, ClearOutlined, ToolOutlined
} from '@ant-design/icons'

// V2 Redux actions
import {
  fetchClassesV2, createClassV2, updateClassV2, deleteClassV2,
  setSelectedClass, clearClassesError
} from '../store/dataSliceV2'
import { academicV2Service } from '../services'
import ClassCompletionModalV2 from '../components/ClassManagement/ClassCompletionModalV2'

const { Option } = Select
const { TextArea } = Input

const ClassesV2 = () => {
  const dispatch = useDispatch()
  const { classes, students, selectedClass } = useSelector(state => state.dataV2)
  const authV2 = useSelector(state => state.authV2)
  
  // 本地状态
  const [isModalVisible, setIsModalVisible] = useState(false)
  const [isDetailModalVisible, setIsDetailModalVisible] = useState(false)
  const [isCompletionModalVisible, setIsCompletionModalVisible] = useState(false)
  const [modalType, setModalType] = useState('create') // 'create' | 'edit'
  const [searchText, setSearchText] = useState('')
  const [filterGrade, setFilterGrade] = useState('')
  const [filterSchoolYear, setFilterSchoolYear] = useState('')
  const [selectedClassDetail, setSelectedClassDetail] = useState(null)
  const [autoGenerateCode, setAutoGenerateCode] = useState(true)
  const [currentAcademicYear, setCurrentAcademicYear] = useState('')
  const [form] = Form.useForm()

  console.log('ClassesV2 - classes:', classes)

  // 班级编码自动生成函数
  const generateClassCode = (grade, schoolType, classNumber) => {
    // 年级映射
    const gradeMap = {
      '1': '11', '2': '12', '3': '13', '4': '14', '5': '15', '6': '16',
      '7': '21', '8': '22', '9': '23', '10': '31', '11': '32', '12': '33'
    }
    
    // 校区映射
    const schoolMap = {
      '主校区': '01',
      '分校区': '02', 
      '新校区': '03'
    }
    
    const gradeCode = gradeMap[grade] || '11'
    const schoolCode = schoolMap[schoolType] || '01'
    const classCode = String(classNumber).padStart(1, '0')
    
    return `${gradeCode}${schoolCode}${classCode}`
  }

  // 解析班级编码为友好格式
  const parseClassCode = (classCode) => {
    if (!classCode || classCode.length !== 5) return classCode
    
    const gradeCode = classCode.substring(0, 2)
    const schoolCode = classCode.substring(2, 4)
    const classNumber = classCode.substring(4, 5)
    
    const gradeMap = {
      '11': '一年级', '12': '二年级', '13': '三年级',
      '14': '四年级', '15': '五年级', '16': '六年级',
      '21': '初一', '22': '初二', '23': '初三',
      '31': '高一', '32': '高二', '33': '高三'
    }
    
    const schoolMap = {
      '01': '主校区',
      '02': '分校区',
      '03': '新校区'
    }
    
    const grade = gradeMap[gradeCode] || gradeCode
    const school = schoolMap[schoolCode] || '校区'
    
    return `${grade}${school}${classNumber}班`
  }

  // 获取当前学年
  const fetchCurrentAcademicYear = async () => {
    try {
      const response = await academicV2Service.academicYear.getCurrent()
      setCurrentAcademicYear(response.current_academic_year)
      return response.current_academic_year
    } catch (error) {
      console.error('获取当前学年失败:', error)
      // 如果获取失败，使用默认学年
      const currentYear = new Date().getFullYear()
      const defaultYear = `${currentYear}-${currentYear + 1}`
      setCurrentAcademicYear(defaultYear)
      return defaultYear
    }
  }

  // 获取当前学年
  const getCurrentAcademicYear = () => {
    return currentAcademicYear || (() => {
      const currentYear = new Date().getFullYear()
      return `${currentYear}-${currentYear + 1}`
    })()
  }

  // 计算需要补全信息的班级数量
  const incompleteClassesCount = classes.items?.filter(cls => 
    !cls.class_teacher_name || cls.class_teacher_name === '待分配' || cls.class_teacher_name.trim() === ''
  ).length || 0

  // 获取班级列表
  const fetchClasses = (params = {}) => {
    const searchParams = {
      page: classes.page || 1,
      page_size: classes.pageSize || 20,
      ...params
    }
    
    if (searchText) {
      searchParams.search = searchText
    }
    if (filterGrade) {
      searchParams.grade = filterGrade
    }
    if (filterSchoolYear) {
      searchParams.academic_year = filterSchoolYear
    }
    
    console.log('获取班级列表，参数:', searchParams)
    dispatch(fetchClassesV2(searchParams))
  }

  // 初始加载
  useEffect(() => {
    const initializeData = async () => {
      // 先获取当前学年
      await fetchCurrentAcademicYear()
      // 然后获取班级列表
      fetchClasses()
    }
    initializeData()
  }, [])

  // 错误处理
  useEffect(() => {
    if (classes.error) {
      message.error(`操作失败: ${classes.error}`)
      dispatch(clearClassesError())
    }
  }, [classes.error, dispatch])

  // 表格列定义
  const columns = [
    {
      title: '年级编号',
      dataIndex: 'grade_code',
      key: 'grade_code',
      width: 90,
      align: 'center',
      render: (text) => (
        <span style={{ fontFamily: 'monospace', fontWeight: 'bold' }}>{text}</span>
      )
    },
    {
      title: '班级编号',
      dataIndex: 'class_code',
      key: 'class_code',
      width: 110,
      align: 'center',
      render: (text) => (
        <Space size="small">
          <TeamOutlined />
          <span style={{ fontFamily: 'monospace', fontWeight: 'bold' }}>{text}</span>
        </Space>
      )
    },
    {
      title: '年级',
      dataIndex: 'grade',
      key: 'grade',
      width: 80,
      align: 'center',
      render: (grade) => {
        // 直接显示后端返回的年级名称
        if (!grade) return <Tag color="default">未分配</Tag>
        return <Tag color="blue">{grade}</Tag>
      },
      filters: [
        { text: '一年级', value: '1' },
        { text: '二年级', value: '2' },
        { text: '三年级', value: '3' },
        { text: '四年级', value: '4' },
        { text: '五年级', value: '5' },
        { text: '六年级', value: '6' },
        { text: '初一', value: '7' },
        { text: '初二', value: '8' },
        { text: '初三', value: '9' },
        { text: '高一', value: '10' },
        { text: '高二', value: '11' },
        { text: '高三', value: '12' }
      ]
    },
    {
      title: '班级名称',
      dataIndex: 'class_name',
      key: 'class_name',
      width: 140,
      align: 'center',
      ellipsis: true,
      render: (text, record) => (
        <Space size="small">
          <BookOutlined />
          <Tooltip title={text}>
            <span style={{ fontWeight: 'bold' }}>{text}</span>
          </Tooltip>
          <Button
            type="link"
            size="small"
            icon={<InfoCircleOutlined />}
            onClick={() => handleViewDetail(record)}
            style={{ padding: 0, height: 'auto' }}
          />
        </Space>
      )
    },
    {
      title: '学年',
      dataIndex: 'academic_year',
      key: 'academic_year',
      width: 100,
      align: 'center',
      render: (year) => <Tag color="green">{year}学年</Tag>
    },
    {
      title: '班主任',
      dataIndex: 'class_teacher_name',
      key: 'class_teacher_name',
      width: 90,
      align: 'center',
      ellipsis: true,
      render: (teacher) => (
        <Tooltip title={teacher || '未分配'}>
          {teacher || <span style={{ color: '#ccc' }}>未分配</span>}
        </Tooltip>
      )
    },
    {
      title: '副班主任',
      dataIndex: 'assistant_teacher_name',
      key: 'assistant_teacher_name',
      width: 90,
      align: 'center',
      ellipsis: true,
      render: (teacher) => (
        <Tooltip title={teacher || '未分配'}>
          {teacher || <span style={{ color: '#ccc' }}>未分配</span>}
        </Tooltip>
      )
    },
    {
      title: '体育教师',
      dataIndex: 'sports_teacher_name',
      key: 'sports_teacher_name',
      width: 90,
      align: 'center',
      ellipsis: true,
      render: (teacher) => (
        <Tooltip title={teacher || '未分配'}>
          {teacher || <span style={{ color: '#ccc' }}>未分配</span>}
        </Tooltip>
      )
    },
    {
      title: '学生数',
      dataIndex: 'student_count',
      key: 'student_count',
      width: 80,
      align: 'center',
      render: (count, record) => (
        <Space size="small">
          <UserOutlined />
          <span>{count || 0}</span>
          {(count || 0) > 50 && <Badge status="warning" />}
        </Space>
      ),
      sorter: true
    },
    {
      title: '教室',
      dataIndex: 'classroom',
      key: 'classroom',
      width: 90,
      align: 'center',
      ellipsis: true,
      render: (classroom) => (
        <Tooltip title={classroom || '未分配'}>
          {classroom || <span style={{ color: '#ccc' }}>未分配</span>}
        </Tooltip>
      )
    },
    {
      title: '状态',
      dataIndex: 'status',
      key: 'status',
      width: 80,
      align: 'center',
      render: (status) => {
        const statusConfig = {
          active: { color: 'success', text: '正常' },
          inactive: { color: 'default', text: '停用' },
          graduated: { color: 'processing', text: '已毕业' }
        }
        const config = statusConfig[status] || { color: 'default', text: status }
        return <Badge status={config.color} text={config.text} />
      },
      filters: [
        { text: '正常', value: 'active' },
        { text: '停用', value: 'inactive' },
        { text: '已毕业', value: 'graduated' }
      ]
    },
    {
      title: '创建时间',
      dataIndex: 'created_at',
      key: 'created_at',
      width: 100,
      align: 'center',
      render: (time) => new Date(time).toLocaleDateString()
    },
    {
      title: '操作',
      key: 'actions',
      width: 120,
      align: 'center',
      fixed: 'right',
      render: (_, record) => (
        <Space size="small">
          <Tooltip title="编辑班级">
            <Button
              type="link"
              icon={<EditOutlined />}
              onClick={() => handleEdit(record)}
              size="small"
              style={{ padding: 0 }}
            />
          </Tooltip>
          
          <Tooltip title="删除班级">
            <Popconfirm
              title="确定要删除这个班级吗？"
              description="删除后无法恢复，请谨慎操作。"
              onConfirm={() => handleDelete(record.id)}
              okText="确定"
              cancelText="取消"
            >
              <Button
                type="link"
                danger
                icon={<DeleteOutlined />}
                size="small"
                style={{ padding: 0 }}
              />
            </Popconfirm>
          </Tooltip>
        </Space>
      )
    }
  ]

  // 处理创建班级
  const handleCreate = async () => {
    setModalType('create')
    setIsModalVisible(true)
    form.resetFields()
    
    // 确保有当前学年
    const academicYear = currentAcademicYear || await fetchCurrentAcademicYear()
    
    // 设置默认值
    form.setFieldsValue({
      academic_year: academicYear,
      status: 'active'
    })
  }

  // 处理编辑班级
  const handleEdit = (record) => {
    setModalType('edit')
    setIsModalVisible(true)
    dispatch(setSelectedClass(record))
    
    // 映射后端字段到表单字段
    const formData = {
      ...record,
      max_students: record.max_student_count, // 字段名映射
      academic_year: record.academic_year || getCurrentAcademicYear(),
      class_teacher_name: record.class_teacher_name || '',
      assistant_teacher_name: record.assistant_teacher_name || '',
      sports_teacher_name: record.sports_teacher_name || '',
      classroom: record.classroom || '',
      status: record.status || 'active'
    }
    
    form.setFieldsValue(formData)
  }

  // 处理查看详情
  const handleViewDetail = (record) => {
    setSelectedClassDetail(record)
    setIsDetailModalVisible(true)
  }

  // 处理删除班级
  const handleDelete = async (classId) => {
    try {
      await dispatch(deleteClassV2(classId)).unwrap()
      message.success('班级删除成功')
      fetchClasses() // 刷新列表
    } catch (error) {
      message.error(`删除失败: ${error}`)
    }
  }

  // 处理表单提交
  const handleSubmit = async (values) => {
    try {
      // 如果启用自动生成编码且是创建模式
      if (modalType === 'create' && autoGenerateCode && values.grade && values.schoolType && values.classNumber) {
        values.class_code = generateClassCode(values.grade, values.schoolType, values.classNumber)
        values.class_name = parseClassCode(values.class_code)
      }
      
      // 设置默认学年
      if (!values.academic_year) {
        values.academic_year = getCurrentAcademicYear()
      }
      
      // 映射字段名称到后端期望的格式
      const submitData = {
        class_code: values.class_code,
        class_name: values.class_name || values.class_code,
        grade: values.grade,
        academic_year: values.academic_year,
        class_teacher_name: values.class_teacher_name,
        assistant_teacher_name: values.assistant_teacher_name,
        sports_teacher_name: values.sports_teacher_name,
        classroom: values.classroom,
        max_student_count: values.max_students,
        status: values.status,
        description: values.description
      }
      
      if (modalType === 'create') {
        await dispatch(createClassV2(submitData)).unwrap()
        message.success('班级创建成功')
      } else {
        await dispatch(updateClassV2({ 
          classId: selectedClass?.id, 
          classData: submitData 
        })).unwrap()
        message.success('班级更新成功')
      }
      
      setIsModalVisible(false)
      form.resetFields()
      fetchClasses() // 刷新列表
    } catch (error) {
      message.error(`操作失败: ${error}`)
    }
  }

  // 处理清空所有班级
  const handleClearAllClasses = () => {
    Modal.confirm({
      title: '⚠️ 危险操作确认',
      content: (
        <div>
          <p style={{ color: '#ff4d4f', fontWeight: 'bold' }}>
            您确定要清空所有班级信息吗？
          </p>
          <p>此操作将删除系统中的所有班级数据，包括：</p>
          <ul style={{ marginLeft: 20, color: '#666' }}>
            <li>所有班级的基本信息</li>
            <li>班级与学生的关联关系</li>
            <li>相关的教学安排数据</li>
          </ul>
          <p style={{ color: '#ff4d4f', fontWeight: 'bold' }}>
            ⚠️ 此操作不可恢复，请三思而后行！
          </p>
        </div>
      ),
      okText: '我确认清空',
      okType: 'danger',
      cancelText: '取消',
      width: 500,
      onOk: async () => {
        try {
          await academicV2Service.classes.deleteAll()
          message.success('班级信息清空成功')
          fetchClasses()
        } catch (error) {
          message.error(`清空失败: ${error.response?.data?.detail || error.message}`)
        }
      }
    })
  }

  // 处理导出班级数据
  const handleExport = async () => {
    try {
      console.log('开始导出班级数据...')
      const response = await academicV2Service.classes.export('excel')
      
      // 创建下载链接
      const blob = new Blob([response.data], {
        type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
      })
      
      const url = window.URL.createObjectURL(blob)
      const link = document.createElement('a')
      link.href = url
      
      // 从响应头获取文件名，或使用默认文件名
      const contentDisposition = response.headers['content-disposition']
      let filename = '班级信息.xlsx'
      if (contentDisposition) {
        const filenameMatch = contentDisposition.match(/filename=(.+)/)
        if (filenameMatch) {
          filename = filenameMatch[1]
        }
      }
      
      link.download = filename
      document.body.appendChild(link)
      link.click()
      document.body.removeChild(link)
      window.URL.revokeObjectURL(url)
      
      message.success('班级数据导出成功')
    } catch (error) {
      console.error('导出失败:', error)
      message.error(`导出失败: ${error.response?.data?.detail || error.message}`)
    }
  }

  // 处理班级信息补全
  const handleClassCompletion = async (completionData) => {
    try {
      // 批量更新班级信息
      for (const classData of completionData) {
        await dispatch(updateClassV2({
          classId: classData.id,
          classData: {
            class_teacher_name: classData.class_teacher_name,
            assistant_teacher_name: classData.assistant_teacher_name,
            classroom: classData.classroom
          }
        })).unwrap()
      }
      
      message.success(`成功补全 ${completionData.length} 个班级的信息`)
      setIsCompletionModalVisible(false)
      fetchClasses()
    } catch (error) {
      message.error(`补全失败: ${error}`)
    }
  }

  // 处理搜索
  const handleSearch = () => {
    fetchClasses({ page: 1 }) // 搜索时重置到第一页
  }

  // 处理分页变化
  const handleTableChange = (pagination, filters, sorter) => {
    const params = {
      page: pagination.current,
      page_size: pagination.pageSize
    }
    
    // 处理过滤
    if (filters.grade && filters.grade.length > 0) {
      params.grade = filters.grade[0]
    }
    if (filters.status && filters.status.length > 0) {
      params.status = filters.status[0]
    }
    
    // 处理排序
    if (sorter.field) {
      params.sort_by = sorter.field
      params.sort_order = sorter.order === 'ascend' ? 'asc' : 'desc'
    }
    
    fetchClasses(params)
  }

  return (
    <div style={{ padding: '24px' }}>
      {/* 页面标题 */}
      <div style={{ marginBottom: '24px' }}>
        <h1 style={{ margin: 0, fontSize: '24px', fontWeight: 'bold' }}>
          <TeamOutlined style={{ marginRight: '8px' }} />
          班级管理 (V2)
        </h1>
        <p style={{ margin: '8px 0 0 0', color: '#666' }}>
          管理班级信息，包括班级设置、学生分配和教师安排
        </p>
      </div>

      {/* 统计信息 */}
      <Row gutter={16} style={{ marginBottom: '24px' }}>
        <Col span={6}>
          <Card>
            <Statistic
              title="班级总数"
              value={classes.total}
              prefix={<TeamOutlined />}
              valueStyle={{ color: '#1890ff' }}
            />
          </Card>
        </Col>
        <Col span={6}>
          <Card>
            <Statistic
              title="当前页"
              value={classes.page}
              suffix={`/ ${Math.ceil(classes.total / classes.pageSize)}`}
              valueStyle={{ color: '#52c41a' }}
            />
          </Card>
        </Col>
        <Col span={6}>
          <Card>
            <Statistic
              title="学生总数"
              value={students.total}
              prefix={<UserOutlined />}
              valueStyle={{ color: '#fa8c16' }}
            />
          </Card>
        </Col>
        <Col span={6}>
          <Card>
            <Statistic
              title="API版本"
              value="V2"
              prefix={<ApiOutlined />}
              valueStyle={{ color: '#eb2f96' }}
            />
          </Card>
        </Col>
      </Row>

      {/* 班级信息补全提示 */}
      {incompleteClassesCount > 0 && (
        <Alert
          message="检测到未完善的班级信息"
          description={`有 ${incompleteClassesCount} 个班级需要补全班主任等信息，建议及时完善以确保系统正常运行。`}
          type="warning"
          showIcon
          action={
            <Button 
              size="small" 
              type="primary"
              onClick={() => setIsCompletionModalVisible(true)}
            >
              立即补全
            </Button>
          }
          style={{ marginBottom: '16px' }}
        />
      )}

      {/* 错误提示 */}
      {classes.error && (
        <Alert
          message="操作失败"
          description={classes.error}
          type="error"
          showIcon
          closable
          style={{ marginBottom: '16px' }}
        />
      )}

      {/* 搜索和筛选区域 */}
      <Card style={{ marginBottom: '16px' }}>
        <Row gutter={[16, 16]} align="middle">
          <Col xs={24} sm={12} md={8} lg={6}>
            <Input
              placeholder="搜索班级编码、名称"
              value={searchText}
              onChange={(e) => setSearchText(e.target.value)}
              onPressEnter={handleSearch}
              prefix={<SearchOutlined />}
              allowClear
            />
          </Col>
          
          <Col xs={12} sm={6} md={4} lg={3}>
            <Select
              placeholder="筛选年级"
              value={filterGrade}
              onChange={setFilterGrade}
              allowClear
              style={{ width: '100%' }}
            >
              <Option value="1">一年级</Option>
              <Option value="2">二年级</Option>
              <Option value="3">三年级</Option>
              <Option value="4">四年级</Option>
              <Option value="5">五年级</Option>
              <Option value="6">六年级</Option>
              <Option value="7">初一</Option>
              <Option value="8">初二</Option>
              <Option value="9">初三</Option>
              <Option value="10">高一</Option>
              <Option value="11">高二</Option>
              <Option value="12">高三</Option>
            </Select>
          </Col>
          
          <Col xs={12} sm={6} md={4} lg={4}>
            <Select
              placeholder="筛选学年"
              value={filterSchoolYear}
              onChange={setFilterSchoolYear}
              allowClear
              style={{ width: '100%' }}
            >
              <Option value="2023-2024">2023-2024学年</Option>
              <Option value="2024-2025">2024-2025学年</Option>
              <Option value="2025-2026">2025-2026学年</Option>
              <Option value="2026-2027">2026-2027学年</Option>
            </Select>
          </Col>
          
          <Col xs={24} sm={12} md={8} lg={6}>
            <Space wrap>
              <Button
                icon={<SearchOutlined />}
                onClick={handleSearch}
                type="primary"
              >
                搜索
              </Button>
              
              <Button
                icon={<ReloadOutlined />}
                onClick={() => {
                  setSearchText('')
                  setFilterGrade('')
                  setFilterSchoolYear('')
                  fetchClasses()
                }}
                loading={classes.loading}
              >
                重置
              </Button>
            </Space>
          </Col>
          
          <Col xs={24} sm={12} md={8} lg={5} style={{ textAlign: 'right' }}>
            <Space wrap>
              <Button
                type="primary"
                icon={<PlusOutlined />}
                onClick={handleCreate}
              >
                添加班级
              </Button>
              
              <Button
                icon={<DownloadOutlined />}
                onClick={handleExport}
              >
                导出数据
              </Button>
              
              <Button
                danger
                icon={<ClearOutlined />}
                onClick={handleClearAllClasses}
                disabled={classes.total === 0}
              >
                清空班级
              </Button>
            </Space>
          </Col>
        </Row>
      </Card>

      {/* 班级表格 */}
      <Card>
        <Table
          columns={columns}
          dataSource={classes.items}
          loading={classes.loading}
          rowKey="id"
          onChange={handleTableChange}
          pagination={{
            current: classes.page,
            pageSize: classes.pageSize,
            total: classes.total,
            showSizeChanger: true,
            showQuickJumper: true,
            showTotal: (total, range) => 
              `第 ${range[0]}-${range[1]} 条，共 ${total} 条记录`,
            pageSizeOptions: ['10', '20', '50', '100']
          }}
          scroll={{ x: 1400, y: 'calc(100vh - 400px)' }}
          size="middle"
          tableLayout="fixed"
        />
      </Card>

      {/* 创建/编辑班级模态框 */}
      <Modal
        title={modalType === 'create' ? '添加班级' : '编辑班级'}
        open={isModalVisible}
        onCancel={() => {
          setIsModalVisible(false)
          form.resetFields()
        }}
        footer={null}
        width={700}
      >
        <Form
          form={form}
          layout="vertical"
          onFinish={handleSubmit}
        >
          {/* 编码生成模式选择 */}
          {modalType === 'create' && (
            <Alert
              message="班级编码生成方式"
              description={
                <div style={{ marginTop: 8 }}>
                  <Switch
                    checked={autoGenerateCode}
                    onChange={setAutoGenerateCode}
                    checkedChildren="自动生成"
                    unCheckedChildren="手动输入"
                  />
                  <span style={{ marginLeft: 8, color: '#666' }}>
                    {autoGenerateCode ? '根据年级、校区、班级号自动生成编码' : '手动输入班级编码'}
                  </span>
                </div>
              }
              type="info"
              showIcon
              style={{ marginBottom: 16 }}
            />
          )}

          {/* 自动生成模式的表单 */}
          {modalType === 'create' && autoGenerateCode ? (
            <>
              <Row gutter={16}>
                <Col span={8}>
                  <Form.Item
                    name="grade"
                    label="年级"
                    rules={[{ required: true, message: '请选择年级' }]}
                  >
                    <Select placeholder="请选择年级">
                      <Option value="1">一年级</Option>
                      <Option value="2">二年级</Option>
                      <Option value="3">三年级</Option>
                      <Option value="4">四年级</Option>
                      <Option value="5">五年级</Option>
                      <Option value="6">六年级</Option>
                      <Option value="7">初一</Option>
                      <Option value="8">初二</Option>
                      <Option value="9">初三</Option>
                      <Option value="10">高一</Option>
                      <Option value="11">高二</Option>
                      <Option value="12">高三</Option>
                    </Select>
                  </Form.Item>
                </Col>
                
                <Col span={8}>
                  <Form.Item
                    name="schoolType"
                    label="校区类型"
                    rules={[{ required: true, message: '请选择校区类型' }]}
                  >
                    <Select placeholder="请选择校区">
                      <Option value="主校区">主校区</Option>
                      <Option value="分校区">分校区</Option>
                      <Option value="新校区">新校区</Option>
                    </Select>
                  </Form.Item>
                </Col>
                
                <Col span={8}>
                  <Form.Item
                    name="classNumber"
                    label="班级号"
                    rules={[
                      { required: true, message: '请输入班级号' },
                      { type: 'number', min: 1, max: 9, message: '班级号必须是1-9的数字' }
                    ]}
                  >
                    <InputNumber 
                      placeholder="1-9" 
                      min={1} 
                      max={9} 
                      style={{ width: '100%' }}
                    />
                  </Form.Item>
                </Col>
              </Row>
              
              <Row gutter={16}>
                <Col span={24}>
                  <Form.Item label="预览编码">
                    <Input
                      value={(() => {
                        const grade = form.getFieldValue('grade')
                        const schoolType = form.getFieldValue('schoolType')
                        const classNumber = form.getFieldValue('classNumber')
                        if (grade && schoolType && classNumber) {
                          const code = generateClassCode(grade, schoolType, classNumber)
                          return `${code} (${parseClassCode(code)})`
                        }
                        return '请先选择年级、校区和班级号'
                      })()}
                      disabled
                      style={{ color: '#1890ff', fontWeight: 'bold' }}
                    />
                  </Form.Item>
                </Col>
              </Row>
            </>
          ) : (
            /* 手动输入模式的表单 */
            <Row gutter={16}>
              <Col span={12}>
                <Form.Item
                  name="class_code"
                  label="班级编码"
                  rules={[
                    { required: true, message: '请输入班级编码' },
                    { pattern: /^\d{5}$/, message: '班级编码必须是5位数字' }
                  ]}
                >
                  <Input placeholder="如: 11011" />
                </Form.Item>
              </Col>
              
              <Col span={12}>
                <Form.Item
                  name="class_name"
                  label="班级名称"
                  rules={[
                    { required: true, message: '请输入班级名称' },
                    { max: 100, message: '班级名称最多100个字符' }
                  ]}
                >
                  <Input placeholder="如: 一年级主校区1班" />
                </Form.Item>
              </Col>
            </Row>
          )}

          {/* 基本信息区域 */}
          <div style={{ 
            background: '#fafafa', 
            padding: '16px', 
            borderRadius: '6px', 
            marginBottom: '16px',
            border: '1px solid #f0f0f0'
          }}>
            <h4 style={{ 
              margin: '0 0 16px 0', 
              color: '#1890ff',
              fontSize: '14px',
              fontWeight: 'bold'
            }}>
              📚 基本信息
            </h4>
            
            <Row gutter={16}>
              <Col span={12}>
                <Form.Item
                  name="grade"
                  label="年级"
                  rules={[{ required: true, message: '请选择年级' }]}
                >
                  <Select placeholder="请选择年级" disabled={modalType === 'create' && autoGenerateCode}>
                    <Option value="1">一年级</Option>
                    <Option value="2">二年级</Option>
                    <Option value="3">三年级</Option>
                    <Option value="4">四年级</Option>
                    <Option value="5">五年级</Option>
                    <Option value="6">六年级</Option>
                    <Option value="7">初一</Option>
                    <Option value="8">初二</Option>
                    <Option value="9">初三</Option>
                    <Option value="10">高一</Option>
                    <Option value="11">高二</Option>
                    <Option value="12">高三</Option>
                  </Select>
                </Form.Item>
              </Col>
              
              <Col span={12}>
                <Form.Item label="学年">
                  <Input 
                    value={getCurrentAcademicYear()} 
                    disabled 
                    style={{ 
                      backgroundColor: '#f5f5f5',
                      color: '#1890ff',
                      fontWeight: 'bold'
                    }}
                  />
                  <div style={{ fontSize: '12px', color: '#666', marginTop: '4px' }}>
                    学年由系统统一管理，如需修改请联系管理员
                  </div>
                </Form.Item>
              </Col>
            </Row>

            <Row gutter={16}>
              <Col span={12}>
                <Form.Item
                  name="status"
                  label="状态"
                  rules={[{ required: true, message: '请选择状态' }]}
                >
                  <Select placeholder="请选择状态">
                    <Option value="active">
                      <Badge status="success" text="正常" />
                    </Option>
                    <Option value="inactive">
                      <Badge status="default" text="停用" />
                    </Option>
                    <Option value="graduated">
                      <Badge status="processing" text="已毕业" />
                    </Option>
                  </Select>
                </Form.Item>
              </Col>
              
              <Col span={12}>
                <Form.Item
                  name="max_students"
                  label="最大学生数"
                >
                  <InputNumber 
                    placeholder="如: 50"
                    min={1}
                    max={100}
                    style={{ width: '100%' }}
                    addonAfter="人"
                  />
                </Form.Item>
              </Col>
            </Row>
          </div>

          {/* 师资配置区域 */}
          <div style={{ 
            background: '#f6ffed', 
            padding: '16px', 
            borderRadius: '6px', 
            marginBottom: '16px',
            border: '1px solid #b7eb8f'
          }}>
            <h4 style={{ 
              margin: '0 0 16px 0', 
              color: '#52c41a',
              fontSize: '14px',
              fontWeight: 'bold'
            }}>
              👨‍🏫 师资配置
            </h4>
            
            <Row gutter={16}>
              <Col span={8}>
                <Form.Item
                  name="class_teacher_name"
                  label="班主任"
                >
                  <Input 
                    placeholder="请输入班主任姓名" 
                    prefix={<UserOutlined style={{ color: '#1890ff' }} />}
                  />
                </Form.Item>
              </Col>
              
              <Col span={8}>
                <Form.Item
                  name="assistant_teacher_name"
                  label="副班主任"
                >
                  <Input 
                    placeholder="请输入副班主任姓名" 
                    prefix={<UserOutlined style={{ color: '#52c41a' }} />}
                  />
                </Form.Item>
              </Col>
              
              <Col span={8}>
                <Form.Item
                  name="sports_teacher_name"
                  label="体育教师"
                >
                  <Input 
                    placeholder="请输入体育教师姓名" 
                    prefix={<UserOutlined style={{ color: '#fa8c16' }} />}
                  />
                </Form.Item>
              </Col>
            </Row>
          </div>

          {/* 场地设施区域 */}
          <div style={{ 
            background: '#fff7e6', 
            padding: '16px', 
            borderRadius: '6px', 
            marginBottom: '16px',
            border: '1px solid #ffd591'
          }}>
            <h4 style={{ 
              margin: '0 0 16px 0', 
              color: '#fa8c16',
              fontSize: '14px',
              fontWeight: 'bold'
            }}>
              🏫 场地设施
            </h4>
            
            <Row gutter={16}>
              <Col span={24}>
                <Form.Item
                  name="classroom"
                  label="教室位置"
                >
                  <Input 
                    placeholder="如: 教学楼A101、实验楼B201" 
                    prefix={<BookOutlined style={{ color: '#fa8c16' }} />}
                    suffix={
                      <Tooltip title="请输入详细的教室位置信息，便于师生查找">
                        <InfoCircleOutlined style={{ color: 'rgba(0,0,0,.45)' }} />
                      </Tooltip>
                    }
                  />
                </Form.Item>
              </Col>
            </Row>
          </div>



          {/* 备注信息区域 */}
          <div style={{ 
            background: '#f0f5ff', 
            padding: '16px', 
            borderRadius: '6px', 
            marginBottom: '16px',
            border: '1px solid #adc6ff'
          }}>
            <h4 style={{ 
              margin: '0 0 16px 0', 
              color: '#1890ff',
              fontSize: '14px',
              fontWeight: 'bold'
            }}>
              📝 备注信息
            </h4>
            
            <Form.Item
              name="description"
              label="班级描述"
            >
              <TextArea 
                placeholder="请输入班级的特色、教学重点或其他重要信息"
                rows={3}
                showCount
                maxLength={500}
              />
            </Form.Item>
          </div>

          <Form.Item style={{ marginBottom: 0, textAlign: 'right' }}>
            <Space>
              <Button onClick={() => setIsModalVisible(false)}>
                取消
              </Button>
              <Button type="primary" htmlType="submit" loading={classes.loading}>
                {modalType === 'create' ? '创建' : '更新'}
              </Button>
            </Space>
          </Form.Item>
        </Form>
      </Modal>

      {/* 班级详情模态框 */}
      <Modal
        title="班级详情"
        open={isDetailModalVisible}
        onCancel={() => setIsDetailModalVisible(false)}
        footer={[
          <Button key="close" onClick={() => setIsDetailModalVisible(false)}>
            关闭
          </Button>
        ]}
        width={800}
      >
        {selectedClassDetail && (
          <Descriptions bordered column={2}>
            <Descriptions.Item label="班级编码">
              {selectedClassDetail.class_code}
            </Descriptions.Item>
            <Descriptions.Item label="班级名称">
              {selectedClassDetail.class_name}
            </Descriptions.Item>
            <Descriptions.Item label="年级">
              {selectedClassDetail.grade}年级
            </Descriptions.Item>
            <Descriptions.Item label="学年">
              {selectedClassDetail.academic_year}
            </Descriptions.Item>
            <Descriptions.Item label="班主任">
              {selectedClassDetail.class_teacher_name || '未分配'}
            </Descriptions.Item>
            <Descriptions.Item label="副班主任">
              {selectedClassDetail.assistant_teacher_name || '未分配'}
            </Descriptions.Item>
            <Descriptions.Item label="体育教师">
              {selectedClassDetail.sports_teacher_name || '未分配'}
            </Descriptions.Item>
            <Descriptions.Item label="教室">
              {selectedClassDetail.classroom || '未分配'}
            </Descriptions.Item>
            <Descriptions.Item label="学生人数">
              {selectedClassDetail.student_count || 0}人
            </Descriptions.Item>
            <Descriptions.Item label="最大学生数">
              {selectedClassDetail.max_student_count || '未设置'}
            </Descriptions.Item>
            <Descriptions.Item label="状态">
              <Badge 
                status={selectedClassDetail.status === 'active' ? 'success' : 'default'} 
                text={selectedClassDetail.status === 'active' ? '正常' : '停用'} 
              />
            </Descriptions.Item>
            <Descriptions.Item label="创建时间">
              {new Date(selectedClassDetail.created_at).toLocaleDateString()}
            </Descriptions.Item>
            <Descriptions.Item label="描述" span={2}>
              {selectedClassDetail.description || '无描述信息'}
            </Descriptions.Item>
          </Descriptions>
        )}
      </Modal>

      {/* 班级信息补全模态框 */}
      <ClassCompletionModalV2
        visible={isCompletionModalVisible}
        onClose={() => setIsCompletionModalVisible(false)}
        onComplete={handleClassCompletion}
      />
    </div>
  )
}

export default ClassesV2