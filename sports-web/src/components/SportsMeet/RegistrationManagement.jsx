import React, { useState, useEffect, useMemo } from 'react'
import { useDispatch, useSelector } from 'react-redux'
import {
  Row, Col, Card, List, Button, Checkbox, Space, Typography, message,
  Select, Tag, Spin, Empty, Badge, Input, Divider, Alert,
  Tabs, Table, Popconfirm, Modal
} from 'antd'
import { TeamOutlined, TrophyOutlined, SearchOutlined, CheckCircleOutlined, UserAddOutlined, NumberOutlined } from '@ant-design/icons'
import {
  fetchSportsMeets,
  fetchEventsV2,
  fetchRegistrations,
  batchRegistrationV2,
  setCurrentSportsMeet,
  deleteRegistrationV2,
  autoNumberAthletesV2
} from '../../store/sportsMeetSlice'
import { fetchStudents, fetchClasses } from '../../store/dataSlice'

const { Title, Text } = Typography
const { Option } = Select

const RegistrationManagement = () => {
  const dispatch = useDispatch()

  // Redux state
  const { sportsMeets, events, registrations } = useSelector(state => state.sportsMeet)
  const { students, classes } = useSelector(state => state.data)

  // Local state
  const [selectedMeetId, setSelectedMeetId] = useState(null)
  const [selectedEvent, setSelectedEvent] = useState(null)
  const [selectedGrade, setSelectedGrade] = useState(null)
  const [selectedClassId, setSelectedClassId] = useState(null)
  const [selectedStudentIds, setSelectedStudentIds] = useState([])
  const [searchText, setSearchText] = useState('')
  const [submitting, setSubmitting] = useState(false)

  // New state for Tabs
  const [activeTab, setActiveTab] = useState('list') // 'list' or 'add'

  // Grade options
  const gradeOptions = ['一年级', '二年级', '三年级', '四年级', '五年级', '六年级']

  // 查找当前运动会
  const currentMeet = useMemo(() => {
    return sportsMeets.current || (sportsMeets.items || []).find(m => m.id === selectedMeetId) || (sportsMeets.items && sportsMeets.items[0])
  }, [sportsMeets, selectedMeetId])

  // 当全局状态变化或初始加载时，同步本地 ID
  useEffect(() => {
    if (currentMeet && !selectedMeetId) {
      setSelectedMeetId(currentMeet.id)
    }
  }, [currentMeet, selectedMeetId])

  // Load sports meets on mount - 移除 status 限制，确保能看到当前已选中的运动会
  useEffect(() => {
    dispatch(fetchSportsMeets())
  }, [dispatch])

  // Load events and registrations when meet selected
  useEffect(() => {
    if (selectedMeetId) {
      dispatch(fetchEventsV2({ meetId: selectedMeetId }))
      // Load ALL registrations initially to ensure counts are correct 
      // (Optimization: In a real large app, we might pagination this or load on demand)
      dispatch(fetchRegistrations({ meetId: selectedMeetId, pageSize: 1000 }))
      const meet = sportsMeets.items?.find(m => m.id === selectedMeetId)
      if (meet) dispatch(setCurrentSportsMeet(meet))
    }
    setSelectedEvent(null)
    setSelectedStudentIds([])
    setActiveTab('list')
  }, [dispatch, selectedMeetId, sportsMeets.items])

  // Load classes when grade selected
  useEffect(() => {
    if (selectedGrade) {
      const currentYear = new Date().getFullYear()
      const academicYear = `${currentYear}-${currentYear + 1}`
      dispatch(fetchClasses({ grade: selectedGrade, academic_year: academicYear }))
    }
    setSelectedClassId(null)
  }, [dispatch, selectedGrade])

  // Load students when grade selected (Always fetch ALL students for the grade to support frontend multi-class filtering)
  useEffect(() => {
    if (selectedGrade) {
      const currentYear = new Date().getFullYear()
      const academicYear = `${currentYear}-${currentYear + 1}`
      const params = { grade: selectedGrade, page_size: 500, academic_year: academicYear } // Increased page size to cover full grade
      // Removed class_id param to fetch all students in grade
      dispatch(fetchStudents(params))
    }
  }, [dispatch, selectedGrade]) // Removed selectedClassId dependency to avoid re-fetching on filter change

  // Filtered classes (memoized)
  const filteredClasses = useMemo(() => {
    if (!selectedGrade) return []
    const classList = (classes.items || []).filter(c => c.grade === selectedGrade)
    const uniqueMap = new Map()
    classList.forEach(c => uniqueMap.set(c.id, c))
    return Array.from(uniqueMap.values())
  }, [classes.items, selectedGrade])

  // Map of eventId -> array of registered studentIds
  const eventRegistrations = useMemo(() => {
    const map = {}
      ; (registrations.items || []).forEach(reg => {
        if (reg.status === 'cancelled') return // Ignore cancelled
        if (!map[reg.event_id]) map[reg.event_id] = []
        map[reg.event_id].push(reg.student_id)
      })
    return map
  }, [registrations.items])


  // Map of eventId -> eventType
  const eventTypeMap = useMemo(() => {
    const map = {}
      ; (events.items || []).forEach(e => map[e.id] = e.event_type)
    return map
  }, [events.items])

  // Map of studentId -> INDIVIDUAL registration count
  const studentIndividualCounts = useMemo(() => {
    const map = {}
      ; (registrations.items || []).forEach(reg => {
        if (reg.status === 'cancelled') return
        const type = eventTypeMap[reg.event_id]
        if (type === 'individual') {
          map[reg.student_id] = (map[reg.student_id] || 0) + 1
        }
      })
    return map
  }, [registrations.items, eventTypeMap])

  // Current Event's Registration List (for Table)
  const currentEventRegistrations = useMemo(() => {
    if (!selectedEvent) return []
    return (registrations.items || []).filter(reg => reg.event_id === selectedEvent.id)
  }, [registrations.items, selectedEvent])

  // Filtered students for Selection List (filtering out already registered ones logic removed to allow view, but kept disable logic)
  const filteredStudents = useMemo(() => {
    let list = students.items || []

    // Search filter
    if (searchText) {
      const keyword = searchText.toLowerCase()
      list = list.filter(s =>
        s.real_name?.toLowerCase().includes(keyword) ||
        s.student_no?.toLowerCase().includes(keyword)
      )
    }

    // Gender filter is handled in canStudentRegister visual feedback, 
    // but some users prefer hiding ineligible students.
    // Keeping all visible but disabled is better for transparency.

    // Class filter (Frontend)
    if (selectedClassId && selectedClassId.length > 0) {
      // selectedClassId is an array of IDs
      list = list.filter(s => selectedClassId.includes(s.class_id))
    }

    return list
  }, [students.items, searchText, selectedClassId])

  // Check if student can register
  const canStudentRegister = (student, event) => {
    if (!event) return { canRegister: false, reason: '请选择项目' }

    if (event.gender && event.gender !== 'mixed') {
      if (student.gender !== event.gender) {
        return { canRegister: false, reason: `仅限${event.gender === 'male' ? '男' : '女'}生` }
      }
    }

    const registered = eventRegistrations[event.id]?.includes(student.id)
    if (registered) {
      return { canRegister: false, reason: '已报名此项' }
    }

    // Check max events limit (ONLY for individual events)
    const currentMeet = sportsMeets.items?.find(m => m.id === selectedMeetId)
    const maxEvents = currentMeet?.max_events_per_student
    if (maxEvents > 0 && event.event_type === 'individual') {
      const currentCount = studentIndividualCounts[student.id] || 0
      if (currentCount >= maxEvents) {
        return { canRegister: false, reason: `已报${currentCount}项(限${maxEvents}项)` }
      }
    }

    return { canRegister: true, reason: '' }
  }

  const handleStudentCheck = (studentId, checked) => {
    if (checked) {
      setSelectedStudentIds(prev => [...prev, studentId])
    } else {
      setSelectedStudentIds(prev => prev.filter(id => id !== studentId))
    }
  }

  const handleSelectAll = (checked) => {
    if (checked) {
      const canRegisterIds = filteredStudents
        .filter(s => canStudentRegister(s, selectedEvent).canRegister)
        .map(s => s.id)
      setSelectedStudentIds(canRegisterIds)
    } else {
      setSelectedStudentIds([])
    }
  }

  const handleBatchRegister = async () => {
    if (!selectedMeetId || !selectedEvent || selectedStudentIds.length === 0) {
      message.warning('请选择项目和学生')
      return
    }

    setSubmitting(true)
    try {
      const batchData = {
        sports_meet_id: selectedMeetId,
        event_id: selectedEvent.id,
        registrations: selectedStudentIds.map(studentId => ({
          student_id: studentId
        }))
      }

      const result = await dispatch(batchRegistrationV2(batchData)).unwrap()

      if (result.failed_count > 0) {
        // Show detailed error
        const errorContent = (
          <div>
            <p>成功报名: {result.success_count} 人</p>
            <p style={{ color: 'red' }}>失败: {result.failed_count} 人</p>
            <div style={{ maxHeight: 200, overflow: 'auto', background: '#f5f5f5', padding: 8 }}>
              {result.errors.map((err, idx) => (
                <div key={idx} style={{ marginBottom: 4 }}>
                  <Text type="danger">{err.error}</Text>
                  <div style={{ fontSize: 10, color: '#999' }}>学生: {err.data}</div>
                </div>
              ))}
            </div>
          </div>
        )

        Modal.warning({
          title: '批量报名有未成功项',
          content: errorContent,
          width: 500
        })
      } else {
        message.success(`成功报名 ${result.success_count} 人`)
      }

      // Refresh registrations and switch to list view
      dispatch(fetchRegistrations({ meetId: selectedMeetId, pageSize: 1000 }))
      setSelectedStudentIds([])
      if (result.success_count > 0) {
        setActiveTab('list')
      }
    } catch (error) {
      console.error('批量报名失败:', error)
      message.error('批量报名失败: ' + (error.message || error))
    } finally {
      setSubmitting(false)
    }
  }

  // Handle Cancel Registration
  const handleDeleteRegistration = async (record) => {
    try {
      await dispatch(deleteRegistrationV2(record.id)).unwrap()
      message.success('已取消报名')
      // No need to fetch again if reducer handles store update (which I added).
    } catch (error) {
      message.error('取消失败: ' + error.message)
    }
  }

  const resultColumns = [
    {
      title: '姓名',
      dataIndex: 'student_name',
      key: 'student_name',
      width: 100,
    },
    {
      title: '编号',
      dataIndex: 'athlete_number',
      key: 'athlete_number',
      width: 100,
      render: text => text ? <Tag color="geekblue">{text}</Tag> : '-'
    },
    {
      title: '年级',
      dataIndex: 'grade',
      key: 'grade',
      width: 100,
    },
    {
      title: '班级',
      dataIndex: 'class_name',
      key: 'class_name',
      width: 120,
      render: (text, record) => record.class_name || `${record.grade || ''}${record.class_name || ''}`
    },
    {
      title: '性别',
      dataIndex: 'gender',
      key: 'gender',
      width: 80,
      render: text => text === 'male' ? <Tag color="blue">男</Tag> : <Tag color="pink">女</Tag>
    },
    {
      title: '报名时间',
      dataIndex: 'created_at',
      key: 'created_at',
      width: 150,
      render: text => text ? new Date(text).toLocaleString() : '-'
    },
    {
      title: '操作',
      key: 'action',
      render: (_, record) => (
        <Popconfirm
          title="确定取消该学生的报名吗?"
          onConfirm={() => handleDeleteRegistration(record)}
          okText="确定"
          cancelText="取消"
        >
          <Button type="link" danger size="small">
            取消报名
          </Button>
        </Popconfirm>
      ),
    },
  ];

  const selectableCount = filteredStudents.filter(s => canStudentRegister(s, selectedEvent).canRegister).length

  // Tab items configuration
  const tabItems = [
    {
      key: 'list',
      label: (
        <span>
          <TeamOutlined /> 已报名单
          <Badge count={currentEventRegistrations.length} style={{ marginLeft: 8, backgroundColor: '#52c41a' }} />
        </span>
      ),
      children: (
        <Table
          dataSource={currentEventRegistrations}
          columns={resultColumns}
          rowKey="id"
          size="small"
          pagination={{ pageSize: 20 }}
          locale={{ emptyText: <Empty description="暂无报名记录，请切换到【报名录入】添加" /> }}
        />
      )
    },
    {
      key: 'add',
      label: (
        <span>
          <UserAddOutlined /> 报名录入
        </span>
      ),
      children: (
        <>
          {/* Filtering Area */}
          <Space style={{ marginBottom: 16 }} wrap>
            <Select
              placeholder="选择年级"
              style={{ width: 120 }}
              value={selectedGrade}
              onChange={setSelectedGrade}
              allowClear
            >
              {gradeOptions.map(g => <Option key={g} value={g}>{g}</Option>)}
            </Select>
            <Select
              mode="multiple"
              placeholder="选择班级 (可多选)"
              style={{ minWidth: 200, maxWidth: 400 }}
              value={selectedClassId} // This is actually Class IDs array now or null
              onChange={setSelectedClassId}
              disabled={!selectedGrade}
              allowClear
              maxTagCount="responsive"
            >
              {filteredClasses.map(c => (
                <Option key={c.id} value={c.id}>{c.class_name}</Option>
              ))}
            </Select>
            <Input
              placeholder="搜索姓名/学号"
              prefix={<SearchOutlined />}
              style={{ width: 180 }}
              value={searchText}
              onChange={e => setSearchText(e.target.value)}
              allowClear
            />
            <Checkbox
              checked={selectedStudentIds.length === selectableCount && selectableCount > 0}
              indeterminate={selectedStudentIds.length > 0 && selectedStudentIds.length < selectableCount}
              onChange={e => handleSelectAll(e.target.checked)}
              disabled={selectableCount === 0}
            >
              全选当前显示 ({selectableCount})
            </Checkbox>
            {selectedStudentIds.length > 0 && (
              <Button
                type="primary"
                onClick={handleBatchRegister}
                loading={submitting}
              >
                提交 ({selectedStudentIds.length})
              </Button>
            )}
          </Space>

          <Divider style={{ margin: '8px 0' }} />

          {/* Student Grid - Grouped by Class */}
          {students.loading ? (
            <div style={{ textAlign: 'center', padding: 50 }}><Spin /></div>
          ) : !selectedGrade ? (
            <Alert message="请先选择年级以加载学生列表" type="info" showIcon />
          ) : filteredStudents.length === 0 ? (
            <Empty description="没有找到学生" />
          ) : (
            <div style={{ maxHeight: 400, overflow: 'auto', paddingRight: 8 }}>
              {Object.entries(
                filteredStudents.reduce((acc, student) => {
                  const className = student.class_name || '未分配班级';
                  if (!acc[className]) acc[className] = [];
                  acc[className].push(student);
                  return acc;
                }, {})
              ).sort((a, b) => a[0].localeCompare(b[0], 'zh-CN')).map(([className, studentsInClass]) => (
                <div key={className} style={{ marginBottom: 24 }}>
                  <div style={{
                    marginBottom: 12,
                    padding: '4px 12px',
                    background: '#f0f5ff',
                    borderLeft: '4px solid #1890ff',
                    fontWeight: 'bold',
                    display: 'flex',
                    justifyContent: 'space-between',
                    alignItems: 'center'
                  }}>
                    <span>{className} <span style={{ fontWeight: 'normal', color: '#666', fontSize: '0.9em' }}>({studentsInClass.length}人)</span></span>
                  </div>
                  <Row gutter={[8, 8]}>
                    {studentsInClass.map(student => {
                      const { canRegister, reason } = canStudentRegister(student, selectedEvent)
                      const isChecked = selectedStudentIds.includes(student.id)

                      return (
                        <Col key={student.id} span={6} xxl={4}>
                          <Card
                            size="small"
                            hoverable={canRegister}
                            style={{
                              opacity: canRegister ? 1 : 0.6,
                              backgroundColor: isChecked ? '#e6f7ff' : canRegister ? '#fff' : '#f5f5f5',
                              cursor: canRegister ? 'pointer' : 'not-allowed',
                              borderColor: isChecked ? '#1890ff' : '#f0f0f0'
                            }}
                            onClick={() => canRegister && handleStudentCheck(student.id, !isChecked)}
                          >
                            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                              <div style={{ display: 'flex', alignItems: 'center', overflow: 'hidden' }}>
                                <Checkbox
                                  checked={isChecked}
                                  disabled={!canRegister}
                                  style={{ marginRight: 8 }}
                                />
                                <div style={{ overflow: 'hidden' }}>
                                  <div style={{ fontWeight: 'bold', whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>{student.real_name}</div>
                                  <div style={{ fontSize: 10, color: '#999' }}>{student.student_no}</div>
                                </div>
                              </div>
                              <Tag color={student.gender === 'male' ? 'blue' : 'pink'} style={{ marginRight: 0 }}>
                                {student.gender === 'male' ? '男' : '女'}
                              </Tag>
                            </div>
                            {!canRegister && (
                              <div style={{ marginTop: 4, fontSize: 10, color: '#ff4d4f', textAlign: 'center' }}>
                                {reason}
                              </div>
                            )}
                          </Card>
                        </Col>
                      )
                    })}
                  </Row>
                </div>
              ))}
            </div>
          )}
        </>
      )
    }
  ]

  return (
    <div style={{ padding: 24, height: '100%' }}>
      <Card size="small" style={{ marginBottom: 16 }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <Space size="large">
            <div>
              <div style={{ marginBottom: 24 }}>
                <Title level={2} style={{ margin: 0 }}>报名管理</Title>
                <Text type="secondary" style={{ fontSize: 16 }}>
                  {currentMeet?.name || '正在加载运动会...'}
                </Text>
              </div>
            </div>
            {selectedMeetId && (
              <Tag color="blue" style={{ marginTop: 20 }}>
                共 {events.items?.length || 0} 个项目 | 已报名 {registrations.items?.length || 0} 人次
              </Tag>
            )}
          </Space>

          {selectedMeetId && (
            <Popconfirm
              title="确定要对所有运动员进行自动编号吗？"
              description={
                <div>
                  <p>将按照以下规则重新生成编号：</p>
                  <p>年级(1位) + 班级(1位) + 性别(A/B) + 序号(01-99)</p>
                  <p style={{ color: 'red' }}>注意：这会覆盖现有的编号！</p>
                </div>
              }
              onConfirm={async () => {
                const hide = message.loading('正在生成编号...', 0)
                try {
                  const result = await dispatch(autoNumberAthletesV2(selectedMeetId)).unwrap()
                  hide()
                  message.success(result.message)
                  // 刷新列表
                  dispatch(fetchRegistrations({ meetId: selectedMeetId, pageSize: 1000 }))
                } catch (error) {
                  hide()
                  message.error('生成编号失败: ' + error.message)
                }
              }}
              okText="生成"
              cancelText="取消"
            >
              <Button icon={<NumberOutlined />}>
                运动员编号
              </Button>
            </Popconfirm>
          )}
        </div>
      </Card>

      {!selectedMeetId ? (
        <Empty description="请先选择一个运动会" style={{ marginTop: 100 }} />
      ) : (
        <Row gutter={16} style={{ height: 'calc(100% - 80px)' }}>
          {/* Left: Events List */}
          <Col span={6}>
            <Card
              title={<><TrophyOutlined /> 比赛项目</>}
              size="small"
              style={{ height: '100%' }}
              bodyStyle={{ height: 'calc(100% - 48px)', overflow: 'auto', padding: 0 }}
            >
              {events.loading ? (
                <div style={{ textAlign: 'center', padding: 50 }}><Spin /></div>
              ) : (
                <List
                  dataSource={events.items || []}
                  renderItem={event => {
                    const regCount = eventRegistrations[event.id]?.length || 0
                    const isSelected = selectedEvent?.id === event.id
                    return (
                      <List.Item
                        onClick={() => {
                          setSelectedEvent(event)
                          setSelectedStudentIds([])
                          // Don't auto-switch tabs, let user stay in context
                        }}
                        style={{
                          cursor: 'pointer',
                          padding: '12px 16px',
                          backgroundColor: isSelected ? '#e6f7ff' : 'transparent',
                          borderLeft: isSelected ? '3px solid #1890ff' : '3px solid transparent'
                        }}
                      >
                        <div style={{ width: '100%' }}>
                          <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                            <Text strong={isSelected}>{event.name}</Text>
                            <Tag color={event.gender === 'male' ? 'blue' : event.gender === 'female' ? 'pink' : 'green'}>
                              {event.gender === 'male' ? '男' : event.gender === 'female' ? '女' : '男女'}
                            </Tag>
                          </div>
                          <div style={{ marginTop: 4 }}>
                            <Text type="secondary" style={{ fontSize: 12 }}>
                              已报名: {regCount}
                              {event.max_participants && ` / ${event.max_participants}`}
                            </Text>
                          </div>
                        </div>
                      </List.Item>
                    )
                  }}
                />
              )}
            </Card>
          </Col>

          {/* Right: Management Area (Tabs) */}
          <Col span={18}>
            <Card
              size="small"
              style={{ height: '100%' }}
              bodyStyle={{ height: '100%', padding: '0 12px' }}
            >
              {!selectedEvent ? (
                <Empty description="请先在左侧选择一个项目" style={{ marginTop: 80 }} />
              ) : (
                <Tabs
                  activeKey={activeTab}
                  onChange={setActiveTab}
                  items={tabItems}
                  style={{ height: '100%' }}
                />
              )}
            </Card>
          </Col>
        </Row>
      )}
    </div>
  )
}

export default RegistrationManagement