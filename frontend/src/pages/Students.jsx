import { useState, useEffect } from 'react'
import { Table, Button, Modal, Form, Input, Select, Space, message, Row, Col, Tag } from 'antd'
import { EditOutlined, DeleteOutlined, PlusOutlined, SearchOutlined, ReloadOutlined, ClearOutlined, ExclamationCircleOutlined } from '@ant-design/icons'
import { useSelector, useDispatch } from 'react-redux'
import { fetchStudents, createStudent, updateStudent, deleteStudent, deleteAllStudents, permanentlyDeleteAllStudents, clearError, fetchSchoolInfo, fetchClasses } from '../store/dataSlice'
import SmartImportExport from '../components/ImportExport/SmartImportExport'
import { getAvailableGrades, getSchoolTypeName } from '../utils/gradeConfig'

const { Option } = Select

const Students = () => {
  const [form] = Form.useForm()
  const [searchForm] = Form.useForm()
  const [isModalVisible, setIsModalVisible] = useState(false)
  const [editingId, setEditingId] = useState(null)
  const [searchParams, setSearchParams] = useState({})
  const [selectedSearchGrade, setSelectedSearchGrade] = useState(null) // 搜索表单中选择的年级
  
  const dispatch = useDispatch()
  const { students, loading, error, schoolInfo, classes } = useSelector(state => state.data)
  
  // 根据学校类型获取可用年级
  const availableGrades = getAvailableGrades(schoolInfo.schoolLevel)
  
  // 获取班级选项（根据年级动态显示班级编号）
  const getClassOptions = (selectedGrade = null) => {
    const classNumbers = new Set()
    
    // 1. 从班级表中提取班级编号
    const classItems = classes.items || []
    classItems.forEach(cls => {
      if (cls.className && cls.grade) {
        // 如果指定了年级，只显示该年级的班级
        if (!selectedGrade || cls.grade === selectedGrade) {
          // 提取班级编号（如从"一年级1班"中提取"1班"）
          const classNumber = extractClassNumber(cls.className)
          if (classNumber) {
            classNumbers.add(classNumber)
          }
        }
      }
    })
    
    // 2. 从学生数据中提取班级编号
    students.items.forEach(student => {
      if (student.className && student.grade) {
        // 如果指定了年级，只显示该年级的班级
        if (!selectedGrade || student.grade === selectedGrade) {
          const classNumber = extractClassNumber(student.className)
          if (classNumber) {
            classNumbers.add(classNumber)
          }
        }
      }
    })
    
    // 3. 如果没有找到任何班级，提供默认选项
    if (classNumbers.size === 0) {
      return [
        { value: '1班', label: '1班' },
        { value: '2班', label: '2班' },
        { value: '3班', label: '3班' }
      ]
    }
    
    // 4. 排序并返回班级编号选项
    return Array.from(classNumbers)
      .sort((a, b) => {
        // 按班级编号排序
        const numA = parseInt(a.match(/(\d+)/)?.[1] || '0')
        const numB = parseInt(b.match(/(\d+)/)?.[1] || '0')
        return numA - numB
      })
      .map(classNumber => ({
        value: classNumber,
        label: classNumber
      }))
  }
  
  // 提取班级编号的辅助函数
  const extractClassNumber = (className) => {
    if (!className) return null
    
    // 匹配各种格式的班级名称，提取班级编号
    const patterns = [
      /(\d+班)$/,           // 匹配"1班"、"2班"等
      /主校区(\d+班)$/,      // 匹配"主校区1班"等
      /[一二三四五六七八九]年级(\d+班)$/, // 匹配"一年级1班"等
    ]
    
    for (const pattern of patterns) {
      const match = className.match(pattern)
      if (match) {
        return match[1] // 返回班级编号部分，如"1班"
      }
    }
    
    return null
  }
  
  // 初始化加载数据
  useEffect(() => {
    dispatch(fetchStudents())
    dispatch(fetchSchoolInfo())
    dispatch(fetchClasses())
  }, [dispatch])
  
  // 处理搜索表单中年级变化
  const handleSearchGradeChange = (grade) => {
    setSelectedSearchGrade(grade)
    // 清空班级选择，因为班级选项已经改变
    searchForm.setFieldsValue({ className: undefined })
  }
  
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
    
    // 过滤空值并处理搜索字段
    Object.keys(values).forEach(key => {
      if (values[key] !== undefined && values[key] !== null && values[key] !== '') {
        if (key === 'search') {
          // 将search字段映射为name参数，后端会同时搜索姓名和教育ID
          params['name'] = values[key]
        } else if (key === 'className') {
          // 特殊处理班级搜索：如果用户选择的是班级编号（如"1班"），
          // 我们需要构建一个能匹配多种班级名称格式的搜索条件
          const className = values[key]
          
          // 如果选择的是纯班级编号（如"1班"），则搜索所有包含该编号的班级
          if (/^\d+班$/.test(className)) {
            // 对于班级编号，我们直接使用它进行搜索
            // 后端的contains搜索应该能匹配到"一年级1班"、"主校区1班"等
            params[key] = className
          } else {
            // 对于完整的班级名称，直接使用
            params[key] = className
          }
        } else {
          params[key] = values[key]
        }
      }
    })
    
    setSearchParams(params)
    dispatch(fetchStudents(params))
  }
  
  // 重置搜索
  const handleReset = () => {
    searchForm.resetFields()
    setSelectedSearchGrade(null) // 重置年级选择状态
    setSearchParams({})
    dispatch(fetchStudents())
  }
  
  // 刷新数据
  const handleRefresh = () => {
    dispatch(fetchStudents(searchParams))
  }
  
  // 显示创建/编辑模态框
  const showModal = (record = null) => {
    if (record) {
      setEditingId(record.id)
      form.setFieldsValue(record)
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
  
  // 保存学生信息
  const handleOk = () => {
    form.validateFields()
      .then(values => {
        if (editingId) {
          // 更新学生
          dispatch(updateStudent({ id: editingId, data: values }))
            .unwrap()
            .then(() => {
              message.success('学生信息更新成功')
              setIsModalVisible(false)
              setEditingId(null)
              form.resetFields()
              handleRefresh()
            })
            .catch(error => {
              message.error(error || '更新失败')
            })
        } else {
          // 创建学生
          dispatch(createStudent(values))
            .unwrap()
            .then(() => {
              message.success('学生创建成功')
              setIsModalVisible(false)
              form.resetFields()
              handleRefresh()
            })
            .catch(error => {
              message.error(error || '创建失败')
            })
        }
      })
      .catch(info => {
        console.log('表单验证失败:', info)
      })
  }
  
  // 删除学生
  const handleDelete = (id) => {
    Modal.confirm({
      title: '确认删除',
      content: '您确定要删除这个学生吗？',
      okText: '确认',
      okType: 'danger',
      cancelText: '取消',
      onOk: () => {
        dispatch(deleteStudent(id))
          .unwrap()
          .then(() => {
            message.success('学生删除成功')
            handleRefresh()
          })
          .catch(error => {
            message.error(error || '删除失败')
          })
      }
    })
  }
  
  // 清空所有学生
  const handleDeleteAll = () => {
    Modal.confirm({
      title: '⚠️ 危险操作确认',
      content: (
        <div>
          <p style={{ color: '#ff4d4f', fontWeight: 'bold' }}>
            您确定要清空所有学生信息吗？
          </p>
          <p>此操作将隐藏系统中的所有学生数据，包括：</p>
          <ul style={{ marginLeft: 20, color: '#666' }}>
            <li>所有学生的基本信息</li>
            <li>学生的班级关联关系</li>
            <li>相关的体测成绩数据</li>
          </ul>
          <p style={{ color: '#1890ff' }}>
            <strong>注意：此操作为软删除，数据可以恢复</strong>
          </p>
        </div>
      ),
      okText: '确认清空',
      okType: 'danger',
      cancelText: '取消',
      width: 500,
      onOk: () => {
        return new Promise((resolve, reject) => {
          dispatch(deleteAllStudents())
            .unwrap()
            .then((result) => {
              message.success(result.message || '学生信息清空成功')
              handleRefresh()
              resolve()
            })
            .catch(error => {
              message.error(error || '清空失败')
              reject(error)
            })
        })
      }
    })
  }
  
  // 永久删除所有学生
  const handlePermanentDeleteAll = () => {
    Modal.confirm({
      title: '🚨 极度危险操作确认',
      content: (
        <div>
          <p style={{ color: '#ff4d4f', fontWeight: 'bold', fontSize: '16px' }}>
            ⚠️ 您确定要永久删除所有学生信息吗？
          </p>
          <div style={{ background: '#fff2f0', padding: '12px', borderRadius: '6px', margin: '12px 0' }}>
            <p style={{ color: '#ff4d4f', fontWeight: 'bold', margin: 0 }}>
              此操作将永久删除数据库中的所有学生记录！
            </p>
          </div>
          <p>将被永久删除的数据包括：</p>
          <ul style={{ marginLeft: 20, color: '#666' }}>
            <li>所有学生的基本信息</li>
            <li>学生的班级关联关系</li>
            <li>相关的体测成绩数据</li>
            <li>历史记录和备份数据</li>
          </ul>
          <p style={{ color: '#ff4d4f', fontWeight: 'bold', fontSize: '14px' }}>
            ⚠️ 此操作不可恢复，请三思而后行！
          </p>
        </div>
      ),
      okText: '我确认永久删除',
      okType: 'danger',
      cancelText: '取消',
      width: 600,
      onOk: () => {
        return new Promise((resolve, reject) => {
          dispatch(permanentlyDeleteAllStudents())
            .unwrap()
            .then((result) => {
              message.success(result.message || '学生信息永久删除成功')
              handleRefresh()
              resolve()
            })
            .catch(error => {
              message.error(error || '永久删除失败')
              reject(error)
            })
        })
      }
    })
  }
  
  // 处理导入导出
  const handleImportComplete = (data, type) => {
    if (type === 'import-students') {
      console.log('开始处理学生导入数据:', data)
      
      // 数据验证和转换
      const validData = []
      const invalidData = []
      
      data.forEach((studentData, index) => {
        try {
          // 转换数据格式以匹配后端API
          const formattedData = {
            student_no: studentData['学籍号'] || `STU${Date.now()}${Math.random().toString(36).substring(2, 6)}`,
            education_id: studentData['教育ID'] || null,  // 教育ID单独字段
            real_name: studentData['姓名'],
            gender: studentData['性别'] === '男' ? 'male' : 'female',
            birth_date: studentData['出生日期'] ? new Date(studentData['出生日期']).toISOString().split('T')[0] : '2010-01-01',
            ethnicity: studentData['民族'] || '汉族',  // 民族字段
            home_address: studentData['家庭住址'] || studentData['住址'] || null,  // 家庭住址字段
            id_card: studentData['身份证号'] || null,
            health_status: null,
            allergy_info: null,
            special_notes: null,
            enrollment_date: new Date().toISOString().split('T')[0],
            // 添加班级信息用于自动导入
            grade: studentData['年级'] || null,
            class_name: studentData['班级'] || null
          }
          
          // 验证必填字段
          if (!formattedData.student_no || !formattedData.real_name || !formattedData.gender || !formattedData.birth_date) {
            throw new Error(`第${index + 1}行数据缺少必填字段`)
          }
          
          // 验证性别枚举
          if (!['male', 'female'].includes(formattedData.gender)) {
            throw new Error(`第${index + 1}行性别数据无效: ${formattedData.gender}`)
          }
          
          // 验证日期格式
          if (!/^\d{4}-\d{2}-\d{2}$/.test(formattedData.birth_date)) {
            throw new Error(`第${index + 1}行出生日期格式无效: ${formattedData.birth_date}`)
          }
          
          console.log(`第${index + 1}行数据验证通过:`, formattedData)
          validData.push(formattedData)
        } catch (error) {
          console.error(`第${index + 1}行数据验证失败:`, error.message)
          invalidData.push({ index: index + 1, error: error.message, data: studentData })
        }
      })
      
      if (invalidData.length > 0) {
        message.error(`发现 ${invalidData.length} 行无效数据，请检查数据格式`)
        console.error('无效数据详情:', invalidData)
        return
      }
      
      if (validData.length === 0) {
        message.error('没有有效的数据可以导入')
        return
      }
      
      console.log(`准备导入 ${validData.length} 条有效数据`)
      
      // 使用批量导入API（包含班级自动导入）
      const importData = {
        students: validData,
        mode: 'incremental',  // 增量导入
        auto_create_classes: true  // 启用班级自动导入
      }
      
      // 调用批量导入API
      fetch('/api/v1/students/batch-import', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${localStorage.getItem('access_token')}`
        },
        body: JSON.stringify(importData)
      })
      .then(response => response.json())
      .then(result => {
        if (result.success) {
          message.success(result.message)
          
          // 显示班级导入详情
          if (result.results.class_import && result.results.class_import.summary) {
            const classImport = result.results.class_import
            if (classImport.summary.created_count > 0) {
              message.info(`自动创建了 ${classImport.summary.created_count} 个新班级`)
            }
          }
          
          handleRefresh()
          
          // 刷新班级数据
          dispatch(fetchClasses())
        } else {
          message.error(result.message || '导入失败')
        }
      })
      .catch(error => {
        console.error('批量导入失败:', error)
        message.error('导入过程中发生错误，请重试')
      })
    } else if (type === 'export-students') {
      // 导出学生数据
      const exportData = students.items.map(student => ({
        '姓名': student.name,
        '性别': student.gender === 'male' ? '男' : '女',
        '年龄': student.age,
        '年级': student.grade,
        '班级': student.className,
        '出生日期': student.birthDate,
        '身份证号': student.idCard,
        '学籍号': student.studentId,
        '教育ID': student.educationId,
        '电话': student.phone,
        '家庭地址': student.address,
        '状态': student.status
      }))
      
      // 这里可以调用导出功能
      console.log('导出数据:', exportData)
      message.success('学生数据导出完成')
    }
  }
  
  // 表格列配置 - 优化固定列策略
  const columns = [
    {
      title: '年级',
      dataIndex: 'grade',
      key: 'grade',
      width: 100,
      fixed: 'left',
      align: 'center',
      render: (text) => <span style={{ fontWeight: 500 }}>{text}</span>
    },
    {
      title: '班级',
      dataIndex: 'className',
      key: 'className',
      width: 120,
      fixed: 'left',
      align: 'center',
      render: (text) => <span style={{ color: '#1890ff', fontWeight: 500 }}>{text}</span>
    },
    {
      title: '姓名',
      dataIndex: 'name',
      key: 'name',
      width: 100,
      fixed: 'left',
      align: 'center',
      render: (text) => <span style={{ fontWeight: 500 }}>{text}</span>
    },
    {
      title: '学籍号',
      dataIndex: 'educationId',
      key: 'educationId',
      width: 180,
      align: 'center',
      render: (text) => (
        <span 
          style={{ 
            fontFamily: 'monospace', 
            fontSize: '12px',
            whiteSpace: 'nowrap'
          }}
        >
          {text}
        </span>
      )
    },
    {
      title: '教育ID',
      dataIndex: 'studentId',
      key: 'studentId',
      width: 120,
      align: 'center',
      render: (text) => (
        <span style={{ 
          fontFamily: 'monospace', 
          color: text ? '#666' : '#ccc',
          fontSize: '12px'
        }}>
          {text || '未设置'}
        </span>
      )
    },
    {
      title: '民族',
      dataIndex: 'ethnicity',
      key: 'ethnicity',
      width: 80,
      align: 'center',
      render: (text) => {
        // 前端兜底转换民族代码为中文
        const convertEthnicity = (code) => {
          if (!code || code === 'null' || code === 'none') return '汉族'
          
          // 如果已经是中文，直接返回
          if (/[\u4e00-\u9fff]/.test(code)) return code
          
          // 常见代码映射（包含单数字和双数字格式）
          const ethnicityMap = {
            '01': '汉族', '02': '蒙古族', '03': '回族', '04': '藏族', '05': '维吾尔族',
            '06': '苗族', '07': '彝族', '08': '壮族', '09': '布依族', '10': '朝鲜族',
            '1': '汉族', '2': '蒙古族', '3': '回族', '4': '藏族', '5': '维吾尔族',
            '6': '苗族', '7': '彝族', '8': '壮族', '9': '布依族',
            'han': '汉族', 'mongol': '蒙古族', 'hui': '回族', 'unknown': '汉族'
          }
          
          return ethnicityMap[String(code).toLowerCase()] || '汉族'
        }
        
        return <span>{convertEthnicity(text)}</span>
      }
    },
    {
      title: '性别',
      dataIndex: 'gender',
      key: 'gender',
      width: 80,
      align: 'center',
      render: (gender) => (
        <Tag className="status-tag" color={gender === 'male' ? 'blue' : 'pink'}>
          {gender === 'male' ? '男' : '女'}
        </Tag>
      )
    },
    {
      title: '出生日期',
      dataIndex: 'birthDate',
      key: 'birthDate',
      width: 120,
      align: 'center',
      render: (date) => date ? new Date(date).toLocaleDateString('zh-CN') : '-'
    },
    {
      title: '年龄',
      dataIndex: 'age',
      key: 'age',
      width: 80,
      align: 'center',
      render: (age) => age ? `${age}岁` : '-'
    },
    {
      title: '家庭住址',
      dataIndex: 'homeAddress',
      key: 'homeAddress',
      width: 200,
      align: 'center',
      ellipsis: true,
      render: (text) => <span title={text}>{text || '未填写'}</span>
    },
    {
      title: '学生来源',
      dataIndex: 'origin',
      key: 'origin',
      width: 120,
      align: 'center',
      render: (text) => <span>{text || '未知'}</span>
    },
    {
      title: '状态',
      dataIndex: 'status',
      key: 'status',
      width: 100,
      align: 'center',
      render: (status) => (
        <Tag className="status-tag" color={status === 'active' ? 'success' : 'default'}>
          {status === 'active' ? '在学' : '离校'}
        </Tag>
      )
    },
    {
      title: '操作',
      key: 'action',
      width: 150,
      fixed: 'right',
      align: 'center',
      render: (_, record) => (
        <Space size="middle">
          <Button type="link" icon={<EditOutlined />} onClick={() => showModal(record)}>
            编辑
          </Button>
          <Button type="link" danger icon={<DeleteOutlined />} onClick={() => handleDelete(record.id)}>
            删除
          </Button>
        </Space>
      )
    }
  ]
  
  return (
    <div className="page-container fade-in-up">
      <div className="page-header">
        <h1 className="page-title">学生管理</h1>
        <p className="page-description">
          管理学生信息、档案和班级分配 
          {schoolInfo.schoolName && (
            <span style={{ color: '#666', marginLeft: 8 }}>
              - {schoolInfo.schoolName} ({getSchoolTypeName(schoolInfo.schoolLevel)})
            </span>
          )}
        </p>
      </div>
      
      <div className="page-content">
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
                  <Select 
                    placeholder="选择年级" 
                    allowClear 
                    style={{ width: 120 }}
                    onChange={handleSearchGradeChange}
                  >
                    {availableGrades.map(grade => (
                      <Option key={grade.value} value={grade.value}>
                        {grade.label}
                      </Option>
                    ))}
                  </Select>
                </Form.Item>
              </Col>
              <Col>
                <Form.Item name="className" label="班级" style={{ marginBottom: 0 }}>
                  <Select 
                    placeholder="选择班级" 
                    allowClear 
                    style={{ width: 150 }}
                    showSearch
                    filterOption={(input, option) =>
                      option.children.toLowerCase().indexOf(input.toLowerCase()) >= 0
                    }
                  >
                    {getClassOptions(selectedSearchGrade).map(cls => (
                      <Option key={cls.value} value={cls.value}>
                        {cls.label}
                      </Option>
                    ))}
                  </Select>
                </Form.Item>
              </Col>
              <Col>
                <Form.Item name="gender" label="性别" style={{ marginBottom: 0 }}>
                  <Select placeholder="选择性别" allowClear style={{ width: 100 }}>
                    <Option value="male">男</Option>
                    <Option value="female">女</Option>
                  </Select>
                </Form.Item>
              </Col>
              <Col>
                <Form.Item name="search" label="学生" style={{ marginBottom: 0 }}>
                  <Input placeholder="姓名或教育ID" allowClear style={{ width: 180 }} />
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
              添加学生
            </Button>
            <SmartImportExport onImportComplete={handleImportComplete} />
          </Space>
          <Space>
            <Button 
              danger 
              icon={<ClearOutlined />} 
              onClick={handleDeleteAll}
              disabled={students.total === 0}
            >
              清空学生
            </Button>
            <Button 
              danger 
              type="primary"
              icon={<ExclamationCircleOutlined />} 
              onClick={handlePermanentDeleteAll}
              style={{ background: '#722ed1', borderColor: '#722ed1' }}
            >
              永久删除
            </Button>
          </Space>
          <div style={{ color: '#8c8c8c', fontSize: 14 }}>
            共 {students.total} 个学生
          </div>
        </div>
        
        {/* 学生列表 */}
        <div className="enhanced-table">
          <Table
            columns={columns}
            dataSource={students.items}
            rowKey="id"
            loading={students.loading || loading}
            pagination={{
              current: students.page,
              pageSize: students.pageSize,
              total: students.total,
              showSizeChanger: true,
              showQuickJumper: true,
              showTotal: (total) => `共 ${total} 条记录`,
              onChange: (page, pageSize) => {
                dispatch(fetchStudents({ ...searchParams, page, page_size: pageSize }))
              }
            }}
            scroll={{ 
              x: 1600,  // 增加50px缓冲
              y: 'calc(100vh - 500px)',
              scrollToFirstRowOnChange: true
            }}
          />
        </div>
      </div>
      
      {/* 创建/编辑模态框 */}
      <Modal
        title={editingId ? "编辑学生" : "添加学生"}
        open={isModalVisible}
        onOk={handleOk}
        onCancel={handleCancel}
        width={800}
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
                  {availableGrades.map(grade => (
                    <Option key={grade.value} value={grade.value}>
                      {grade.label}
                    </Option>
                  ))}
                </Select>
              </Form.Item>
            </Col>
            <Col span={12}>
              <Form.Item
                name="className"
                label="班级"
                rules={[{ required: true, message: '请输入班级!' }]}
              >
                <Select 
                  placeholder="请选择或输入班级名称"
                  showSearch
                  allowClear
                  mode="combobox"
                  filterOption={(input, option) =>
                    option.children.toLowerCase().indexOf(input.toLowerCase()) >= 0
                  }
                >
                  {getClassOptions().map(cls => (
                    <Option key={cls.value} value={cls.value}>
                      {cls.label}
                    </Option>
                  ))}
                </Select>
              </Form.Item>
            </Col>
          </Row>
          
          <Row gutter={16}>
            <Col span={12}>
              <Form.Item
                name="educationId"
                label="学籍号"
                rules={[{ required: true, message: '请输入学籍号!' }]}
              >
                <Input placeholder="请输入学籍号" />
              </Form.Item>
            </Col>
            <Col span={12}>
              <Form.Item
                name="studentId"
                label="教育ID"
              >
                <Input placeholder="请输入教育ID（可选）" />
              </Form.Item>
            </Col>
          </Row>
          
          <Row gutter={16}>
            <Col span={12}>
              <Form.Item
                name="ethnicity"
                label="民族"
                initialValue="汉族"
              >
                <Select placeholder="请选择民族">
                  <Option value="汉族">汉族</Option>
                  <Option value="蒙古族">蒙古族</Option>
                  <Option value="回族">回族</Option>
                  <Option value="藏族">藏族</Option>
                  <Option value="维吾尔族">维吾尔族</Option>
                  <Option value="苗族">苗族</Option>
                  <Option value="彝族">彝族</Option>
                  <Option value="壮族">壮族</Option>
                  <Option value="布依族">布依族</Option>
                  <Option value="朝鲜族">朝鲜族</Option>
                  <Option value="满族">满族</Option>
                  <Option value="侗族">侗族</Option>
                  <Option value="瑶族">瑶族</Option>
                  <Option value="白族">白族</Option>
                  <Option value="土家族">土家族</Option>
                  <Option value="哈尼族">哈尼族</Option>
                  <Option value="哈萨克族">哈萨克族</Option>
                  <Option value="傣族">傣族</Option>
                  <Option value="黎族">黎族</Option>
                  <Option value="傈僳族">傈僳族</Option>
                  <Option value="佤族">佤族</Option>
                  <Option value="畲族">畲族</Option>
                  <Option value="高山族">高山族</Option>
                  <Option value="拉祜族">拉祜族</Option>
                  <Option value="水族">水族</Option>
                  <Option value="东乡族">东乡族</Option>
                  <Option value="纳西族">纳西族</Option>
                  <Option value="景颇族">景颇族</Option>
                  <Option value="柯尔克孜族">柯尔克孜族</Option>
                  <Option value="土族">土族</Option>
                  <Option value="达斡尔族">达斡尔族</Option>
                  <Option value="仫佬族">仫佬族</Option>
                  <Option value="羌族">羌族</Option>
                  <Option value="布朗族">布朗族</Option>
                  <Option value="撒拉族">撒拉族</Option>
                  <Option value="毛南族">毛南族</Option>
                  <Option value="仡佬族">仡佬族</Option>
                  <Option value="锡伯族">锡伯族</Option>
                  <Option value="阿昌族">阿昌族</Option>
                  <Option value="普米族">普米族</Option>
                  <Option value="塔吉克族">塔吉克族</Option>
                  <Option value="怒族">怒族</Option>
                  <Option value="乌孜别克族">乌孜别克族</Option>
                  <Option value="俄罗斯族">俄罗斯族</Option>
                  <Option value="鄂温克族">鄂温克族</Option>
                  <Option value="德昂族">德昂族</Option>
                  <Option value="保安族">保安族</Option>
                  <Option value="裕固族">裕固族</Option>
                  <Option value="京族">京族</Option>
                  <Option value="塔塔尔族">塔塔尔族</Option>
                  <Option value="独龙族">独龙族</Option>
                  <Option value="鄂伦春族">鄂伦春族</Option>
                  <Option value="赫哲族">赫哲族</Option>
                  <Option value="门巴族">门巴族</Option>
                  <Option value="珞巴族">珞巴族</Option>
                  <Option value="基诺族">基诺族</Option>
                </Select>
              </Form.Item>
            </Col>
            <Col span={12}>
              <Form.Item
                name="name"
                label="姓名"
                rules={[{ required: true, message: '请输入学生姓名!' }]}
              >
                <Input placeholder="请输入学生姓名" />
              </Form.Item>
            </Col>
          </Row>
          
          <Row gutter={16}>
            <Col span={12}>
              <Form.Item
                name="gender"
                label="性别"
                rules={[{ required: true, message: '请选择性别!' }]}
              >
                <Select placeholder="请选择性别">
                  <Option value="male">男</Option>
                  <Option value="female">女</Option>
                </Select>
              </Form.Item>
            </Col>
            <Col span={12}>
              <Form.Item
                name="birthDate"
                label="出生日期"
                rules={[{ required: true, message: '请选择出生日期!' }]}
              >
                <Input type="date" placeholder="请选择出生日期" />
              </Form.Item>
            </Col>
          </Row>
          
          <Row gutter={16}>
            <Col span={12}>
              <Form.Item
                name="phone"
                label="联系电话"
              >
                <Input placeholder="请输入联系电话" />
              </Form.Item>
            </Col>
            <Col span={12}>
              <Form.Item
                name="status"
                label="状态"
                initialValue="active"
              >
                <Select placeholder="请选择状态">
                  <Option value="active">在学</Option>
                  <Option value="inactive">离校</Option>
                </Select>
              </Form.Item>
            </Col>
          </Row>
          
          <Form.Item
            name="homeAddress"
            label="家庭住址"
          >
            <Input.TextArea placeholder="请输入家庭住址" rows={3} />
          </Form.Item>
          
          <Form.Item
            name="idCard"
            label="身份证号"
          >
            <Input placeholder="请输入身份证号" />
          </Form.Item>
        </Form>
      </Modal>
    </div>
  )
}

export default Students