import React, { useState, useMemo, useCallback, useRef, useEffect } from 'react'
import { Table, Button, Modal, Form, Input, Select, message, Space, Typography, DatePicker, Card, Row, Col, Divider, Checkbox, Empty, Tree, Statistic, Popconfirm } from 'antd'
import { EditOutlined, SearchOutlined, ExportOutlined, UserOutlined, ReloadOutlined, DownOutlined, CheckCircleOutlined, ClockCircleOutlined, TrophyOutlined, TeamOutlined, LikeOutlined, DeleteOutlined } from '@ant-design/icons'
import { useSelector, useDispatch } from 'react-redux'
import { updateTestRecord, createTestRecord, batchImportRecords, fetchTestRecords, setTestRecords } from '../../store/physicalTestSlice'
import { fetchStudents, fetchClasses } from '../../store/dataSlice'
import { getTestItemsForGrade } from '../../utils/gradeStageMapping'
import { calculateAllScores, calculateItemScore } from '../../utils/scoringCalculator'
import { getScoringStandards } from '../../services/scoringService'
import { academicService } from '../../services/academic'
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
  
  // 评分标准缓存
  const [scoringStandards, setScoringStandards] = useState({})

  const dispatch = useDispatch()
  const { testRecords } = useSelector(state => state.physicalTest)
  const { students, classes, schoolInfo = {} } = useSelector(state => state.data)

  // 加载学生数据 - 服务端分页
  const loadStudents = useCallback((params = {}) => {
    const queryParams = {
      page: params.page || pagination.current,
      page_size: params.pageSize || pagination.pageSize,
    }
    
    // 添加筛选条件 - 使用 'in' 检查参数是否存在，而不是检查值是否为真
    // 这样可以正确处理空字符串的情况（清除筛选）
    const grade = 'grade' in params ? params.grade : filters.grade
    const class_code = 'class_code' in params ? params.class_code : filters.class_code
    const search = 'search' in params ? params.search : filters.search
    
    if (grade) {
      queryParams.grade = grade
    }
    if (class_code) {
      queryParams.class_code = class_code
    }
    if (search) {
      queryParams.search = search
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

  // 加载体测统计数据 - 从后端API获取
  const loadTestStatistics = useCallback(async (gradeFilter = '', classCodeFilter = '') => {
    try {
      const params = new URLSearchParams()
      if (gradeFilter) params.append('grade', gradeFilter)
      if (classCodeFilter) params.append('class_code', classCodeFilter)
      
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
  }, [])

  // 加载体测记录 - 加载所有记录（分页加载）
  const loadTestRecords = useCallback(async () => {
    try {
      console.log('开始加载体测记录...')
      
      // 首先获取第一页，了解总数
      const firstPageResult = await dispatch(fetchTestRecords({ page: 1, page_size: 100 })).unwrap()
      console.log('第一页加载完成:', firstPageResult.total, '条记录')
      
      let allRecords = [...(firstPageResult.items || [])]
      
      // 如果总数超过100，继续加载剩余页
      if (firstPageResult.total > 100) {
        const totalPages = Math.ceil(firstPageResult.total / 100)
        console.log('需要加载', totalPages, '页')
        
        // 并行加载剩余页
        const promises = []
        for (let page = 2; page <= totalPages; page++) {
          promises.push(
            fetch(`/api/sports/tests?page=${page}&page_size=100`, {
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
        results.forEach((result, index) => {
          if (result.items) {
            console.log('第', index + 2, '页加载了', result.items.length, '条记录')
            allRecords.push(...result.items)
          }
        })
      }
      
      // 更新Redux store中的记录
      dispatch(setTestRecords(allRecords))
      console.log('✅ 体测记录加载完成，总数:', allRecords.length)
    } catch (error) {
      console.error('❌ 加载体测记录失败:', error)
    }
  }, [dispatch])

  // 加载班级列表（用于筛选下拉框）
  useEffect(() => {
    // 检查是否有 token，如果没有则不加载数据
    const token = localStorage.getItem('access_token')
    if (!token) {
      console.warn('未找到 access_token，跳过数据加载')
      return
    }
    
    dispatch(fetchClasses({ page_size: 100 }))
    loadStudents({ page: 1 })
    loadTestRecords()
    loadTestStatistics() // 加载全局统计
    
    // 加载学生统计信息（获取年级和班级人数）
    academicService.students.getStatistics()
      .then(response => {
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
  }, [dispatch])
  
  // 当选中学生时，加载该学生的评分标准
  useEffect(() => {
    console.log('=== useEffect 触发 ===')
    console.log('selectedStudent:', selectedStudent)
    
    if (selectedStudent && selectedStudent.grade) {
      const key = `${selectedStudent.grade}_${selectedStudent.gender === 'male' ? '男' : '女'}`
      
      console.log('=== 检查是否需要加载评分标准 ===')
      console.log('学生年级:', selectedStudent.grade)
      console.log('学生性别:', selectedStudent.gender)
      console.log('查找key:', key)
      
      // 总是尝试加载（如果已经有了，API 可以返回缓存）
      console.log('开始加载评分标准...')
      getScoringStandards(selectedStudent.grade, selectedStudent.gender)
        .then(standards => {
          console.log('评分标准加载成功:', standards)
          console.log('standards keys:', standards ? Object.keys(standards) : 'null')
          setScoringStandards(prev => {
            const newStandards = {
              ...prev,
              [key]: standards
            }
            console.log('更新后的scoringStandards:', newStandards)
            return newStandards
          })
        })
        .catch(error => {
          console.error('加载评分标准失败:', error)
        })
    } else {
      console.log('selectedStudent 或 grade 不存在，跳过加载')
    }
  }, [selectedStudent?.id, selectedStudent?.grade, selectedStudent?.gender])

  // 处理导入完成 - 导入已在 PhysicalTestImportExport 组件中完成，这里只需刷新数据
  const handleImportComplete = useCallback((result) => {
    console.log('handleImportComplete 被调用，导入结果:', result)
    
    // result 是导入结果对象，包含 success, updated, failed 等统计信息
    // 导入已经在 PhysicalTestImportExport 组件中完成，这里只需要刷新数据
    
    if (result && (result.success > 0 || result.updated > 0)) {
      console.log('导入成功，重新加载数据')
      // 重新加载体测记录和学生列表
      loadTestRecords()
      loadStudents({ page: 1 })
    }
  }, [loadTestRecords, loadStudents])

  // 同步学生数据和体测记录
  const synchronizedData = useMemo(() => {
    console.log('=== 同步学生和体测数据 ===')
    console.log('体测记录数量:', testRecords.items?.length || 0)
    console.log('学生数量:', students.items?.length || 0)
    
    // 使用 student_id 作为主键进行匹配
    const testRecordsMap = new Map()
    ;(testRecords.items || []).forEach(record => {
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
        
        console.log('添加体测记录到Map:', studentId, '测试项目:', testItems)
        testRecordsMap.set(studentId, {
          ...record,
          testItems: testItems
        })
      }
    })
    
    console.log('体测记录Map大小:', testRecordsMap.size)
    
    const result = (students.items || []).map(student => {
      const educationId = student.education_id || student.educationId || student.student_no
      const studentName = student.real_name || student.name || student.studentName
      const className = student.class_name || student.className || ''
      const grade = student.grade || ''
      
      // 使用 student.id (数据库ID) 匹配体测记录
      const existingRecord = testRecordsMap.get(student.id)
      
      if (existingRecord) {
        console.log('✓ 找到体测记录:', studentName, student.id, '成绩项数:', Object.keys(existingRecord.testItems).length)
        
        return {
          id: student.id,
          educationId,
          studentName,
          gender: student.gender,
          grade,
          className,
          classCode: student.class_code,
          testDate: existingRecord.test_date || '',
          testItems: existingRecord.testItems,
          totalScore: existingRecord.total_score || 0,
          gradeLevel: existingRecord.grade || '',
          studentStatus: existingRecord.student_status || '正常',
          remark: existingRecord.test_notes || ''
        }
      } else {
        return {
          id: student.id,
          educationId,
          studentName,
          gender: student.gender,
          grade,
          className,
          classCode: student.class_code,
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
    console.log('同步完成: 总学生数', result.length, '有体测记录', withRecords)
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
    ;(classes.items || []).forEach(cls => {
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
      const count = gradeStudentCounts[gradeName]
      return {
        ...gradeNode,
        title: count ? `${gradeName} (${count}人)` : gradeName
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
      search: values.studentSearch || ''
    }
    setFilters(newFilters)
    loadStudents({ page: 1, ...newFilters })
  }

  const handleReset = () => {
    searchForm.resetFields()
    setFilters({ grade: '', class_code: '', search: '' })
    setSelectedStudent(null)
    setSelectedClassKey(null)
    setExpandedKeys([])
    loadStudents({ page: 1, grade: '', class_code: '', search: '' })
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
    
    // 获取该学生的评分标准
    const key = `${selectedStudent.grade}_${selectedStudent.gender === 'male' ? '男' : '女'}`
    const standards = scoringStandards[key] || null
    
    console.log('=== 评分标准检查 ===')
    console.log('查找key:', key)
    console.log('scoringStandards对象:', scoringStandards)
    console.log('找到的standards:', standards)
    console.log('standards类型:', typeof standards, Array.isArray(standards) ? '是数组' : '不是数组')
    if (standards) {
      console.log('standards keys:', Object.keys(standards))
    }
    
    // 计算所有得分和等级
    const scoreResults = calculateAllScores(
      selectedStudent.testItems || {},
      selectedStudent.grade,
      selectedStudent.gender,
      standards  // 传入评分标准
    )
    
    console.log('渲染成绩详情:', {
      学生: selectedStudent.studentName,
      年级: selectedStudent.grade,
      性别: selectedStudent.gender,
      测试项目数: testItems?.length || 0,
      成绩数据: selectedStudent.testItems,
      评分结果: scoreResults
    })
    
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
            <Col span={4}>
              <Text type="secondary">测试状态：</Text>
              <Text strong style={{ color: selectedStudent.studentStatus === '正常' ? '#52c41a' : '#1890ff' }}>
                {selectedStudent.studentStatus}
              </Text>
            </Col>
            <Col span={5}>
              <Text type="secondary">测试日期：</Text>
              <Text strong>{selectedStudent.testDate || '未测试'}</Text>
            </Col>
            <Col span={5}>
              <Text type="secondary">标准分：</Text>
              <Text strong style={{ color: '#1890ff', fontSize: 16 }}>
                {scoreResults.standardScore || '--'}
              </Text>
            </Col>
            <Col span={5}>
              <Text type="secondary">加分：</Text>
              <Text strong style={{ color: '#52c41a', fontSize: 16 }}>
                {scoreResults.bonusScore > 0 ? `+${scoreResults.bonusScore}` : (scoreResults.bonusScore === 0 ? '0' : '--')}
              </Text>
              {scoreResults.bonusScore >= 20 && (
                <Text type="secondary" style={{ fontSize: 11, marginLeft: 4 }}>
                  (满分)
                </Text>
              )}
            </Col>
            <Col span={5}>
              <Text type="secondary">综合分：</Text>
              <Text strong style={{ color: '#ff4d4f', fontSize: 18 }}>
                {scoreResults.totalScore || '--'}
              </Text>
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
            dataSource={(() => {
              // 构建数据源，只包含测试项目和BMI
              const tableData = []
              let index = 1
              
              // 1. 添加所有测试项目
              ;(testItems || []).forEach((item) => {
                const value = selectedStudent.testItems?.[item.code]
                const itemResult = scoreResults.itemScores?.[item.code] || { score: null, grade: null }
                
                tableData.push({
                  key: item.code,
                  index: index++,
                  name: item.name,
                  score: value,
                  unit: item.unit,
                  itemScore: itemResult.score,
                  itemGrade: itemResult.grade,
                  type: 'test'
                })
              })
              
              // 2. 添加BMI（如果有身高和体重）
              if (selectedStudent.testItems?.height && selectedStudent.testItems?.weight) {
                const bmiValue = parseFloat((selectedStudent.testItems.weight / Math.pow(selectedStudent.testItems.height / 100, 2)).toFixed(1))
                const bmiResult = scoreResults.itemScores?.['bmi'] || { score: null, grade: null }
                
                tableData.push({
                  key: 'bmi',
                  index: index++,
                  name: '体重指数(BMI)',
                  score: bmiValue,
                  unit: 'kg/m²',
                  itemScore: bmiResult.score,
                  itemGrade: bmiResult.grade,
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
                render: (score, record) => (
                  <span style={{ color: score ? '#1890ff' : '#999', fontWeight: score ? 'bold' : 'normal' }}>
                    {score ? `${score} ${record.unit}` : '未测试'}
                  </span>
                )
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
          <Button type="primary" icon={<SearchOutlined />} onClick={handleSearch} loading={students.loading}>搜索</Button>
          <Button icon={<ReloadOutlined />} onClick={handleReset}>重置</Button>
          <div style={{ flex: 1 }} />
          <PhysicalTestImportExport onImportComplete={handleImportComplete} />
          <Button icon={<ExportOutlined />}>导出</Button>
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
              <Row gutter={[8, 12]} justify="center">
                <Col span={12}>
                  <div style={{ textAlign: 'center' }}>
                    <Statistic
                      title={<span style={{ fontSize: 12 }}>总人数</span>}
                      value={currentStatistics.total}
                      prefix={<TeamOutlined />}
                      valueStyle={{ fontSize: 20, color: '#1890ff' }}
                    />
                  </div>
                </Col>
                <Col span={12}>
                  <div style={{ textAlign: 'center' }}>
                    <Statistic
                      title={<span style={{ fontSize: 12 }}>已测</span>}
                      value={currentStatistics.tested}
                      prefix={<CheckCircleOutlined />}
                      valueStyle={{ fontSize: 20, color: '#52c41a' }}
                    />
                  </div>
                </Col>
                <Col span={12}>
                  <div style={{ textAlign: 'center' }}>
                    <Statistic
                      title={<span style={{ fontSize: 12 }}>优秀率</span>}
                      value={currentStatistics.excellentRate}
                      suffix="%"
                      prefix={<TrophyOutlined />}
                      valueStyle={{ fontSize: 20, color: '#ff4d4f' }}
                    />
                  </div>
                </Col>
                <Col span={12}>
                  <div style={{ textAlign: 'center' }}>
                    <Statistic
                      title={<span style={{ fontSize: 12 }}>良好率</span>}
                      value={currentStatistics.goodRate}
                      suffix="%"
                      prefix={<LikeOutlined />}
                      valueStyle={{ fontSize: 20, color: '#1890ff' }}
                    />
                  </div>
                </Col>
              </Row>
            </Card>
          )}
        </div>

        {/* 中间：学生列表 */}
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
