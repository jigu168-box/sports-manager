import { useState, useEffect } from 'react'
import { Table, Button, Modal, Form, Input, Select, Space, Typography, message, Card, Row, Col, Tag, Alert, Tooltip } from 'antd'
import { EditOutlined, DeleteOutlined, PlusOutlined, SearchOutlined, ReloadOutlined, InfoCircleOutlined, UserOutlined, EyeOutlined } from '@ant-design/icons'
import { useSelector, useDispatch } from 'react-redux'
import { fetchClasses, createClass, clearError } from '../store/dataSlice'
import { api } from '../store/authSlice'
import ClassCompletionModal from '../components/ClassManagement/ClassCompletionModal'
import ClassStudentsModal from '../components/ClassManagement/ClassStudentsModal'
import ClassExport from '../components/ClassManagement/ClassExport'

const { Title } = Typography
const { Option } = Select

const Classes = () => {
  const [form] = Form.useForm()
  const [searchForm] = Form.useForm()
  const [isModalVisible, setIsModalVisible] = useState(false)
  const [editingId, setEditingId] = useState(null)
  const [searchParams, setSearchParams] = useState({})
  const [showCompletionModal, setShowCompletionModal] = useState(false)
  const [showStudentsModal, setShowStudentsModal] = useState(false)
  const [selectedClass, setSelectedClass] = useState(null)
  
  const dispatch = useDispatch()
  const { classes, loading, error } = useSelector(state => state.data)
  
  // 辅助函数：从班级编码解析表单数据
  const parseClassCodeToForm = (classCode) => {
    // 如果不是5位数字编码，返回默认值
    if (!classCode || !/^\d{5}$/.test(classCode)) {
      return { schoolType: '主校区', classNumber: 1 }
    }
    
    const schoolCode = classCode.substring(2, 4)
    const classNumber = parseInt(classCode.substring(4, 5))
    
    const schoolMap = {
      '01': '主校区',
      '02': '分校区', 
      '03': '新校区'
    }
    
    return {
      schoolType: schoolMap[schoolCode] || '主校区',
      classNumber: classNumber || 1
    }
  }
  
  // 辅助函数：生成班级编码
  const generateClassCode = (grade, schoolType, classNumber) => {
    // 年级映射
    const gradeMap = {
      '一年级': '11', '二年级': '12', '三年级': '13', 
      '四年级': '14', '五年级': '15', '六年级': '16'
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
  
  // 辅助函数：解析班级编码为友好格式
  const parseClassCode = (classCode) => {
    if (!classCode) {
      return '未知班级'
    }
    
    // 如果已经是文字格式，直接返回
    if (!/^\d{5}$/.test(classCode)) {
      return classCode
    }
    
    const gradeCode = classCode.substring(0, 2)
    const schoolCode = classCode.substring(2, 4)
    const classNumber = classCode.substring(4, 5)
    
    // 校区映射
    const schoolMap = {
      '01': '主校区',
      '02': '分校区',
      '03': '新校区'
    }
    
    const schoolName = schoolMap[schoolCode] || `校区${schoolCode}`
    return `${schoolName}${classNumber}班`
  }
  
  // 辅助函数：根据年级获取年级级别
  const getGradeLevel = (grade) => {
    const gradeMap = {
      '一年级': 1, '二年级': 2, '三年级': 3, '四年级': 4, '五年级': 5, '六年级': 6,
      '七年级': 7, '八年级': 8, '九年级': 9, '十年级': 10, '十一年级': 11, '十二年级': 12
    }
    return gradeMap[grade] || 1
  }
  
  // 辅助函数：获取当前学年
  const getCurrentAcademicYear = () => {
    const currentYear = new Date().getFullYear()
    return `${currentYear}-${currentYear + 1}`
  }
  
  // 计算需要补全信息的班级数量
  const incompleteClassesCount = classes.items?.filter(cls => 
    cls.coach === '待分配' || !cls.coach || cls.coach.trim() === ''
  ).length || 0
  
  // 初始化加载班级数据
  useEffect(() => {
    dispatch(fetchClasses())
  }, [dispatch])
  
  // 处理错误信息
  useEffect(() => {
    if (error) {
      message.error(error)
      dispatch(clearError())
    }
  }, [error, dispatch])
  
  // 搜索功能
  const handleSearch = () => {
    const values = searchForm.getFieldsValue()
    const params = {}
    
    // 过滤空值
    Object.keys(values).forEach(key => {
      if (values[key] !== undefined && values[key] !== null && values[key] !== '') {
        params[key] = values[key]
      }
    })
    
    setSearchParams(params)
    dispatch(fetchClasses(params))
  }
  
  // 重置搜索
  const handleReset = () => {
    searchForm.resetFields()
    setSearchParams({})
    dispatch(fetchClasses())
  }
  
  // 刷新数据
  const handleRefresh = () => {
    dispatch(fetchClasses(searchParams))
  }
  
  // 显示创建/编辑模态框
  const showModal = (record = null) => {
    if (record) {
      setEditingId(record.id)
      const formData = {
        ...record,
        ...parseClassCodeToForm(record.className)
      }
      form.setFieldsValue(formData)
    } else {
      setEditingId(null)
      form.resetFields()
    }
    setIsModalVisible(true)
  }
  
  // 关闭模态框
  const handleCancel = () => {
    setIsModalVisible(false)
    setEditingId(null)
    form.resetFields()
  }
  
  // 保存班级信息
  const handleOk = async () => {
    try {
      const values = await form.validateFields()
      
      if (editingId) {
        // 更新班级
        try {
          const response = await fetch(`/api/v1/classes/${editingId}`, {
            method: 'PUT',
            headers: {
              'Authorization': `Bearer ${localStorage.getItem('access_token')}`,
              'Content-Type': 'application/json'
            },
            body: JSON.stringify(values)
          })
          
          if (response.ok) {
            message.success('班级更新成功')
            setIsModalVisible(false)
            form.resetFields()
            handleRefresh()
          } else {
            const error = await response.json()
            message.error(error.detail || '更新失败')
          }
        } catch (error) {
          message.error('网络错误，请稍后重试')
        }
      } else {
        // 创建班级
        const classCode = generateClassCode(values.grade, values.schoolType, values.classNumber)
        
        const createData = {
          class_name: classCode,
          grade: values.grade,
          grade_level: getGradeLevel(values.grade),
          academic_year: getCurrentAcademicYear(),
          class_teacher_name: values.coach,
          assistant_teacher_name: values.physicalTeacher,
          max_student_count: values.maxStudentCount || 60
        }
        
        dispatch(createClass(createData))
          .unwrap()
          .then(() => {
            message.success('班级创建成功')
            setIsModalVisible(false)
            form.resetFields()
            handleRefresh()
          })
          .catch(error => {
            message.error(error || '创建失败')
          })
      }
    } catch (info) {
      console.log('表单验证失败:', info)
    }
  }
  
  // 删除班级
  const handleDelete = (id) => {
    Modal.confirm({
      title: '确认删除',
      content: '您确定要删除这个班级吗？删除班级可能会影响相关学生数据。',
      okText: '确认',
      okType: 'danger',
      cancelText: '取消',
      onOk: async () => {
        try {
          const response = await fetch(`/api/v1/classes/${id}`, {
            method: 'DELETE',
            headers: {
              'Authorization': `Bearer ${localStorage.getItem('access_token')}`
            }
          })
          
          if (response.ok) {
            message.success('班级删除成功')
            handleRefresh()
          } else {
            const error = await response.json()
            message.error(error.detail || '删除失败')
          }
        } catch (error) {
          message.error('网络错误，请稍后重试')
        }
      }
    })
  }
  
  // 清除全部班级
  const handleClearAllClasses = () => {
    Modal.confirm({
      title: '确认清除全部班级',
      content: '您确定要删除所有班级吗？此操作不可恢复，将会影响相关学生数据。',
      okText: '确认清除',
      okType: 'danger',
      cancelText: '取消',
      onOk: async () => {
        try {
          const response = await api.delete('/api/v1/classes/clear-all')
          
          if (response.data) {
            message.success(`成功清除了 ${response.data.deleted_count} 个班级`)
            handleRefresh()
          }
        } catch (error) {
          console.error('清除班级错误:', error)
          const errorMessage = error.response?.data?.detail || '清除失败'
          message.error(errorMessage)
        }
      }
    })
  }

  // 处理班级信息补全
  const handleClassCompletion = (completedCount) => {
    message.success(`成功补全了 ${completedCount} 个班级的信息`)
    handleRefresh()
  }

  // 刷新班级学生人数
  const handleRefreshStudentCount = async () => {
    try {
      const response = await api.post('/api/v1/classes/refresh-student-count')
      
      if (response.data) {
        message.success(response.data.message)
        handleRefresh()
      }
    } catch (error) {
      console.error('刷新学生人数错误:', error)
      const errorMessage = error.response?.data?.detail || '刷新学生人数失败'
      message.error(errorMessage)
    }
  }

  // 查看班级学生
  const handleViewStudents = (classInfo) => {
    setSelectedClass(classInfo)
    setShowStudentsModal(true)
  }

  // 关闭学生列表弹窗
  const handleCloseStudentsModal = () => {
    setShowStudentsModal(false)
    setSelectedClass(null)
  }
  
  // 表格列配置
  const columns = [
    {
      title: '年级',
      dataIndex: 'grade',
      key: 'grade',
      width: 120,
      render: (text) => <span style={{ fontWeight: 500, color: '#1890ff' }}>{text}</span>
    },
    {
      title: '班级名称',
      dataIndex: 'className',
      key: 'className',
      width: 150,
      render: (text) => <span style={{ fontWeight: 600 }}>{parseClassCode(text)}</span>
    },
    {
      title: '班主任',
      dataIndex: 'coach',
      key: 'coach',
      width: 120,
      render: (text) => <span style={{ color: '#52c41a' }}>{text}</span>
    },
    {
      title: '体育老师',
      dataIndex: 'physicalTeacher',
      key: 'physicalTeacher',
      width: 120,
      render: (text) => text || <span style={{ color: '#bfbfbf' }}>未设置</span>
    },
    {
      title: '学生人数',
      key: 'studentCount',
      width: 100,
      render: (_, record) => {
        const current = record.currentStudentCount || 0;
        const max = record.maxStudentCount || 60;
        return (
          <Tooltip title="点击查看学生名单">
            <Button 
              type="link" 
              style={{ 
                padding: 0, 
                color: current > 0 ? '#1890ff' : '#8c8c8c',
                fontWeight: current > 0 ? 500 : 'normal'
              }}
              onClick={() => handleViewStudents(record)}
            >
              {current}/{max}
            </Button>
          </Tooltip>
        );
      }
    },
    {
      title: '状态',
      dataIndex: 'status',
      key: 'status',
      width: 100,
      render: (status) => (
        <Tag className="status-tag" color={status === 'active' ? 'success' : 'default'}>
          {status === 'active' ? '正常' : '停用'}
        </Tag>
      )
    },
    {
      title: '创建时间',
      dataIndex: 'createdAt',
      key: 'createdAt',
      width: 150,
      render: (date) => date ? new Date(date).toLocaleDateString() : '-'
    },
    {
      title: '操作',
      key: 'action',
      width: 200,
      render: (_, record) => (
        <Space size="small">
          <Tooltip title="查看学生">
            <Button 
              type="link" 
              size="small"
              icon={<EyeOutlined />} 
              onClick={() => handleViewStudents(record)}
            >
              学生
            </Button>
          </Tooltip>
          <Button 
            type="link" 
            size="small"
            icon={<EditOutlined />} 
            onClick={() => showModal(record)}
          >
            编辑
          </Button>
          <Button 
            type="link" 
            size="small"
            danger 
            icon={<DeleteOutlined />} 
            onClick={() => handleDelete(record.id)}
          >
            删除
          </Button>
        </Space>
      )
    }
  ]
  
  return (
    <div className="page-container fade-in-up">
      <div className="page-header">
        <h1 className="page-title">班级管理</h1>
        <p className="page-description">管理班级信息和学生分组</p>
      </div>
      
      <div className="page-content">
        {/* 班级信息补全提示 */}
        {incompleteClassesCount > 0 && (
          <Alert
            message="检测到未完善的班级信息"
            description={`有 ${incompleteClassesCount} 个班级需要补全班主任等信息，建议及时完善以便更好地管理学生。`}
            type="warning"
            showIcon
            action={
              <Button 
                size="small" 
                type="primary" 
                onClick={() => setShowCompletionModal(true)}
              >
                立即补全
              </Button>
            }
            style={{ marginBottom: 16 }}
            closable
          />
        )}

        {/* 功能说明 */}
        <Alert
          message="班级管理功能说明"
          description={
            <div>
              <p>• <strong>学生导入</strong>：请前往"学生管理"页面使用智能导入功能，系统会自动创建班级</p>
              <p>• <strong>班级管理</strong>：在此页面可以编辑班级信息、查看学生名单、管理班级状态</p>
              <p>• <strong>学生人数</strong>：点击人数可查看详细学生名单，支持导出班级学生名单</p>
            </div>
          }
          type="info"
          showIcon
          style={{ marginBottom: 16 }}
          closable
        />
        
        {/* 搜索区域 */}
        <div className="search-container">
          <Form
            form={searchForm}
            layout="horizontal"
            className="enhanced-form"
          >
            <Row gutter={[16, 16]} align="middle">
              <Col>
                <Form.Item name="grade" label="年级" style={{ marginBottom: 0 }}>
                  <Select placeholder="年级" allowClear style={{ width: 120 }}>
                    <Option value="一年级">一年级</Option>
                    <Option value="二年级">二年级</Option>
                    <Option value="三年级">三年级</Option>
                    <Option value="四年级">四年级</Option>
                    <Option value="五年级">五年级</Option>
                    <Option value="六年级">六年级</Option>
                  </Select>
                </Form.Item>
              </Col>
              <Col>
                <Form.Item name="schoolType" label="校区" style={{ marginBottom: 0 }}>
                  <Select placeholder="校区类型" allowClear style={{ width: 120 }}>
                    <Option value="主校区">主校区</Option>
                    <Option value="分校区">分校区</Option>
                    <Option value="新校区">新校区</Option>
                  </Select>
                </Form.Item>
              </Col>
              <Col>
                <Form.Item name="coach" label="班主任" style={{ marginBottom: 0 }}>
                  <Input placeholder="班主任姓名" allowClear style={{ width: 150 }} />
                </Form.Item>
              </Col>
              <Col>
                <Form.Item name="status" label="状态" style={{ marginBottom: 0 }}>
                  <Select placeholder="状态" allowClear style={{ width: 100 }}>
                    <Option value="active">正常</Option>
                    <Option value="inactive">停用</Option>
                  </Select>
                </Form.Item>
              </Col>
              <Col>
                <Space>
                  <Button type="primary" icon={<SearchOutlined />} onClick={handleSearch}>
                    搜索
                  </Button>
                  <Button onClick={handleReset}>
                    重置
                  </Button>
                  <Button icon={<ReloadOutlined />} onClick={handleRefresh}>
                    刷新
                  </Button>
                </Space>
              </Col>
            </Row>
          </Form>
        </div>
        
        {/* 操作区域 */}
        <div className="action-buttons">
          <Space>
            <Button type="primary" icon={<PlusOutlined />} onClick={() => showModal()}>
              添加班级
            </Button>
            <ClassExport classes={classes.items} />
            <Button 
              icon={<UserOutlined />} 
              onClick={handleRefreshStudentCount}
            >
              刷新学生人数
            </Button>
            <Button 
              danger
              icon={<DeleteOutlined />} 
              onClick={handleClearAllClasses}
            >
              清除全部班级
            </Button>
            {incompleteClassesCount > 0 && (
              <Button 
                icon={<InfoCircleOutlined />} 
                onClick={() => setShowCompletionModal(true)}
              >
                补全班级信息 ({incompleteClassesCount})
              </Button>
            )}
          </Space>
          <div style={{ color: '#8c8c8c', fontSize: 14 }}>
            共 {classes.total} 个班级
            {incompleteClassesCount > 0 && (
              <span style={{ color: '#faad14', marginLeft: 8 }}>
                · {incompleteClassesCount} 个待完善
              </span>
            )}
          </div>
        </div>
        
        {/* 班级列表 */}
        <div className="enhanced-table" style={{ overflow: 'hidden' }}>
          <Table
            columns={columns}
            dataSource={classes.items}
            rowKey="id"
            loading={classes.loading || loading}
            pagination={{
              current: classes.page,
              pageSize: classes.pageSize,
              total: classes.total,
              showSizeChanger: true,
              showQuickJumper: true,
              showTotal: (total) => `共 ${total} 条记录`,
              onChange: (page, pageSize) => {
                dispatch(fetchClasses({ ...searchParams, page, page_size: pageSize }))
              }
            }}
            scroll={{ x: 1000 }}
            style={{ 
              maxHeight: 'calc(100vh - 400px)',
              overflow: 'auto'
            }}
          />
        </div>
      </div>
      
      {/* 创建/编辑模态框 */}
      <Modal
        title={editingId ? "编辑班级" : "添加班级"}
        open={isModalVisible}
        onOk={handleOk}
        onCancel={handleCancel}
        width={600}
        confirmLoading={loading}
        className="enhanced-modal"
      >
        <Form
          form={form}
          layout="vertical"
          className="enhanced-form"
        >
          <Row gutter={16}>
            <Col span={12}>
              <Form.Item
                name="grade"
                label="年级"
                rules={[{ required: true, message: '请选择年级!' }]}
              >
                <Select placeholder="请选择年级">
                  <Option value="一年级">一年级</Option>
                  <Option value="二年级">二年级</Option>
                  <Option value="三年级">三年级</Option>
                  <Option value="四年级">四年级</Option>
                  <Option value="五年级">五年级</Option>
                  <Option value="六年级">六年级</Option>
                </Select>
              </Form.Item>
            </Col>
            <Col span={12}>
              <Form.Item
                name="schoolType"
                label="校区类型"
                rules={[{ required: true, message: '请选择校区类型!' }]}
                initialValue="主校区"
              >
                <Select placeholder="请选择校区类型">
                  <Option value="主校区">主校区</Option>
                  <Option value="分校区">分校区</Option>
                  <Option value="新校区">新校区</Option>
                </Select>
              </Form.Item>
            </Col>
            <Col span={12}>
              <Form.Item
                name="classNumber"
                label="班级号"
                rules={[{ required: true, message: '请输入班级号!' }]}
              >
                <Input type="number" min={1} max={99} placeholder="请输入班级号(如: 1, 2, 3)" />
              </Form.Item>
            </Col>
          </Row>
          
          <Row gutter={16}>
            <Col span={12}>
              <Form.Item
                name="coach"
                label="班主任"
                rules={[{ required: true, message: '请输入班主任姓名!' }]}
              >
                <Input placeholder="请输入班主任姓名" />
              </Form.Item>
            </Col>
            <Col span={12}>
              <Form.Item
                name="physicalTeacher"
                label="体育老师"
              >
                <Input placeholder="请输入体育老师姓名" />
              </Form.Item>
            </Col>
          </Row>
          
          <Row gutter={16}>
            <Col span={12}>
              <Form.Item
                name="maxStudentCount"
                label="最大学生数"
                initialValue={60}
                rules={[{ required: true, message: '请输入最大学生数!' }]}
              >
                <Input type="number" min={1} max={100} placeholder="请输入最大学生数" />
              </Form.Item>
            </Col>
            <Col span={12}>
              <Form.Item
                name="status"
                label="状态"
                initialValue="active"
              >
                <Select placeholder="请选择状态">
                  <Option value="active">正常</Option>
                  <Option value="inactive">停用</Option>
                </Select>
              </Form.Item>
            </Col>
          </Row>
          
          <Form.Item
            name="description"
            label="班级描述"
          >
            <Input.TextArea placeholder="请输入班级描述" rows={3} />
          </Form.Item>
        </Form>
      </Modal>
      
      {/* 班级信息补全模态框 */}
      <ClassCompletionModal
        visible={showCompletionModal}
        onClose={() => setShowCompletionModal(false)}
        onComplete={handleClassCompletion}
      />

      {/* 班级学生查看模态框 */}
      <ClassStudentsModal
        visible={showStudentsModal}
        onClose={handleCloseStudentsModal}
        classInfo={selectedClass}
      />
    </div>
  )
}

export default Classes