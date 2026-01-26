
import React, { useState, useEffect, useMemo } from 'react'
import { Card, Table, Button, Modal, Form, Select, Space, Typography, message, Calendar, Tabs, Row, Col, Tag } from 'antd'
import { EditOutlined, DeleteOutlined, PlusOutlined, CalendarOutlined, SettingOutlined } from '@ant-design/icons'
import { useSelector, useDispatch } from 'react-redux'
import {
  addSchedule,
  updateSchedule,
  deleteSchedule,
  setVenues,
  setReferees,
  fetchSportsMeets,
  fetchEventsV2,
  fetchRegistrations,
  fetchSchedulesV2,
  batchCreateSchedulesV2,
  batchDeleteSchedulesV2,
  fetchVenuesV2
} from '../../store/sportsMeetSlice'
import SchedulingConfiguration from './SchedulingConfiguration'
import StartListPrintView from './StartListPrintView'
import MasterSchedulePrintView from './MasterSchedulePrintView'
import { aggregateSchedules, formatGrade } from '../../utils/sportsMeetUtils'
import { performAutoSchedule } from './AutoScheduler.jsx'
import useSchedulingConfig from '../../hooks/useSchedulingConfig'
import GroupModal from './GroupModal.jsx'
import AutoGenerateModal from './Schedule/AutoGenerateModal'

const { Title, Text } = Typography
const { Option } = Select

const SportsMeetScheduling = () => {
  const dispatch = useDispatch()
  const [form] = Form.useForm()

  // --- Global State via Redux ---
  const { sportsMeets, events, schedules, registrations, referees, venues } = useSelector(state => state.sportsMeet || {})

  const currentMeet = (sportsMeets?.items || [])[0]
  const currentMeetId = currentMeet?.id

  // --- Local UI State ---
  const [activeView, setActiveView] = useState('table')
  const [isModalVisible, setIsModalVisible] = useState(false)
  const [isConfigModalVisible, setIsConfigModalVisible] = useState(false)

  // Selection & Editing
  const [selectedRowKeys, setSelectedRowKeys] = useState([]) // Stores Group Keys (_generatedKey)
  const [editingGroup, setEditingGroup] = useState(null) // Stores the full Group Object being edited

  // V2 Integration: Auto Generation State
  const [autoGenVisible, setAutoGenVisible] = useState(false);
  const [autoGenEventId, setAutoGenEventId] = useState(null);

  // Persisted Config
  const [schedulingConfig, setSchedulingConfig] = useSchedulingConfig(currentMeetId)

  // --- Derived Data (The "Brain" of the Display) ---

  // 1. Raw Data Source
  const rawSchedules = useMemo(() => schedules?.items || [], [schedules])

  // 2. Aggregated Data (Source of Truth for Table)
  // This ensures we ALWAYS see grouped rows (e.g., "Grade 3 Men 100m") instead of scattered fragments.
  const aggregatedDataSource = useMemo(() => {
    return aggregateSchedules(rawSchedules)
  }, [rawSchedules])


  // 3. Print Data Source
  // If selection exists, find the raw items belonging to those groups.
  // If no selection, use all raw items.
  const printDataSource = useMemo(() => {
    if (selectedRowKeys.length > 0) {
      // Find the groups currectly selected
      const selectedGroups = aggregatedDataSource.filter(g => selectedRowKeys.includes(g._generatedKey))
      // Flatten their children to get back the Raw Items (StartListPrintView will re-aggregate them safely)
      return selectedGroups.flatMap(g => g.childrenSchedules || [])
    }
    return rawSchedules
  }, [selectedRowKeys, aggregatedDataSource, rawSchedules])


  // --- Infrastructure Lookups ---
  const sportsMeetMap = useMemo(() => {
    const map = {}
      ; (sportsMeets?.items || []).forEach(item => map[item.id] = item)
    return map
  }, [sportsMeets])

  const eventMap = useMemo(() => {
    const map = {}
      ; (events?.items || []).forEach(item => map[item.id] = item)
    return map
  }, [events])


  // --- Initialization ---
  useEffect(() => {
    dispatch(fetchSportsMeets())
  }, [dispatch])

  useEffect(() => {
    const meet = (sportsMeets?.items || [])[0]
    if (meet) {
      dispatch(fetchEventsV2({ meetId: meet.id }))
      dispatch(fetchRegistrations({ meetId: meet.id, pageSize: 500 })) // Limit page size to avoid 422 error
      dispatch(fetchSchedulesV2({ meetId: meet.id, pageSize: 1000 })) // Fetch ALL schedules for timeline view
      dispatch(fetchVenuesV2({ meetId: meet.id }))
    }
    // Init Mocks if empty
    if ((venues?.items || []).length === 0) {
      dispatch(setVenues([
        { id: '1', name: '田径场1号跑道', type: 'track', capacity: 8 },
        { id: '2', name: '田径场2号跑道', type: 'track', capacity: 8 },
        { id: '3', name: '跳远沙坑', type: 'field', capacity: 1 },
        { id: '4', name: '铅球场地', type: 'field', capacity: 1 },
        { id: '5', name: '篮球场1', type: 'court', capacity: 2 },
      ]))
    }
    if ((referees?.items || []).length === 0) {
      dispatch(setReferees([
        { id: '1', name: '张三', position: '主裁判' },
        { id: '2', name: '李四', position: '副裁判' }
      ]))
    }
  }, [dispatch, sportsMeets?.items])


  // --- Handlers: Actions ---

  // 1. Delete (Single or Batch)
  // Fixes "Progressive Delete" bug by deleting ALL children of a group.
  const handleDeleteGroup = (record) => {
    const childIds = (record.childrenSchedules || []).map(c => c.id).filter(Boolean)
    if (childIds.length === 0) childIds.push(record.id) // Fallback

    Modal.confirm({
      title: '确认删除',
      content: `确定要删除 "${record.grade || ''}${record.gender || ''}${record.eventName}" 及其关联的 ${childIds.length} 个分组/赛程吗？`,
      okType: 'danger',
      onOk: () => performBatchDelete(childIds)
    })
  }

  const handleBatchDeleteSelection = () => {
    if (selectedRowKeys.length === 0) return

    // Convert selected GroupKeys to Raw IDs
    const allChildIds = []
    selectedRowKeys.forEach(key => {
      const group = aggregatedDataSource.find(g => g._generatedKey === key)
      if (group && group.childrenSchedules) {
        group.childrenSchedules.forEach(c => allChildIds.push(c.id))
      }
    })

    Modal.confirm({
      title: '确认批量删除',
      content: `确定要删除选中的 ${selectedRowKeys.length} 个项目 (共包含 ${allChildIds.length} 个具体赛程) 吗？`,
      okType: 'danger',
      onOk: () => performBatchDelete(allChildIds)
    })
  }

  const performBatchDelete = (ids) => {
    dispatch(batchDeleteSchedulesV2(ids))
      .unwrap()
      .then(() => {
        message.success(`成功删除 ${ids.length} 条记录`)
        setSelectedRowKeys([])
        // Refresh
        const meet = (sportsMeets?.items || [])[0]
        if (meet) dispatch(fetchSchedulesV2({ meetId: meet.id, pageSize: 1000 }))
      })
      .catch(err => message.error('删除失败: ' + err))
  }


  // --- Group Management Modal ---
  const [groupModalVisible, setGroupModalVisible] = useState(false);
  const [groupModalTarget, setGroupModalTarget] = useState(null);

  const showGroupManagement = (record) => {
    setGroupModalTarget(record);
    setGroupModalVisible(true);
  };

  // --- Edit (Manual) ---
  // Opens modal with data from the Group (using the first child as template)
  const showEditModal = (groupRecord = null) => {
    if (groupRecord) {
      setEditingGroup(groupRecord)
      form.setFieldsValue({
        sportsMeetId: groupRecord.sports_meet_id || groupRecord.sportsMeetId,
        eventId: groupRecord.event_id || groupRecord.eventId,
        startTime: groupRecord.startTime,
        venue: groupRecord.venue,
        裁判: groupRecord.referee_name || groupRecord.裁判,
        status: groupRecord.status || 'scheduled'
      })
    } else {
      setEditingGroup(null)
      form.resetFields()
      const meet = (sportsMeets?.items || [])[0]
      if (meet) {
        form.setFieldsValue({
          sportsMeetId: meet.id,
          status: 'scheduled'
        })
      }
    }
    setIsModalVisible(true)
  }

  const handleSaveSchedule = () => {
    form.validateFields().then(values => {
      const event = (events?.items || []).find(e => e.id === values.eventId)

      if (editingGroup) {
        // UPDATE MODE: Update ALL children of the group to match new basic info
        // This keeps the group consistent (e.g. if moving venue, move all heats)
        const updates = (editingGroup.childrenSchedules || []).map(child => {
          // 构造合法的后端请求数据
          const baseDate = values.date || editingGroup.date || currentMeet?.start_date || '2026-01-01';
          return {
            id: child.id,
            scheduled_date: baseDate,
            scheduled_time: `${baseDate}T${values.startTime}:00`,
            venue: values.venue,
            referee_name: values.裁判,
            status: values.status,
            event_id: Number(values.eventId),
            sports_meet_id: Number(values.sportsMeetId)
          };
        })

        Promise.all(updates.map(u => dispatch(updateSchedule(u)).unwrap()))
          .then(() => {
            message.success('更新成功')
            setIsModalVisible(false)
            refreshData()
          })
          .catch(e => message.error('更新失败: ' + e))

      } else {
        // CREATE MODE: Create single generic item (user can split later or use auto)
        // Construct a basic schedule item
        const baseDate = currentMeet?.start_date || '2026-01-01';
        const newItem = {
          sports_meet_id: values.sportsMeetId,
          event_id: values.eventId,
          scheduled_date: baseDate,
          scheduled_time: `${baseDate}T${values.startTime}:00`,
          venue: values.venue,
          referee_name: values.裁判,
          status: values.status || 'scheduled',
          round_name: '决赛',
          group_name: '第1组',
          heat_number: 1,
          participant_count: 0
        }
        // 使用批量创建接口实现持久化
        dispatch(batchCreateSchedulesV2([newItem]))
          .unwrap()
          .then(() => {
            message.success('创建成功')
            setIsModalVisible(false)
            form.resetFields()
            refreshData()
          })
          .catch(e => message.error('创建失败: ' + e))
      }
    })
  }

  const refreshData = () => {
    const meet = (sportsMeets?.items || [])[0]
    if (meet) dispatch(fetchSchedulesV2({ meetId: meet.id, pageSize: 1000 }))
  }

  // --- V2 Feature: Auto Generate Next Round ---
  const handleShowAutoGen = (record) => {
    setAutoGenEventId(record.eventId); // Use eventId from the aggregated group
    setAutoGenVisible(true);
  };

  const handleAutoGenSuccess = () => {
    setAutoGenVisible(false);
    refreshData();
  };

  // --- Auto Schedule Wrapper ---
  const handleAutoSchedule = () => {
    performAutoSchedule({
      sportsMeets,
      events,
      registrations,
      venues,
      referees,
      schedulingConfig,
      dispatch
    })
  }


  // --- Table Columns ---
  const columns = [
    {
      title: '项目名称',
      dataIndex: 'eventName',
      key: 'eventName',
      align: 'center',
      render: (text, record) => <Text strong>{text}</Text>
    },
    {
      title: '年级',
      dataIndex: 'grade',
      key: 'grade',
      width: 100,
      render: (grade) => grade ? <Tag color="blue">{formatGrade(grade)}</Tag> : '-'
    },
    {
      title: '性别',
      dataIndex: 'gender',
      key: 'gender',
      width: 80,
      render: (gender) => {
        const color = gender === '男' ? 'blue' : (gender === '女' ? 'magenta' : 'orange')
        return <Tag color={color}>{gender || '混合'}</Tag>
      }
    },
    {
      title: '时间',
      dataIndex: 'startTime',
      key: 'time',
      width: 140,
      render: (val, record) => (
        <input
          type="time"
          defaultValue={val}
          className="ant-input ant-input-sm"
          style={{ width: '85px', border: 'none', background: 'transparent', fontWeight: 600, color: '#1890ff' }}
          onBlur={(e) => {
            const newTime = e.target.value;
            if (newTime === val) return;

            const childIds = (record.childrenSchedules || []).map(c => c.id).filter(Boolean);
            if (childIds.length === 0 && record.id) childIds.push(record.id);

            const baseDate = record.date || currentMeet?.start_date || '2026-01-01';
            const updates = childIds.map(id => ({
              id,
              scheduled_time: `${baseDate}T${newTime}:00`
            }));

            Promise.all(updates.map(u => dispatch(updateSchedule(u)).unwrap()))
              .then(() => {
                message.success('时间已更新');
                refreshData();
              })
              .catch(e => message.error('时间更新失败: ' + e));
          }}
        />
      )
    },
    {
      title: '场地',
      dataIndex: 'venue',
      key: 'venue',
      align: 'center',
    },
    {
      title: '组数',
      dataIndex: 'aggregatedGroupCount', // Use our computed count
      key: 'groupCount',
      align: 'center',
      render: (count) => <Tag color="geekblue">{count} 组</Tag>
    },
    {
      title: '运动员',
      dataIndex: 'totalAthletes',
      key: 'totalAthletes',
      align: 'center',
      render: (count) => `${count} 人`
    },
    {
      title: '状态',
      dataIndex: 'status',
      key: 'status',
      width: 130,
      align: 'center',
      render: (status, record) => {
        const options = [
          { value: 'scheduled', label: '待开始', color: 'default' },
          { value: 'ongoing', label: '进行中', color: 'processing' },
          { value: 'completed', label: '已完成', color: 'success' },
          { value: 'cancelled', label: '已取消', color: 'error' }
        ];

        return (
          <Select
            value={status || 'scheduled'}
            size="small"
            bordered={false}
            style={{ width: '100%', fontWeight: 'bold' }}
            dropdownStyle={{ minWidth: 100 }}
            onChange={(newStatus) => {
              // 立即触发后端同步
              const childIds = (record.childrenSchedules || []).map(c => c.id).filter(Boolean);
              if (childIds.length === 0 && record.id) childIds.push(record.id);

              const updates = childIds.map(id => ({
                id,
                status: newStatus
              }));

              Promise.all(updates.map(u => dispatch(updateSchedule(u)).unwrap()))
                .then(() => {
                  message.success('状态已同步更新');
                  refreshData();
                })
                .catch(e => message.error('状态更新失败: ' + e));
            }}
          >
            {options.map(opt => (
              <Option key={opt.value} value={opt.value}>
                <Tag color={opt.color} style={{ border: 'none', margin: 0 }}>{opt.label}</Tag>
              </Option>
            ))}
          </Select>
        )
      }
    },
    {
      title: '操作',
      key: 'action',
      width: 250,
      align: 'center',
      render: (_, record) => (
        <Space size="small">
          <Button type="link" icon={<EditOutlined />} onClick={() => showEditModal(record)}>
            编辑
          </Button>
          <Button type="link" onClick={() => showGroupManagement(record)}>
            分组
          </Button>
          <Button type="link" onClick={() => handleShowAutoGen(record)}>
            晋级
          </Button>
          <Button type="link" danger icon={<DeleteOutlined />} onClick={() => handleDeleteGroup(record)}>
            删除
          </Button>
        </Space>
      )
    }
  ]

  // --- Render ---
  return (
    <div>
      <div style={{ marginBottom: 24 }}>
        <Title level={2} style={{ margin: 0 }}>赛程编排管理</Title>
        <Text type="secondary" style={{ fontSize: 16 }}>{currentMeet?.name || '正在加载运动会...'}</Text>
      </div>

      <Card title="赛程编排管理" extra={
        <Space>
          <Button icon={<SettingOutlined />} onClick={() => setIsConfigModalVisible(true)}>配置</Button>
          <Button icon={<CalendarOutlined />} onClick={handleAutoSchedule}>自动编排</Button>
          <Button type="primary" icon={<PlusOutlined />} onClick={() => showEditModal(null)}>手动添加</Button>
          {selectedRowKeys.length > 0 && (
            <Button danger icon={<DeleteOutlined />} onClick={handleBatchDeleteSelection}>
              批量删除 ({selectedRowKeys.length})
            </Button>
          )}
        </Space>
      }>
        <Space style={{ marginBottom: 16 }} align="center">
          <StartListPrintView
            schedules={printDataSource} // Pass cleaned raw items
            sportsMeetMap={sportsMeetMap}
            eventMap={eventMap}
            venueList={venues?.items || []}
            config={schedulingConfig}
          />
          <MasterSchedulePrintView
            schedules={rawSchedules}
            sportsMeetMap={sportsMeetMap}
            eventMap={eventMap}
          />
          <span style={{ marginLeft: 8, color: '#999' }}>
            (列表显示: {aggregatedDataSource.length} 项 / 原始数据: {rawSchedules.length} 条)
          </span>
        </Space>

        <Table
          dataSource={aggregatedDataSource}
          columns={columns}
          rowKey="_generatedKey" // Crucial: Use group key as ID
          rowSelection={{
            selectedRowKeys,
            onChange: setSelectedRowKeys
          }}
          pagination={false}
          bordered
        />
      </Card>

      {/* Edit Modal */}
      <Modal
        title={editingGroup ? "编辑分组赛程" : "新建赛程"}
        open={isModalVisible}
        onOk={handleSaveSchedule}
        onCancel={() => setIsModalVisible(false)}
      >
        <Form form={form} layout="vertical">
          <Form.Item name="sportsMeetId" label="运动会" rules={[{ required: true }]}>
            <Select disabled={!!editingGroup}>{(sportsMeets?.items || []).map(m => <Option key={m.id} value={m.id}>{m.name}</Option>)}</Select>
          </Form.Item>
          <Form.Item name="eventId" label="项目" rules={[{ required: true }]}>
            <Select disabled={!!editingGroup} showSearch optionFilterProp="children">{(events?.items || []).map(e => <Option key={e.id} value={e.id}>{e.name}</Option>)}</Select>
          </Form.Item>
          <Row gutter={16}>
            <Col span={12}>
              <Form.Item name="startTime" label="开始时间" rules={[{ required: true }]}>
                <input type="time" className="ant-input" />
              </Form.Item>
            </Col>
            <Col span={12}>
              <Form.Item name="venue" label="场地" rules={[{ required: true }]}>
                <Select>{(venues?.items || []).map(v => <Option key={v.id} value={v.name}>{v.name}</Option>)}</Select>
              </Form.Item>
            </Col>
          </Row>
          <Form.Item name="裁判" label="主裁判">
            <Select allowClear>{(referees?.items || []).map(r => <Option key={r.id} value={r.name}>{r.name}</Option>)}</Select>
          </Form.Item>
          <Form.Item name="status" label="当前进度">
            <Select>
              <Option value="scheduled">待开始</Option>
              <Option value="ongoing">进行中</Option>
              <Option value="completed">已完成</Option>
              <Option value="cancelled">已取消</Option>
            </Select>
          </Form.Item>
        </Form>
      </Modal>

      {/* Config Modal */}
      <Modal
        title="高级配置"
        open={isConfigModalVisible}
        onCancel={() => setIsConfigModalVisible(false)}
        footer={[
          <Button key="close" type="primary" onClick={() => setIsConfigModalVisible(false)}>完成配置</Button>
        ]}
        width={1000}
        maskClosable={false}
      >
        <SchedulingConfiguration
          onConfigChange={(c) => setSchedulingConfig(c)}
          initialConfig={schedulingConfig}
        />
      </Modal>

      {/* Group Management Modal */}
      <GroupModal
        visible={groupModalVisible}
        onCancel={() => setGroupModalVisible(false)}
        scheduleGroup={groupModalTarget}
        refreshData={refreshData}
      />

      {/* V2 Integrated Auto Generate Modal */}
      {autoGenVisible && (
        <AutoGenerateModal
          visible={autoGenVisible}
          onCancel={() => setAutoGenVisible(false)}
          onSuccess={handleAutoGenSuccess}
          events={events?.items || []}
          sportsMeetId={currentMeetId}
          initialEventId={autoGenEventId} // Need to update Modal to accept this prop if it doesn't already
        />
      )}
    </div>
  )
}

export default SportsMeetScheduling