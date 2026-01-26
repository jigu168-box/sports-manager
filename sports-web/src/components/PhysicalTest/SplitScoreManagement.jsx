import React, { useState, useMemo, useCallback, useRef, useEffect } from 'react'
import { Table, Button, Modal, Form, Input, Select, message, Space, Typography, DatePicker, Card, Row, Col, Divider, Checkbox, Empty, Tree, Statistic, Popconfirm } from 'antd'
import { EditOutlined, SearchOutlined, ExportOutlined, UserOutlined, ReloadOutlined, DownOutlined, CheckCircleOutlined, ClockCircleOutlined, TrophyOutlined, TeamOutlined, LikeOutlined, DeleteOutlined } from '@ant-design/icons'
import { useSelector, useDispatch } from 'react-redux'
import { updateTestRecord, createTestRecord, batchImportRecords, fetchTestRecords, setTestRecords } from '../../store/physicalTestSlice'
import { fetchStudents, fetchClasses } from '../../store/dataSlice'
import { getTestItemsForGrade } from '../../utils/gradeStageMapping'
// 注意：前端不再重新计算分数，直接使用后端返回的 item_scores
import { academicService } from '../../services/academic'
import { useAcademicYear } from '../../contexts'
import AcademicYearSelector from '../common/AcademicYearSelector'
import PhysicalTestImportExport from './PhysicalTestImportExport'
import * as XLSX from 'xlsx'
import dayjs from 'dayjs'

const { Title, Text } = Typography
const { Option } = Select

const SplitScoreManagement = () => {
  const [loading, setLoading] = useState(false)
  const [isModalVisible, setIsModalVisible] = useState(false)
  const [form] = Form.useForm()
  const [editingId, setEditingId] = useState(null)
  const [searchForm] = Form.useForm()

  // 使用全局学年Context
  const { currentYear, systemYear, setTemporaryYear, isUsingTempYear } = useAcademicYear()

  // 服务端分页参数
  const [pagination, setPagination] = useState({ current: 1, pageSize: 20, total: 0 })
  const [filters, setFilters] = useState({ grade: '', class_code: '', search: '', untestedOnly: false })

  // 左右分屏状态
  const [selectedStudent, setSelectedStudent] = useState(null)
  const [leftWidth, setLeftWidth] = useState(35)
  const [isDragging, setIsDragging] = useState(false)
  const containerRef = useRef(null)

  // 请求追踪 - 用于防止旧请求覆盖新请求的结果
  const requestIdRef = useRef(0)

  // 年级班级树状态
  const [expandedKeys, setExpandedKeys] = useState([])
  const [selectedClassKey, setSelectedClassKey] = useState(null)
  const [gradeStudentCounts, setGradeStudentCounts] = useState({})
  const [classStudentCounts, setClassStudentCounts] = useState({})

  // 体测统计数据（从后端API获取）
  const [testStatistics, setTestStatistics] = useState({
    tested: 0,
    excellentRate: 0,
    goodRate: 0
  })

  const dispatch = useDispatch()
  const { testRecords } = useSelector(state => state.physicalTest)
  const { students, classes, schoolInfo = {} } = useSelector(state => state.data)


  // 加载学生数据 - 服务端分页
  const loadStudents = useCallback((params = {}) => {
    // 支持显式传递 academic_year，避免闭包问题
    const yearToUse = 'academic_year' in params ? params.academic_year : currentYear

    const queryParams = {
      page: params.page || pagination.current,
      page_size: params.pageSize || pagination.pageSize,
    }

    // 添加筛选条件 - 使用 'in' 检查参数是否存在，而不是检查值是否为真
    // 这样可以正确处理空字符串的情况（清除筛选）
    const grade = 'grade' in params ? params.grade : filters.grade
    const class_code = 'class_code' in params ? params.class_code : filters.class_code
    const search = 'search' in params ? params.search : filters.search
    const untested = 'untestedOnly' in params ? params.untestedOnly : filters.untestedOnly

    if (grade) {
      queryParams.grade = grade
    }
    if (class_code) {
      queryParams.class_code = class_code
    }
    if (search) {
      queryParams.search = search
    }
    if (untested) {
      queryParams.physical_test_status = 'untested'
    }
    // 添加学年筛选
    if (yearToUse) {
      queryParams.academic_year = yearToUse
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
  }, [dispatch, pagination.current, pagination.pageSize, filters, currentYear])

  // 加载体测统计数据 - 从后端API获取
  const loadTestStatistics = useCallback(async (gradeFilter = '', classCodeFilter = '') => {
    try {
      const params = new URLSearchParams()
      if (gradeFilter) params.append('grade', gradeFilter)
      if (classCodeFilter) params.append('class_code', classCodeFilter)
      if (currentYear) params.append('academic_year', currentYear)

      const response = await fetch(`/api/sports/tests/statistics/overview?${params.toString()}`, {
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('access_token')}`,
          'Content-Type': 'application/json'
        }
      })

      if (response.ok) {
        const result = await response.json()
        if (result.success && result.data) {
          setTestStatistics(result.data)
        }
      }
    } catch (error) {
      console.error('加载体测统计失败:', error)
    }
  }, [currentYear])

  // 加载体测记录 - 加载所有记录（分页加载）
  const loadTestRecords = useCallback(async () => {
    try {
      // 构建查询参数（包含学年筛选）
      const yearParam = currentYear ? `&academic_year=${currentYear}` : ''

      // 首先获取第一页，了解总数
      const firstPageResult = await dispatch(fetchTestRecords({ page: 1, page_size: 100, academic_year: currentYear })).unwrap()

      let allRecords = [...(firstPageResult.items || [])]

      // 如果总数超过100，继续加载剩余页
      if (firstPageResult.total > 100) {
        const totalPages = Math.ceil(firstPageResult.total / 100)

        // 并行加载剩余页
        const promises = []
        for (let page = 2; page <= totalPages; page++) {
          promises.push(
            fetch(`/api/sports/tests?page=${page}&page_size=100${yearParam}`, {
              headers: {
                'Authorization': `Bearer ${localStorage.getItem('access_token')}`,
                'Content-Type': 'application/json'
              }
            }).then(res => {
              if (!res.ok) {
                console.error('加载第', page, '页失败:', res.status)
                return { items: [] }
              }
              return res.json()
            })
          )
        }

        const results = await Promise.all(promises)
        results.forEach((result) => {
          if (result.items) {
            allRecords.push(...result.items)
          }
        })
      }

      // 更新Redux store中的记录
      dispatch(setTestRecords(allRecords))
    } catch (error) {
      console.error('❌ 加载体测记录失败:', error)
    }
  }, [dispatch, currentYear])

  // 加载班级列表（用于筛选下拉框）
  useEffect(() => {
    // 检查是否有 token，如果没有则不加载数据
    const token = localStorage.getItem('access_token')
    if (!token) {
      console.warn('未找到 access_token，跳过数据加载')
      return
    }

    // 增加请求ID，用于追踪最新请求
    requestIdRef.current += 1
    const thisRequestId = requestIdRef.current


    // 学年变化时，重置筛选条件和选中状态
    setFilters({ grade: '', class_code: '', search: '', untestedOnly: false })
    setSelectedStudent(null)
    setSelectedClassKey(null)
    setExpandedKeys([])
    // 清空年级和班级学生数统计，避免学年切换时数据不匹配
    setGradeStudentCounts({})
    setClassStudentCounts({})

    dispatch(fetchClasses({ page_size: 100, academic_year: currentYear }))
    loadStudents({ page: 1, grade: '', class_code: '', search: '', untestedOnly: false, academic_year: currentYear })
    loadTestRecords()
    loadTestStatistics() // 加载全局统计

    // 加载学生统计信息（获取年级和班级人数）
    academicService.students.getStatistics({ academic_year: currentYear })
      .then(response => {
        // 检查这是否仍然是最新的请求
        if (thisRequestId !== requestIdRef.current) {
          return
        }

        if (response.success && response.data) {
          // 年级统计
          if (response.data.gradeStats) {
            const gradeMap = {}
            Object.entries(response.data.gradeStats).forEach(([gradeCode, gradeInfo]) => {
              gradeMap[gradeInfo.name] = gradeInfo.count
            })
            setGradeStudentCounts(gradeMap)
          }

          // 班级统计
          if (response.data.classStats) {
            const classMap = {}
            Object.entries(response.data.classStats).forEach(([classCode, classInfo]) => {
              classMap[classCode] = classInfo.count
            })
            setClassStudentCounts(classMap)
          }
        }
      })
      .catch(error => {
        console.error('加载统计数据失败:', error)
      })
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [currentYear]) // 当学年变化时重新加载

  // 注意：评分标准现在由后端计算并存储在 item_scores 字段中
  // 前端不再需要加载评分标准或重新计算分数

  // 处理导入完成 - 导入已在 PhysicalTestImportExport 组件中完成，这里只需刷新数据
  const handleImportComplete = useCallback((result) => {

    // result 是导入结果对象，包含 success, updated, failed 等统计信息
    // 导入已经在 PhysicalTestImportExport 组件中完成，这里只需要刷新数据

    if (result && (result.success > 0 || result.updated > 0)) {
      // 重新加载体测记录和学生列表
      loadTestRecords()
      loadStudents({ page: 1 })
    }
  }, [loadTestRecords, loadStudents])

  // 同步学生数据和体测记录
  const synchronizedData = useMemo(() => {
    // 使用 student_id 作为主键进行匹配

    // 使用 student_id 作为主键进行匹配
    const testRecordsMap = new Map()
      ; (testRecords.items || []).forEach(record => {
        const studentId = record.student_id
        if (studentId) {
          // 将数据库的独立字段转换为 testItems 对象（前端UI期望的格式）
          const testItems = {}

          // 映射数据库字段到前端字段名
          if (record.height !== null && record.height !== undefined) testItems.height = record.height
          if (record.weight !== null && record.weight !== undefined) testItems.weight = record.weight
          if (record.vital_capacity !== null && record.vital_capacity !== undefined) testItems.vitalCapacity = record.vital_capacity
          if (record.run_50m !== null && record.run_50m !== undefined) testItems.run50m = record.run_50m
          if (record.run_800m !== null && record.run_800m !== undefined) testItems.run800m = record.run_800m
          if (record.run_1000m !== null && record.run_1000m !== undefined) testItems.run1000m = record.run_1000m
          if (record.sit_and_reach !== null && record.sit_and_reach !== undefined) testItems.sitAndReach = record.sit_and_reach
          if (record.standing_long_jump !== null && record.standing_long_jump !== undefined) testItems.standingLongJump = record.standing_long_jump
          if (record.pull_up !== null && record.pull_up !== undefined) testItems.pullUps = record.pull_up
          if (record.skip_rope !== null && record.skip_rope !== undefined) testItems.ropeSkipping = record.skip_rope
          if (record.sit_up !== null && record.sit_up !== undefined) testItems.sitUps = record.sit_up
          if (record.run_50m_8x !== null && record.run_50m_8x !== undefined) testItems.run50m8x = record.run_50m_8x

          testRecordsMap.set(studentId, {
            ...record,
            testItems: testItems
          })
        }
      })

    const result = (students.items || []).map(student => {
      const educationId = student.education_id || student.educationId || student.student_no
      const studentName = student.real_name || student.name || student.studentName
      const className = student.class_name || student.className || ''
      const grade = student.grade || ''

      // 使用 student.id (数据库ID) 匹配体测记录
      const existingRecord = testRecordsMap.get(student.id)

      // 导出需要的额外字段
      const baseFields = {
        id: student.id,
        educationId,
        studentNo: student.student_no || '',  // 学籍号
        studentName,
        gender: student.gender,
        grade,
        gradeCode: student.grade_code || '',  // 年级编号
        className,
        classCode: student.class_code || '',
        birthDate: student.birth_date || '',  // 出生日期
        ethnicity: student.ethnicity || '汉族',  // 民族
        homeAddress: student.home_address || '',  // 家庭住址
      }

      if (existingRecord) {
        return {
          ...baseFields,
          id: existingRecord.id,  // 使用体测记录ID，而非学生ID
          studentId: student.id,  // 保留学生ID用于其他用途
          testDate: existingRecord.test_date || '',
          testItems: existingRecord.testItems,
          itemScores: existingRecord.item_scores || {},  // 后端计算的各项得分
          totalScore: (existingRecord.total_score || 0) - (existingRecord.bonus_score || 0),  // 标准分 = 学年总分 - 加分
          bonusScore: existingRecord.bonus_score || 0,
          compositeScore: existingRecord.total_score || 0,  // 学年总分 = 标准分 + 加分，后端存储为 total_score
          gradeLevel: existingRecord.grade || '',
          studentStatus: existingRecord.student_status || '正常',
          remark: existingRecord.test_notes || ''
        }
      } else {
        return {
          ...baseFields,
          id: `temp_${student.id}`,  // 使用temp_前缀表示需要新建体测记录
          studentId: student.id,  // 保留学生ID用于创建记录
          testDate: '',
          testItems: {},
          totalScore: 0,
          gradeLevel: '',
          studentStatus: '正常',
          remark: ''
        }
      }
    })

    const withRecords = result.filter(r => r.testDate).length
    return result
  }, [testRecords, students.items])

  // 处理清空成绩
  const handleClearScores = useCallback(async () => {
    try {
      let testIds = []
      let scopeDesc = '全校'

      // 根据选择的范围确定要删除的记录
      if (!selectedClassKey || selectedClassKey === 'all_students') {
        // 全校：删除所有体测记录
        testIds = (testRecords.items || []).map(r => r.id).filter(Boolean)
        scopeDesc = '全校'
      } else if (selectedClassKey.startsWith('grade_')) {
        // 年级：删除该年级所有班级的体测记录
        const gradeName = selectedClassKey.replace('grade_', '')
        scopeDesc = gradeName

        // 获取该年级的所有班级ID
        const gradeClassIds = (classes.items || [])
          .filter(c => c.grade === gradeName)
          .map(c => c.id)

        // 筛选该年级的体测记录
        testIds = (testRecords.items || [])
          .filter(r => gradeClassIds.includes(r.class_id))
          .map(r => r.id)
          .filter(Boolean)
      } else if (selectedClassKey.startsWith('class_')) {
        // 班级：删除该班级的体测记录
        const classCode = selectedClassKey.replace('class_', '')
        const classObj = (classes.items || []).find(c => c.class_code === classCode)
        scopeDesc = classObj?.class_name || '当前班级'

        if (classObj) {
          testIds = (testRecords.items || [])
            .filter(r => r.class_id === classObj.id)
            .map(r => r.id)
            .filter(Boolean)
        }
      }

      if (testIds.length === 0) {
        message.warning(`${scopeDesc}没有体测记录可清空`)
        return
      }

      message.loading({ content: `正在清空${scopeDesc}的 ${testIds.length} 条体测记录...`, key: 'clearScores' })

      // 调用批量删除API - 使用相对路径，通过vite代理
      const response = await fetch(`/api/sports/tests/records/batch-delete`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${localStorage.getItem('access_token')}`
        },
        body: JSON.stringify({
          test_ids: testIds,
          confirm: true
        })
      })

      if (!response.ok) {
        const errorData = await response.json().catch(() => ({}))
        throw new Error(errorData.detail || '清空失败')
      }

      const result = await response.json()

      message.success({
        content: `成功清空 ${result.deleted} 条记录`,
        key: 'clearScores',
        duration: 3
      })

      // 重新加载数据
      loadTestRecords()
      loadStudents({ page: pagination.current })

    } catch (error) {
      console.error('清空成绩失败:', error)
      message.error({
        content: '清空失败: ' + error.message,
        key: 'clearScores',
        duration: 3
      })
    }
  }, [testRecords.items, classes.items, selectedClassKey, loadTestRecords, loadStudents, pagination.current])

  // 构建年级班级树数据
  const gradeClassTreeData = useMemo(() => {
    const gradeMap = new Map()

      // 从班级数据构建树
      ; (classes.items || []).forEach(cls => {
        if (!cls.grade) return

        if (!gradeMap.has(cls.grade)) {
          gradeMap.set(cls.grade, {
            title: cls.grade,
            key: `grade_${cls.grade}`,
            children: [],
            isGrade: true
          })
        }

        const gradeNode = gradeMap.get(cls.grade)
        gradeNode.children.push({
          title: cls.class_name,
          key: `class_${cls.class_code}`,
          classCode: cls.class_code,
          grade: cls.grade,
          isClass: true
        })
      })

    // 添加年级学生数统计
    const gradeNodes = Array.from(gradeMap.values()).map(gradeNode => {
      const gradeName = gradeNode.title
      // 如果年级在班级列表中存在，则显示人数（没有数据时默认为0）
      const count = gradeStudentCounts[gradeName] ?? 0
      return {
        ...gradeNode,
        title: `${gradeName} (${count}人)`
      }
    })

    // 在顶部添加"全部学生"节点
    return [
      {
        title: '全部学生',
        key: 'all_students',
        isAll: true,
        selectable: true
      },
      ...gradeNodes
    ]
  }, [classes.items, gradeStudentCounts])

  // 计算当前选中节点的统计数据
  const currentStatistics = useMemo(() => {
    // 全部学生统计
    if (!selectedClassKey || selectedClassKey === 'all_students') {
      const totalStudents = Object.values(gradeStudentCounts).reduce((sum, count) => sum + count, 0)

      return {
        title: '全校统计',
        total: totalStudents,
        tested: testStatistics.tested,
        excellentRate: testStatistics.excellentRate,
        goodRate: testStatistics.goodRate
      }
    }

    // 年级统计
    if (selectedClassKey.startsWith('grade_')) {
      const gradeName = selectedClassKey.replace('grade_', '')
      const totalStudents = gradeStudentCounts[gradeName] || 0

      return {
        title: `${gradeName}统计`,
        total: totalStudents,
        tested: testStatistics.tested,
        excellentRate: testStatistics.excellentRate,
        goodRate: testStatistics.goodRate
      }
    }

    // 班级统计
    if (selectedClassKey.startsWith('class_')) {
      const classCode = selectedClassKey.replace('class_', '')
      const totalStudents = classStudentCounts[classCode] || 0

      return {
        title: '当前班级统计',
        total: totalStudents,
        tested: testStatistics.tested,
        excellentRate: testStatistics.excellentRate,
        goodRate: testStatistics.goodRate
      }
    }

    return null
  }, [selectedClassKey, gradeStudentCounts, classStudentCounts, testStatistics])

  // 拖拽处理
  const handleMouseDown = useCallback((e) => {
    setIsDragging(true)
    e.preventDefault()
  }, [])

  const handleMouseMove = useCallback((e) => {
    if (!isDragging || !containerRef.current) return
    const containerRect = containerRef.current.getBoundingClientRect()
    // 减去左侧树的固定宽度(180px)和间隙(8px)，基于剩余空间计算百分比
    const treeWidth = 180 + 8
    const availableWidth = containerRect.width - treeWidth
    const mouseX = e.clientX - containerRect.left - treeWidth
    const newLeftWidth = (mouseX / availableWidth) * 100
    setLeftWidth(Math.max(20, Math.min(60, newLeftWidth)))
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
      grade: filters.grade, // 保持当前的年级筛选（来自树选择）
      class_code: filters.class_code, // 保持当前的班级筛选（来自树选择）
      untestedOnly: filters.untestedOnly, // 保持此筛选
      search: values.studentSearch || ''
    }
    setFilters(newFilters)
    loadStudents({ page: 1, ...newFilters })
  }

  const handleReset = () => {
    searchForm.resetFields()
    setFilters({ grade: '', class_code: '', search: '', untestedOnly: false })
    setSelectedStudent(null)
    setSelectedClassKey(null)
    setExpandedKeys([])
    loadStudents({ page: 1, grade: '', class_code: '', search: '', untestedOnly: false })
  }

  // 树节点选择处理
  const handleTreeSelect = (selectedKeys, info) => {
    if (selectedKeys.length === 0) return

    const key = selectedKeys[0]

    // 点击"全部学生"
    if (key === 'all_students') {
      setSelectedClassKey('all_students')
      setFilters({ grade: '', class_code: '', search: searchForm.getFieldValue('studentSearch') || '' })
      loadStudents({
        page: 1,
        grade: '',
        class_code: '',
        search: searchForm.getFieldValue('studentSearch') || ''
      })
      loadTestStatistics('', '') // 加载全局统计
      return
    }

    // 点击年级
    if (key.startsWith('grade_')) {
      setSelectedClassKey(key)
      const gradeName = key.replace('grade_', '')

      const newFilters = {
        grade: gradeName,
        class_code: '',
        search: searchForm.getFieldValue('studentSearch') || ''
      }
      setFilters(newFilters)

      loadStudents({
        page: 1,
        ...newFilters
      })
      loadTestStatistics(gradeName, '') // 加载年级统计
      return
    }

    // 点击班级
    if (key.startsWith('class_')) {
      setSelectedClassKey(key)
      const classCode = key.replace('class_', '')
      const classNode = info.node

      // 更新filters状态
      const newFilters = {
        grade: classNode.grade,
        class_code: classCode,
        search: searchForm.getFieldValue('studentSearch') || '' // 保持搜索框的值
      }
      setFilters(newFilters)

      // 加载该班级的学生
      loadStudents({
        page: 1,
        ...newFilters
      })
      loadTestStatistics(classNode.grade, classCode) // 加载班级统计
    }
  }

  // 树节点展开/折叠
  const handleTreeExpand = (expandedKeys) => {
    setExpandedKeys(expandedKeys)
  }

  // 分页变化 - 服务端分页
  const handleTableChange = (page, pageSize) => {
    setPagination(prev => ({ ...prev, current: page, pageSize }))
    // 保持当前的筛选条件（包括选中的班级）
    loadStudents({
      page,
      pageSize,
      grade: filters.grade,
      class_code: filters.class_code,
      search: filters.search
    })
  }

  const handleStudentSelect = (record) => {
    setSelectedStudent(record)
  }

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

  const handleOk = async () => {
    try {
      const values = await form.validateFields()
      setLoading(true)

      const { testDate, educationId, studentName, gender, grade, className, isExempt, exemptReason, remark, ...itemScores } = values

      // 构建后端期望的数据格式（PhysicalTestUpdate schema）
      const updateData = {
        id: editingId,
        test_date: testDate ? testDate.format('YYYY-MM-DD') : undefined,
        test_notes: remark || undefined,
        // 体测成绩字段映射
        height: itemScores.height || undefined,
        weight: itemScores.weight || undefined,
        vital_capacity: itemScores.vitalCapacity || undefined,
        run_50m: itemScores.run50m || undefined,
        sit_and_reach: itemScores.sitAndReach || undefined,
        standing_long_jump: itemScores.standingLongJump || undefined,
        skip_rope: itemScores.ropeSkipping || undefined,
        sit_up: itemScores.sitUps || undefined,
        pull_up: itemScores.pullUps || undefined,
        run_50m_8x: itemScores.run50m8x || undefined,
        run_800m: itemScores.run800m || undefined,
        run_1000m: itemScores.run1000m || undefined
      }



      if (editingId) {
        const isTempRecord = String(editingId).startsWith('temp_')
        if (isTempRecord) {
          // 创建新的体测记录，使用studentId关联学生
          const createData = {
            ...updateData,
            student_id: selectedStudent?.studentId,  // 使用学生ID创建记录
          }
          delete createData.id  // 删除临时ID
          await dispatch(createTestRecord(createData)).unwrap()
          message.success('体测记录添加成功')
        } else {
          // 使用 unwrap() 等待结果并捕获错误
          await dispatch(updateTestRecord(updateData)).unwrap()
          message.success('体测记录更新成功，请重新选择学生查看最新数据')
          // 重新加载数据
          loadTestRecords()
          loadStudents({ page: pagination.current })
          // 清空选中状态，让用户重新选择以查看最新数据
          setSelectedStudent(null)
        }
      }

      setIsModalVisible(false)
      setLoading(false)
      setEditingId(null)

    } catch (error) {
      console.error('保存失败:', error)
      message.error('保存失败: ' + (error.message || '未知错误'))
      setLoading(false)
    }
  }

  // 导出成绩 - 使用后端API，按照国家标准模板格式
  const handleExport = async () => {
    try {
      message.loading({ content: '正在导出数据...', key: 'export' })

      // 构建API请求参数
      const queryParams = new URLSearchParams()
      if (filters.grade) queryParams.append('grade', filters.grade)
      queryParams.append('format', 'excel')

      const apiUrl = `/api/sports/tests/export?${queryParams.toString()}`

      // 调用后端导出API
      const response = await fetch(apiUrl, {
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('access_token')}`,
          'Content-Type': 'application/json'
        }
      })

      if (!response.ok) {
        const errorData = await response.json().catch(() => ({}))
        console.error('API错误详情:', errorData)
        const errorMsg = typeof errorData.detail === 'string'
          ? errorData.detail
          : (errorData.message || JSON.stringify(errorData) || '导出数据失败')
        throw new Error(errorMsg)
      }

      const result = await response.json()
      const exportItems = result.data || []

      if (exportItems.length === 0) {
        message.warning({ content: '没有可导出的体测数据', key: 'export' })
        return
      }

      // 构建导出数据 - 后端已返回国家标准格式字段
      const exportData = exportItems.map(item => ({
        '年级编号': item.grade_code || '',
        '班级编号': item.class_code || '',
        '班级名称': item.class_name || '',
        '学籍号': item.student_no || '',
        '民族代码': item.ethnicity_code || '01',
        '姓名': item.student_name || '',
        '性别': item.gender_code || '',
        '出生日期': item.birth_date || '',
        '家庭住址': item.home_address || '',
        '身高': item.height ?? '',
        '体重': item.weight ?? '',
        '肺活量': item.vital_capacity ?? '',
        '50米跑': item.run_50m ?? '',
        '坐位体前屈': item.sit_and_reach ?? '',
        '一分钟跳绳': item.skip_rope ?? '',
        '一分钟仰卧起坐': item.sit_up ?? '',
        '50米×8往返跑': item.run_50m_8x ?? ''
      }))

      // 创建工作簿
      const ws = XLSX.utils.json_to_sheet(exportData)
      const wb = XLSX.utils.book_new()
      XLSX.utils.book_append_sheet(wb, ws, '体测成绩')

      // 设置列宽
      ws['!cols'] = [
        { wch: 8 },  // 年级编号
        { wch: 10 }, // 班级编号
        { wch: 12 }, // 班级名称
        { wch: 22 }, // 学籍号
        { wch: 8 },  // 民族代码
        { wch: 10 }, // 姓名
        { wch: 6 },  // 性别
        { wch: 12 }, // 出生日期
        { wch: 30 }, // 家庭住址
        { wch: 8 },  // 身高
        { wch: 8 },  // 体重
        { wch: 10 }, // 肺活量
        { wch: 8 },  // 50米跑
        { wch: 10 }, // 坐位体前屈
        { wch: 12 }, // 一分钟跳绳
        { wch: 14 }, // 一分钟仰卧起坐
        { wch: 14 }  // 50米×8往返跑
      ]

      // 生成文件名
      const now = dayjs().format('YYYYMMDD_HHmmss')
      const gradeName = filters.grade || '全校'
      const fileName = `体测成绩_${gradeName}_${now}.xlsx`

      // 下载文件
      XLSX.writeFile(wb, fileName)
      message.success({ content: `导出成功：${exportData.length} 条记录`, key: 'export' })

    } catch (error) {
      console.error('导出失败:', error)
      message.error({ content: '导出失败：' + error.message, key: 'export' })
    }
  }

  // 学生列表列定义
  const studentColumns = [
    { title: '姓名', dataIndex: 'studentName', key: 'studentName', width: 70, ellipsis: true },
    {
      title: '性别',
      dataIndex: 'gender',
      key: 'gender',
      width: 50,
      align: 'center',
      render: (gender) => (
        <span style={{ color: gender === 'male' ? '#1890ff' : '#ff85c0' }}>
          {gender === 'male' ? '男' : '女'}
        </span>
      )
    },
    {
      title: '状态', dataIndex: 'studentStatus', key: 'studentStatus', width: 60,
      align: 'center',
      render: (status = '正常') => (
        <span style={{ color: status === '正常' ? '#52c41a' : '#1890ff' }}>
          {status === '正常' ? '正常' : '免测'}
        </span>
      )
    },
    {
      title: '测试', dataIndex: 'testDate', key: 'testDate', width: 60,
      align: 'center',
      render: (date) => (
        <span style={{ color: date ? '#52c41a' : '#999' }}>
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

    // 使用后端计算的分数，不再前端重新计算
    const backendItemScores = selectedStudent.itemScores || {}

    // 转换后端 item_scores 格式（item_code 可能是下划线格式）为前端格式
    const itemScoresMap = {}
    const dbToFrontendMapping = {
      'vital_capacity': 'vitalCapacity',
      'run_50m': 'run50m',
      'run_800m': 'run800m',
      'run_1000m': 'run1000m',
      'sit_and_reach': 'sitAndReach',
      'standing_long_jump': 'standingLongJump',
      'pull_up': 'pullUps',
      'skip_rope': 'ropeSkipping',
      'sit_up': 'sitUps',
      'run_50m_8x': 'run50m8x',
      'run_50m8x': 'run50m8x',
      'bmi': 'bmi'
    }

    Object.keys(backendItemScores).forEach(dbKey => {
      const frontendKey = dbToFrontendMapping[dbKey] || dbKey
      itemScoresMap[frontendKey] = backendItemScores[dbKey]
    })

    console.log('渲染成绩详情:', {
      学生: selectedStudent.studentName,
      年级: selectedStudent.grade,
      性别: selectedStudent.gender,
      测试项目数: testItems?.length || 0,
      成绩数据: selectedStudent.testItems,
      后端各项得分: itemScoresMap,
      总分: selectedStudent.totalScore,
      加分: selectedStudent.bonusScore,
      学年总分: selectedStudent.compositeScore
    })

    // 计算等级（用于显示）
    const getGradeFromScore = (score) => {
      if (score === null || score === undefined) return null
      if (score >= 90) return '优秀'
      if (score >= 75) return '良好'
      if (score >= 60) return '及格'
      return '不及格'
    }

    return (
      <div style={{ height: '100%', display: 'flex', flexDirection: 'column', overflow: 'hidden' }}>
        <Card size="small" style={{ marginBottom: 12, flexShrink: 0 }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
            <div>
              <Title level={2} style={{ margin: 0, marginBottom: 12, color: '#1890ff' }}>{selectedStudent.studentName}</Title>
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
          <div style={{ display: 'flex', alignItems: 'baseline', justifyContent: 'space-between', flexWrap: 'nowrap' }}>
            <div style={{ display: 'flex', gap: 32 }}>
              <div style={{ whiteSpace: 'nowrap' }}>
                <Text type="secondary">测试状态：</Text>
                <Text strong style={{ color: selectedStudent.studentStatus === '正常' ? '#52c41a' : '#1890ff', fontSize: 16 }}>
                  {selectedStudent.studentStatus}
                </Text>
              </div>
              <div style={{ whiteSpace: 'nowrap' }}>
                <Text type="secondary">测试日期：</Text>
                <Text strong style={{ fontSize: 16 }}>{selectedStudent.testDate || '未测试'}</Text>
              </div>
            </div>
            <div style={{ display: 'flex', gap: 32 }}>
              <div style={{ whiteSpace: 'nowrap' }}>
                <Text type="secondary">标准分：</Text>
                <Text strong style={{ color: '#1890ff', fontSize: 18 }}>
                  {selectedStudent.totalScore || '--'}
                </Text>
              </div>
              <div style={{ whiteSpace: 'nowrap' }}>
                <Text type="secondary">加分：</Text>
                <Text strong style={{ color: '#52c41a', fontSize: 18 }}>
                  {selectedStudent.bonusScore > 0 ? `+${selectedStudent.bonusScore}` : (selectedStudent.bonusScore === 0 ? '0' : '--')}
                </Text>
              </div>
              <div style={{ whiteSpace: 'nowrap' }}>
                <Text type="secondary">学年总分：</Text>
                <Text strong style={{ color: '#ff4d4f', fontSize: 20 }}>
                  {selectedStudent.compositeScore || '--'}
                </Text>
              </div>
            </div>
          </div>
        </Card>

        <Card
          size="small"
          title="体测成绩明细"
          style={{ flex: 1, display: 'flex', flexDirection: 'column', overflow: 'hidden' }}
          styles={{ body: { flex: 1, overflow: 'auto', padding: 0 } }}
        >
          <Table
            size="small"
            dataSource={(() => {
              // 构建数据源，只包含测试项目和BMI
              const tableData = []
              let index = 1

                // 1. 添加所有测试项目
                ; (testItems || []).forEach((item) => {
                  const value = selectedStudent.testItems?.[item.code]
                  const itemResult = itemScoresMap[item.code] || { score: null, grade: null }

                  tableData.push({
                    key: item.code,
                    index: index++,
                    name: item.name,
                    score: value,
                    unit: item.unit,
                    itemScore: itemResult.score,
                    itemGrade: itemResult.grade || getGradeFromScore(itemResult.score),
                    type: 'test'
                  })
                })

              // 2. 添加BMI（如果有身高和体重）
              if (selectedStudent.testItems?.height && selectedStudent.testItems?.weight) {
                const bmiValue = parseFloat((selectedStudent.testItems.weight / Math.pow(selectedStudent.testItems.height / 100, 2)).toFixed(1))
                const bmiResult = itemScoresMap['bmi'] || { score: null, grade: null }

                tableData.push({
                  key: 'bmi',
                  index: index++,
                  name: '体重指数(BMI)',
                  score: bmiValue,
                  unit: 'kg/m²',
                  itemScore: bmiResult.score,
                  itemGrade: bmiResult.grade || getGradeFromScore(bmiResult.score),
                  type: 'calculated'
                })
              }

              return tableData
            })()}
            columns={[
              { title: '序号', dataIndex: 'index', width: 80, align: 'center' },
              {
                title: '测试项目',
                dataIndex: 'name',
                width: 150,
                render: (name, record) => {
                  if (record.type === 'calculated') {
                    return <span style={{ color: '#722ed1' }}>{name}</span>
                  }

                  // 判断该项目是否可以获得加分（根据国家标准2014年修订版）
                  const bonusItems = {
                    // 小学：1分钟跳绳（20分）
                    '一分钟跳绳': '+20分',
                    // 初中、高中：男生引体向上和1000米跑（各10分）
                    '引体向上': '+10分',
                    '1000米跑': '+10分',
                    // 初中、高中：女生1分钟仰卧起坐和800米跑（各10分）
                    '一分钟仰卧起坐': '+10分',
                    '800米跑': '+10分'
                  }
                  const bonusText = bonusItems[name]

                  return (
                    <span>
                      {name}
                      {bonusText && record.itemScore > 100 && (
                        <span style={{
                          marginLeft: 4,
                          fontSize: 11,
                          color: '#52c41a',
                          fontWeight: 'bold'
                        }}>
                          {bonusText}
                        </span>
                      )}
                    </span>
                  )
                }
              },
              {
                title: '成绩', dataIndex: 'score', width: 150, align: 'center',
                render: (score, record) => {
                  if (!score) {
                    return <span style={{ color: '#999' }}>未测试</span>
                  }

                  // 时间类型项目格式化显示
                  const timeItems = ['run50m8x', 'run800m', 'run1000m']
                  if (timeItems.includes(record.key) && typeof score === 'number') {
                    // 将 1.36 格式化为 1'36"
                    const minutes = Math.floor(score)
                    const seconds = Math.round((score - minutes) * 100)
                    return (
                      <span style={{ color: '#1890ff', fontWeight: 'bold' }}>
                        {minutes}'{seconds.toString().padStart(2, '0')}"
                      </span>
                    )
                  }

                  return (
                    <span style={{ color: '#1890ff', fontWeight: 'bold' }}>
                      {score} {record.unit}
                    </span>
                  )
                }
              },
              {
                title: '得分',
                dataIndex: 'itemScore',
                width: 100,
                align: 'center',
                render: (score, record) => (
                  <span style={{
                    color: score >= 100 ? '#ff4d4f' : score !== null ? '#52c41a' : '#999',
                    fontWeight: score !== null ? 'bold' : 'normal'
                  }}>
                    {score !== null ? score : '--'}
                  </span>
                )
              },
              {
                title: '等级',
                dataIndex: 'itemGrade',
                width: 100,
                align: 'center',
                render: (grade, record) => (
                  <span style={{
                    color: grade === '优秀' ? '#52c41a' : grade === '良好' ? '#1890ff' : grade === '及格' ? '#faad14' : '#999',
                    fontWeight: grade ? 'bold' : 'normal'
                  }}>
                    {grade || '--'}
                  </span>
                )
              }
            ]}
            pagination={false}
            scroll={{ y: 'calc(100% - 55px)' }}
            locale={{ emptyText: '该年级暂无测试项目配置' }}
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
          <Form.Item name="studentSearch" style={{ marginBottom: 0 }}>
            <Input placeholder="姓名/学籍号" allowClear style={{ width: 200 }} onPressEnter={handleSearch} />
          </Form.Item>
          <Form.Item shouldUpdate style={{ marginBottom: 0 }}>
            <Checkbox
              checked={filters.untestedOnly}
              onChange={(e) => {
                const checked = e.target.checked
                const newFilters = { ...filters, untestedOnly: checked }
                setFilters(newFilters)
                loadStudents({ page: 1, ...newFilters })
              }}
            >
              仅显示未测学生
            </Checkbox>
          </Form.Item>
          <Button type="primary" icon={<SearchOutlined />} onClick={handleSearch} loading={students.loading}>搜索</Button>
          <Button icon={<ReloadOutlined />} onClick={handleReset}>重置</Button>
          <Divider type="vertical" />
          <AcademicYearSelector
            value={currentYear || undefined}
            onChange={(value) => {
              setTemporaryYear(value)
              loadStudents({ page: 1 })
            }}
            showAllOption={false}
            allowClear={false}
            style={{ width: 140 }}
          />
          {isUsingTempYear && (
            <span style={{
              padding: '2px 8px',
              background: '#fff7e6',
              border: '1px solid #ffd591',
              borderRadius: 4,
              fontSize: 12,
              color: '#d46b08'
            }}>
              临时切换
            </span>
          )}
          <div style={{ flex: 1 }} />
          <PhysicalTestImportExport onImportComplete={handleImportComplete} />
          <Button icon={<ExportOutlined />} onClick={handleExport}>导出</Button>
          <Popconfirm
            title="确认清空成绩？"
            description={
              <div>
                <div>此操作将清空当前视图下所有学生的体测记录</div>
                <div style={{ color: '#ff4d4f', marginTop: 4 }}>此操作不可恢复，请谨慎操作！</div>
              </div>
            }
            onConfirm={handleClearScores}
            okText="确认清空"
            cancelText="取消"
            okButtonProps={{ danger: true }}
          >
            <Button danger icon={<DeleteOutlined />}>清空成绩</Button>
          </Popconfirm>
        </Form>
      </Card>

      {/* 左右分屏内容区 */}
      <div ref={containerRef} style={{ flex: 1, display: 'flex', minHeight: 0, gap: 8 }}>
        {/* 最左侧：年级班级树 + 统计面板 */}
        <div style={{ width: 180, display: 'flex', flexDirection: 'column', flexShrink: 0 }}>
          <Card
            size="small"
            title="年级/班级"
            style={{ flex: 1, display: 'flex', flexDirection: 'column', marginBottom: 8 }}
            styles={{ body: { flex: 1, padding: '8px', overflow: 'auto' } }}
          >
            <Tree
              showLine
              switcherIcon={<DownOutlined />}
              treeData={gradeClassTreeData}
              expandedKeys={expandedKeys}
              selectedKeys={selectedClassKey ? [selectedClassKey] : ['all_students']}
              onSelect={handleTreeSelect}
              onExpand={handleTreeExpand}
            />
          </Card>

          {/* 统计面板 */}
          {currentStatistics && (
            <Card
              size="small"
              title={<span style={{ fontSize: 13 }}>📊 {currentStatistics.title}</span>}
              style={{ flexShrink: 0 }}
              styles={{ body: { padding: '12px' } }}
            >
              <Row gutter={[8, 8]} justify="center">
                <Col span={12}>
                  <div style={{ textAlign: 'center' }}>
                    <Statistic
                      title={<span style={{ fontSize: 11 }}>总人数</span>}
                      value={currentStatistics.total}
                      valueStyle={{ fontSize: 16, color: '#1890ff' }}
                    />
                  </div>
                </Col>
                <Col span={12}>
                  <div style={{ textAlign: 'center' }}>
                    <Statistic
                      title={<span style={{ fontSize: 11 }}>已测</span>}
                      value={currentStatistics.tested}
                      valueStyle={{ fontSize: 16, color: '#52c41a' }}
                    />
                  </div>
                </Col>
                <Col span={12}>
                  <div style={{ textAlign: 'center' }}>
                    <Statistic
                      title={<span style={{ fontSize: 11 }}>优秀率</span>}
                      value={currentStatistics.excellentRate}
                      suffix="%"
                      valueStyle={{ fontSize: 16, color: '#ff4d4f' }}
                    />
                  </div>
                </Col>
                <Col span={12}>
                  <div style={{ textAlign: 'center' }}>
                    <Statistic
                      title={<span style={{ fontSize: 11 }}>良好率</span>}
                      value={currentStatistics.goodRate}
                      suffix="%"
                      valueStyle={{ fontSize: 16, color: '#1890ff' }}
                    />
                  </div>
                </Col>
              </Row>
            </Card>
          )}
        </div>

        {/* 中间：学生列表 */}
        <div style={{ width: 300, flexShrink: 0, display: 'flex', flexDirection: 'column' }}>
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
                showSizeChanger: false,
                showTotal: (total, range) => `${range[0]}-${range[1]} / ${total}`,
                size: 'small',
                showLessItems: true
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

        {/* 分隔线 */}
        <div style={{ width: 1, backgroundColor: '#f0f0f0', flexShrink: 0 }} />

        {/* 右侧：成绩详情 */}
        <div style={{ flex: 1, minWidth: 400 }}>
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
