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
  InfoCircleOutlined, DownloadOutlined, ClearOutlined
} from '@ant-design/icons'

import {
  fetchClasses, createClass, updateClass, deleteClass,
  setSelectedClass, clearClassesError
} from '../store/dataSlice'
import { academicService } from '../services'
import * as XLSX from 'xlsx'
import dayjs from 'dayjs'
import ClassCompletionModal from '../components/ClassManagement/ClassCompletionModal'
import { AcademicYearSelector } from '../components/common'
import { useAcademicYear } from '../contexts'

const { Option } = Select
const { TextArea } = Input

const ClassesV2 = () => {
  const dispatch = useDispatch()
  const { classes, students, selectedClass } = useSelector(state => state.data)

  // 使用全局学年Context
  const { currentYear, systemYear, setTemporaryYear, isUsingTempYear } = useAcademicYear()

  // 本地状态
  const [isModalVisible, setIsModalVisible] = useState(false)
  const [isDetailModalVisible, setIsDetailModalVisible] = useState(false)
  const [isCompletionModalVisible, setIsCompletionModalVisible] = useState(false)
  const [modalType, setModalType] = useState('create')
  const [searchText, setSearchText] = useState('')
  const [filterGrade, setFilterGrade] = useState('')
  const [selectedClassDetail, setSelectedClassDetail] = useState(null)
  const [autoGenerateCode, setAutoGenerateCode] = useState(true)
  const [form] = Form.useForm()

  // 班级编码自动生成函数
  const generateClassCode = (grade, schoolType, classNumber) => {
    const gradeMap = {
      '1': '11', '2': '12', '3': '13', '4': '14', '5': '15', '6': '16',
      '7': '21', '8': '22', '9': '23', '10': '31', '11': '32', '12': '33'
    }
    const schoolMap = { '主校区': '01', '分校区': '02', '新校区': '03' }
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
    const schoolMap = { '01': '主校区', '02': '分校区', '03': '新校区' }
    return `${gradeMap[gradeCode] || gradeCode}${schoolMap[schoolCode] || '校区'}${classNumber}班`
  }

  // 使用全局学年（从Context获取）
  const getCurrentAcademicYear = () => systemYear

  // 计算需要补全信息的班级数量
  const incompleteClassesCount = classes.items?.filter(cls =>
    !cls.class_teacher_name || cls.class_teacher_name === '待分配' || cls.class_teacher_name.trim() === ''
  ).length || 0

  // 获取班级列表
  const fetchClassesList = (params = {}) => {
    const searchParams = {
      page: classes.page || 1,
      page_size: classes.pageSize || 20,
      ...params
    }
    if (searchText) searchParams.search = searchText
    if (filterGrade) searchParams.grade = filterGrade
    // 使用全局学年筛选：'all' 表示不筛选，其他值正常传递
    if (currentYear && currentYear !== 'all') {
      searchParams.academic_year = currentYear
    }
    dispatch(fetchClasses(searchParams))
  }

  // 初始加载 - 使用全局学年
  useEffect(() => {
    if (systemYear) {
      fetchClassesList()
    }
  }, [systemYear])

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
      title: '班级编号',
      dataIndex: 'class_code',
      key: 'class_code',
      width: 100,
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
      render: (grade) => grade ? <Tag color="blue">{grade}</Tag> : <Tag color="default">未分配</Tag>,
      filters: [
        { text: '一年级', value: '1' }, { text: '二年级', value: '2' },
        { text: '三年级', value: '3' }, { text: '四年级', value: '4' },
        { text: '五年级', value: '5' }, { text: '六年级', value: '6' },
        { text: '初一', value: '7' }, { text: '初二', value: '8' },
        { text: '初三', value: '9' }, { text: '高一', value: '10' },
        { text: '高二', value: '11' }, { text: '高三', value: '12' }
      ]
    },
    {
      title: '班级名称',
      dataIndex: 'class_name',
      key: 'class_name',
      width: 140,
      ellipsis: true,
      render: (text, record) => (
        <Space size="small">
          <Tooltip title={text}>
            <span style={{ fontWeight: 'bold' }}>{text}</span>
          </Tooltip>
          <Button
            type="link"
            size="small"
            icon={<InfoCircleOutlined />}
            onClick={() => handleViewDetail(record)}
            style={{ padding: 0 }}
          />
        </Space>
      )
    },
    {
      title: '学年',
      dataIndex: 'academic_year',
      key: 'academic_year',
      width: 110,
      render: (year) => <Tag color="green">{year}学年</Tag>
    },
    {
      title: '班主任',
      dataIndex: 'class_teacher_name',
      key: 'class_teacher_name',
      width: 80,
      ellipsis: true,
      render: (teacher) => teacher || <span style={{ color: '#ccc' }}>未分配</span>
    },
    {
      title: '副班主任',
      dataIndex: 'assistant_teacher_name',
      key: 'assistant_teacher_name',
      width: 80,
      ellipsis: true,
      render: (teacher) => teacher || <span style={{ color: '#ccc' }}>未分配</span>
    },
    {
      title: '体育教师',
      dataIndex: 'sports_teacher_name',
      key: 'sports_teacher_name',
      width: 80,
      ellipsis: true,
      render: (teacher) => teacher || <span style={{ color: '#ccc' }}>未分配</span>
    },
    {
      title: '教室',
      dataIndex: 'classroom',
      key: 'classroom',
      width: 100,
      ellipsis: true,
      render: (classroom) => classroom || <span style={{ color: '#ccc' }}>未分配</span>
    },
    {
      title: '学生数',
      dataIndex: 'student_count',
      key: 'student_count',
      width: 80,
      render: (count) => (
        <Space size="small">
          <UserOutlined />
          <span>{count || 0}</span>
        </Space>
      ),
      sorter: true
    },
    {
      title: '状态',
      dataIndex: 'status',
      key: 'status',
      width: 80,
      render: (status) => {
        const config = {
          active: { color: 'success', text: '正常' },
          inactive: { color: 'default', text: '停用' },
          graduated: { color: 'processing', text: '已毕业' }
        }[status] || { color: 'default', text: status }
        return <Badge status={config.color} text={config.text} />
      },
      filters: [
        { text: '正常', value: 'active' },
        { text: '停用', value: 'inactive' },
        { text: '已毕业', value: 'graduated' }
      ]
    },
    {
      title: '操作',
      key: 'actions',
      width: 100,
      fixed: 'right',
      render: (_, record) => (
        <Space size="small">
          <Tooltip title="编辑">
            <Button type="link" icon={<EditOutlined />} onClick={() => handleEdit(record)} size="small" />
          </Tooltip>
          <Popconfirm
            title="确定要删除这个班级吗？"
            onConfirm={() => handleDelete(record.id)}
            okText="确定"
            cancelText="取消"
          >
            <Tooltip title="删除">
              <Button type="link" danger icon={<DeleteOutlined />} size="small" />
            </Tooltip>
          </Popconfirm>
        </Space>
      )
    }
  ]

  // 处理创建班级
  const handleCreate = async () => {
    setModalType('create')
    setIsModalVisible(true)
    form.resetFields()
    form.setFieldsValue({ academic_year: systemYear, status: 'active' })
  }

  // 处理编辑班级
  const handleEdit = (record) => {
    setModalType('edit')
    setIsModalVisible(true)
    dispatch(setSelectedClass(record))

    // 年级名称到表单值的映射
    const gradeToFormValue = {
      '一年级': '1', '二年级': '2', '三年级': '3',
      '四年级': '4', '五年级': '5', '六年级': '6',
      '初一': '7', '初二': '8', '初三': '9',
      '高一': '10', '高二': '11', '高三': '12'
    }

    // 年级编号到表单值的映射
    const gradeCodeToFormValue = {
      '11': '1', '12': '2', '13': '3',
      '14': '4', '15': '5', '16': '6',
      '21': '7', '22': '8', '23': '9',
      '31': '10', '32': '11', '33': '12'
    }

    // 确定年级表单值
    let gradeFormValue = record.grade
    if (gradeToFormValue[record.grade]) {
      gradeFormValue = gradeToFormValue[record.grade]
    } else if (record.grade_code && gradeCodeToFormValue[record.grade_code]) {
      gradeFormValue = gradeCodeToFormValue[record.grade_code]
    }

    form.setFieldsValue({
      ...record,
      grade: gradeFormValue,
      max_students: record.max_student_count,
      academic_year: record.academic_year || getCurrentAcademicYear(),
      status: record.status || 'active'
    })
  }

  // 处理查看详情
  const handleViewDetail = (record) => {
    setSelectedClassDetail(record)
    setIsDetailModalVisible(true)
  }

  // 处理删除班级
  const handleDelete = async (classId) => {
    try {
      await dispatch(deleteClass(classId)).unwrap()
      message.success('班级删除成功')
      fetchClassesList()
    } catch (error) {
      message.error(`删除失败: ${error}`)
    }
  }

  // 处理表单提交
  const handleSubmit = async (values) => {
    try {
      // 年级编号到年级名称的映射
      const gradeNameMap = {
        '1': '一年级', '2': '二年级', '3': '三年级',
        '4': '四年级', '5': '五年级', '6': '六年级',
        '7': '初一', '8': '初二', '9': '初三',
        '10': '高一', '11': '高二', '12': '高三'
      }

      // 年级编号到年级代码的映射
      const gradeCodeMap = {
        '1': '11', '2': '12', '3': '13',
        '4': '14', '5': '15', '6': '16',
        '7': '21', '8': '22', '9': '23',
        '10': '31', '11': '32', '12': '33'
      }

      if (modalType === 'create' && autoGenerateCode && values.grade && values.schoolType && values.classNumber) {
        values.class_code = generateClassCode(values.grade, values.schoolType, values.classNumber)
        values.class_name = parseClassCode(values.class_code)
      }
      if (!values.academic_year) values.academic_year = getCurrentAcademicYear()

      // 转换年级值为正确的格式
      const gradeValue = values.grade
      const gradeName = gradeNameMap[gradeValue] || gradeValue
      const gradeCode = gradeCodeMap[gradeValue] || gradeValue

      const submitData = {
        class_code: values.class_code,
        class_name: values.class_name || values.class_code,
        grade: gradeName,  // 年级名称（如"一年级"）
        grade_code: gradeCode,  // 年级编号（如"11"）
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
        await dispatch(createClass(submitData)).unwrap()
        message.success('班级创建成功')
      } else {
        await dispatch(updateClass({ classId: selectedClass?.id, classData: submitData })).unwrap()
        message.success('班级更新成功')
      }
      setIsModalVisible(false)
      form.resetFields()
      fetchClassesList()
    } catch (error) {
      message.error(`操作失败: ${error}`)
    }
  }

  // 处理清空所有班级
  const handleClearAllClasses = () => {
    Modal.confirm({
      title: '⚠️ 危险操作确认',
      content: '确定要清空所有班级信息吗？此操作不可恢复！',
      okText: '确认清空',
      okType: 'danger',
      cancelText: '取消',
      onOk: async () => {
        try {
          await academicService.classes.deleteAll()
          message.success('班级信息清空成功')
          fetchClassesList()
        } catch (error) {
          message.error(`清空失败: ${error.response?.data?.detail || error.message}`)
        }
      }
    })
  }

  // 处理导出班级数据
  const handleExport = async () => {
    try {
      message.loading({ content: '正在导出班级数据...', key: 'export' })

      const response = await academicService.classes.export('excel')
      const exportItems = response.data?.data || []

      if (exportItems.length === 0) {
        message.warning({ content: '没有可导出的班级数据', key: 'export' })
        return
      }

      // 构建导出数据
      const exportData = exportItems.map(item => ({
        '年级编号': item.grade_code || '',
        '班级编号': item.class_code || '',
        '班级名称': item.class_name || '',
        '年级': item.grade || '',
        '学年': item.academic_year || '',
        '班主任': item.class_teacher_name || '',
        '副班主任': item.assistant_teacher_name || '',
        '体育教师': item.sports_teacher_name || '',
        '教室位置': item.classroom || '',
        '最大学生数': item.max_student_count || 0,
        '当前学生数': item.student_count || 0,
        '状态': item.status || '',
        '描述': item.description || ''
      }))

      // 创建工作簿
      const ws = XLSX.utils.json_to_sheet(exportData)
      const wb = XLSX.utils.book_new()
      XLSX.utils.book_append_sheet(wb, ws, '班级信息')

      // 设置列宽
      ws['!cols'] = [
        { wch: 10 }, { wch: 10 }, { wch: 14 }, { wch: 10 }, { wch: 12 },
        { wch: 10 }, { wch: 10 }, { wch: 10 }, { wch: 12 },
        { wch: 12 }, { wch: 12 }, { wch: 8 }, { wch: 20 }
      ]

      // 生成文件名
      const now = dayjs().format('YYYYMMDD_HHmmss')
      XLSX.writeFile(wb, `班级信息_${now}.xlsx`)
      message.success({ content: `导出成功：${exportData.length} 条记录`, key: 'export' })
    } catch (error) {
      message.error({ content: `导出失败: ${error.response?.data?.detail || error.message}`, key: 'export' })
    }
  }

  // 处理班级信息补全
  const handleClassCompletion = async (completionData) => {
    try {
      for (const classData of completionData) {
        await dispatch(updateClass({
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
      fetchClassesList()
    } catch (error) {
      message.error(`补全失败: ${error}`)
    }
  }

  // 处理搜索
  const handleSearch = () => fetchClassesList({ page: 1 })

  // 处理分页变化
  const handleTableChange = (pagination, filters, sorter) => {
    const params = { page: pagination.current, page_size: pagination.pageSize }
    if (filters.grade?.length > 0) params.grade = filters.grade[0]
    if (filters.status?.length > 0) params.status = filters.status[0]
    if (sorter.field) {
      params.sort_by = sorter.field
      params.sort_order = sorter.order === 'ascend' ? 'asc' : 'desc'
    }
    fetchClassesList(params)
  }

  return (
    <div style={{ display: 'flex', flexDirection: 'column', height: '100%', padding: '16px', overflow: 'hidden' }}>
      {/* 页面标题 */}
      <div style={{ marginBottom: '16px', flexShrink: 0 }}>
        <h1 style={{ margin: 0, fontSize: '20px', fontWeight: 'bold' }}>
          <TeamOutlined style={{ marginRight: '8px' }} />
          班级管理
        </h1>
      </div>

      {/* 统计信息 */}
      <Row gutter={16} style={{ marginBottom: '16px', flexShrink: 0 }}>
        <Col xs={12} sm={6}>
          <Card size="small">
            <Statistic title="班级总数" value={classes.total} prefix={<TeamOutlined />} />
          </Card>
        </Col>
        <Col xs={12} sm={6}>
          <Card size="small">
            <Statistic title="当前页" value={classes.page} suffix={`/ ${Math.ceil(classes.total / classes.pageSize) || 1}`} />
          </Card>
        </Col>
        <Col xs={12} sm={6}>
          <Card size="small">
            <Statistic title="学生总数" value={students.total} prefix={<UserOutlined />} />
          </Card>
        </Col>
        <Col xs={12} sm={6}>
          <Card size="small">
            <Statistic title="待补全" value={incompleteClassesCount} valueStyle={{ color: incompleteClassesCount > 0 ? '#faad14' : '#52c41a' }} />
          </Card>
        </Col>
      </Row>

      {/* 班级信息补全提示 */}
      {incompleteClassesCount > 0 && (
        <Alert
          message={`有 ${incompleteClassesCount} 个班级需要补全信息`}
          type="warning"
          showIcon
          action={<Button size="small" onClick={() => setIsCompletionModalVisible(true)}>立即补全</Button>}
          style={{ marginBottom: '16px', flexShrink: 0 }}
        />
      )}

      {/* 搜索和操作区域 */}
      <Card size="small" style={{ marginBottom: '16px', flexShrink: 0 }}>
        <div style={{ display: 'flex', flexWrap: 'wrap', gap: '12px', alignItems: 'center' }}>
          <Input
            placeholder="搜索班级编码、名称"
            value={searchText}
            onChange={(e) => setSearchText(e.target.value)}
            onPressEnter={handleSearch}
            prefix={<SearchOutlined />}
            allowClear
            style={{ width: 200 }}
          />
          <Select
            placeholder="筛选年级"
            value={filterGrade || undefined}
            onChange={setFilterGrade}
            allowClear
            style={{ width: 120 }}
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
          </Select>
          <AcademicYearSelector
            value={currentYear || undefined}
            onChange={(value) => {
              setTemporaryYear(value)
              // 选择后立即触发搜索
              const searchParams = {
                page: 1,
                page_size: classes.pageSize || 20
              }
              if (searchText) searchParams.search = searchText
              if (filterGrade) searchParams.grade = filterGrade
              if (value && value !== 'all') searchParams.academic_year = value
              dispatch(fetchClasses(searchParams))
            }}
            showAllOption={true}
            allowClear={false}
            style={{ width: 160 }}
          />
          {isUsingTempYear && (
            <Tag color="orange" style={{ marginLeft: 4 }}>临时切换</Tag>
          )}
          <Button icon={<SearchOutlined />} type="primary" onClick={handleSearch}>搜索</Button>
          <Button icon={<ReloadOutlined />} onClick={() => { setSearchText(''); setFilterGrade(''); setTemporaryYear(null); fetchClassesList() }}>重置</Button>

          <div style={{ flex: 1 }} />

          <Button type="primary" icon={<PlusOutlined />} onClick={handleCreate}>添加班级</Button>
          <Button icon={<DownloadOutlined />} onClick={handleExport}>导出</Button>
          <Button danger icon={<ClearOutlined />} onClick={handleClearAllClasses} disabled={classes.total === 0}>清空</Button>
        </div>
      </Card>

      {/* 班级表格 */}
      <Card size="small" style={{ flex: 1, display: 'flex', flexDirection: 'column', overflow: 'hidden' }} bodyStyle={{ flex: 1, overflow: 'hidden', padding: '0' }}>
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
            showTotal: (total, range) => `${range[0]}-${range[1]} / ${total}`,
            size: 'small'
          }}
          scroll={{ x: 1000 }}
          size="small"
        />
      </Card>

      {/* 创建/编辑班级模态框 */}
      <Modal
        title={modalType === 'create' ? '添加班级' : '编辑班级'}
        open={isModalVisible}
        onCancel={() => { setIsModalVisible(false); form.resetFields() }}
        footer={null}
        width={640}
      >
        <Form form={form} layout="vertical" onFinish={handleSubmit}>
          {modalType === 'create' && (
            <Alert
              message={
                <Space>
                  <span>编码生成方式：</span>
                  <Switch
                    checked={autoGenerateCode}
                    onChange={setAutoGenerateCode}
                    checkedChildren="自动"
                    unCheckedChildren="手动"
                    size="small"
                  />
                </Space>
              }
              type="info"
              style={{ marginBottom: 16 }}
            />
          )}

          {modalType === 'create' && autoGenerateCode ? (
            <Row gutter={16}>
              <Col span={8}>
                <Form.Item name="grade" label="年级" rules={[{ required: true, message: '请选择年级' }]}>
                  <Select placeholder="选择年级">
                    <Option value="1">一年级</Option>
                    <Option value="2">二年级</Option>
                    <Option value="3">三年级</Option>
                    <Option value="4">四年级</Option>
                    <Option value="5">五年级</Option>
                    <Option value="6">六年级</Option>
                    <Option value="7">初一</Option>
                    <Option value="8">初二</Option>
                    <Option value="9">初三</Option>
                  </Select>
                </Form.Item>
              </Col>
              <Col span={8}>
                <Form.Item name="schoolType" label="校区" rules={[{ required: true, message: '请选择校区' }]}>
                  <Select placeholder="选择校区">
                    <Option value="主校区">主校区</Option>
                    <Option value="分校区">分校区</Option>
                    <Option value="新校区">新校区</Option>
                  </Select>
                </Form.Item>
              </Col>
              <Col span={8}>
                <Form.Item name="classNumber" label="班级号" rules={[{ required: true, message: '请输入班级号' }]}>
                  <InputNumber placeholder="1-9" min={1} max={9} style={{ width: '100%' }} />
                </Form.Item>
              </Col>
            </Row>
          ) : (
            <Row gutter={16}>
              <Col span={12}>
                <Form.Item name="class_code" label="班级编码" rules={[{ required: true, message: '请输入班级编码' }]}>
                  <Input placeholder="如: 11011" />
                </Form.Item>
              </Col>
              <Col span={12}>
                <Form.Item name="class_name" label="班级名称" rules={[{ required: true, message: '请输入班级名称' }]}>
                  <Input placeholder="如: 一年级1班" />
                </Form.Item>
              </Col>
            </Row>
          )}

          <Row gutter={16}>
            <Col span={12}>
              <Form.Item name="grade" label="年级" rules={[{ required: true }]}>
                <Select placeholder="选择年级" disabled={modalType === 'create' && autoGenerateCode}>
                  <Option value="1">一年级</Option>
                  <Option value="2">二年级</Option>
                  <Option value="3">三年级</Option>
                  <Option value="4">四年级</Option>
                  <Option value="5">五年级</Option>
                  <Option value="6">六年级</Option>
                  <Option value="7">初一</Option>
                  <Option value="8">初二</Option>
                  <Option value="9">初三</Option>
                </Select>
              </Form.Item>
            </Col>
            <Col span={12}>
              <Form.Item name="status" label="状态" rules={[{ required: true }]}>
                <Select placeholder="选择状态">
                  <Option value="active"><Badge status="success" text="正常" /></Option>
                  <Option value="inactive"><Badge status="default" text="停用" /></Option>
                  <Option value="graduated"><Badge status="processing" text="已毕业" /></Option>
                </Select>
              </Form.Item>
            </Col>
          </Row>

          <Row gutter={16}>
            <Col span={8}>
              <Form.Item name="class_teacher_name" label="班主任">
                <Input placeholder="班主任姓名" prefix={<UserOutlined />} />
              </Form.Item>
            </Col>
            <Col span={8}>
              <Form.Item name="assistant_teacher_name" label="副班主任">
                <Input placeholder="副班主任姓名" prefix={<UserOutlined />} />
              </Form.Item>
            </Col>
            <Col span={8}>
              <Form.Item name="sports_teacher_name" label="体育教师">
                <Input placeholder="体育教师姓名" prefix={<UserOutlined />} />
              </Form.Item>
            </Col>
          </Row>

          <Row gutter={16}>
            <Col span={12}>
              <Form.Item name="classroom" label="教室位置">
                <Input placeholder="如: 教学楼A101" prefix={<BookOutlined />} />
              </Form.Item>
            </Col>
            <Col span={12}>
              <Form.Item name="max_students" label="最大学生数">
                <InputNumber placeholder="50" min={1} max={100} style={{ width: '100%' }} />
              </Form.Item>
            </Col>
          </Row>

          <Form.Item name="description" label="班级描述">
            <TextArea placeholder="班级描述信息" rows={2} showCount maxLength={200} />
          </Form.Item>

          <Form.Item style={{ marginBottom: 0, textAlign: 'right' }}>
            <Space>
              <Button onClick={() => setIsModalVisible(false)}>取消</Button>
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
        footer={<Button onClick={() => setIsDetailModalVisible(false)}>关闭</Button>}
        width={700}
      >
        {selectedClassDetail && (
          <Descriptions bordered column={2} size="small">
            <Descriptions.Item label="班级编码">{selectedClassDetail.class_code}</Descriptions.Item>
            <Descriptions.Item label="班级名称">{selectedClassDetail.class_name}</Descriptions.Item>
            <Descriptions.Item label="年级">{selectedClassDetail.grade}</Descriptions.Item>
            <Descriptions.Item label="学年">{selectedClassDetail.academic_year}</Descriptions.Item>
            <Descriptions.Item label="班主任">{selectedClassDetail.class_teacher_name || '未分配'}</Descriptions.Item>
            <Descriptions.Item label="副班主任">{selectedClassDetail.assistant_teacher_name || '未分配'}</Descriptions.Item>
            <Descriptions.Item label="体育教师">{selectedClassDetail.sports_teacher_name || '未分配'}</Descriptions.Item>
            <Descriptions.Item label="教室">{selectedClassDetail.classroom || '未分配'}</Descriptions.Item>
            <Descriptions.Item label="学生人数">{selectedClassDetail.student_count || 0}人</Descriptions.Item>
            <Descriptions.Item label="状态">
              <Badge status={selectedClassDetail.status === 'active' ? 'success' : 'default'}
                text={selectedClassDetail.status === 'active' ? '正常' : '停用'} />
            </Descriptions.Item>
            <Descriptions.Item label="描述" span={2}>{selectedClassDetail.description || '无'}</Descriptions.Item>
          </Descriptions>
        )}
      </Modal>

      {/* 班级信息补全模态框 */}
      <ClassCompletionModal
        visible={isCompletionModalVisible}
        onClose={() => setIsCompletionModalVisible(false)}
        onComplete={handleClassCompletion}
      />
    </div>
  )
}

export default ClassesV2
