import React, { useState, useEffect, useMemo } from 'react'
import { Table, Button, Modal, Form, Input, InputNumber, Select, Space, Typography, message, Card, Spin, Tag, Row, Col, Divider, Tabs } from 'antd'
import { EditOutlined, DeleteOutlined, PlusOutlined, ReloadOutlined, DownloadOutlined } from '@ant-design/icons'
import { useSelector, useDispatch } from 'react-redux'
import {
  fetchSportsMeets,
  fetchEventsV2,
  createEventV2,
  updateEventV2,
  deleteEventV2,
  importPresetEventsV2,
  fetchPresetOptions,
  batchDeleteEventsV2,
  cleanupOrphansV2
} from '../../store/sportsMeetSlice'

const { Title, Text } = Typography
const { Option } = Select
const { TextArea } = Input

// 项目类别
const eventCategories = ['田赛', '径赛', '球类', '游泳', '体操', '武术', '其他']

// 性别映射
const genderMap = {
  'male': '男',
  'female': '女',
  'mixed': '男女'
}

const EventManagement = () => {
  const [form] = Form.useForm()
  const [isModalVisible, setIsModalVisible] = useState(false)
  const [editingRecord, setEditingRecord] = useState(null)
  const [selectedMeetId, setSelectedMeetId] = useState(null)
  const [submitting, setSubmitting] = useState(false)

  // 导入预设相关状态
  const [isImportModalVisible, setIsImportModalVisible] = useState(false)
  const [presetOptions, setPresetOptions] = useState([])
  const [selectedPresetKeys, setSelectedPresetKeys] = useState([])

  const [loadingPresets, setLoadingPresets] = useState(false)

  // 批量删除状态
  const [selectedEventKeys, setSelectedEventKeys] = useState([])

  const dispatch = useDispatch()
  const { sportsMeets, events } = useSelector(state => state.sportsMeet || {})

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

  // 加载运动会列表 - 移除特定状态限制（管理页面需看到全局背景）
  useEffect(() => {
    dispatch(fetchSportsMeets())
  }, [dispatch])

  // 选择运动会后加载项目
  useEffect(() => {
    if (selectedMeetId) {
      dispatch(fetchEventsV2({ meetId: selectedMeetId }))
    }
  }, [dispatch, selectedMeetId])

  // 刷新数据
  const handleRefresh = () => {
    if (selectedMeetId) {
      dispatch(fetchEventsV2({ meetId: selectedMeetId }))
      message.success('刷新成功')
    }
  }

  // 导入预设项目
  const handleImportPreset = async () => {
    if (!selectedMeetId) {
      message.warning('请先选择运动会')
      return
    }

    setLoadingPresets(true)
    try {
      const options = await dispatch(fetchPresetOptions()).unwrap()
      setPresetOptions(options)
      // 默认全选
      setSelectedPresetKeys(options.map(o => o.name))
      setIsImportModalVisible(true)
    } catch (error) {
      message.error('获取预设项目失败: ' + error.message)
    } finally {
      setLoadingPresets(false)
    }
  }

  // 确认导入
  const handleConfirmImport = async () => {
    if (selectedPresetKeys.length === 0) {
      message.warning('请至少选择一个项目')
      return
    }

    try {
      const result = await dispatch(importPresetEventsV2({
        meetId: selectedMeetId,
        eventNames: selectedPresetKeys
      })).unwrap()

      message.success(result.message || `成功导入 ${result.added_count} 个项目`)
      setIsImportModalVisible(false)
      dispatch(fetchEventsV2({ meetId: selectedMeetId }))
    } catch (error) {
      message.error('导入失败: ' + (error.message || error))
    }
  }

  // 显示创建/编辑模态框
  const showModal = (record = null) => {
    if (!selectedMeetId) {
      message.warning('请先选择运动会')
      return
    }
    setEditingRecord(record)
    if (record) {
      form.setFieldsValue({
        name: record.name,
        category: record.category,
        event_type: record.event_type || 'individual',
        gender: record.gender || 'mixed',
        max_participants: record.max_participants,
        referee_code: record.referee_code, // 回填口令
        // max_participants_per_class_gender: record.max_participants_per_class_gender,
        max_participants_per_class_male: record.max_participants_per_class_male,
        max_participants_per_class_female: record.max_participants_per_class_female,
        team_size: record.team_size,
        grade_range: record.grade_range || [],
        description: record.description,
        rules: record.rules,
        equipment_needed: record.equipment_needed,
        estimated_duration: record.scoring_rules?.estimated_duration,
        grouping_method: record.scheduling_rules?.grouping_method || 'random',
        max_per_class: record.scheduling_rules?.max_per_class || 1,
        referee_count: record.scheduling_rules?.referee_count || 1,
        venue_type: record.scheduling_rules?.venue_type || 'track'
      })
    } else {
      form.resetFields()
    }
    setIsModalVisible(true)
  }

  // 关闭模态框
  const handleCancel = () => {
    setIsModalVisible(false)
    setEditingRecord(null)
    form.resetFields()
  }

  // 保存项目
  const handleOk = async () => {
    try {
      const values = await form.validateFields()
      console.log('表单数据:', values)

      setSubmitting(true)

      const eventData = {
        sports_meet_id: selectedMeetId,
        name: values.name,
        category: values.category || '',
        event_type: values.event_type || 'individual',
        gender: values.gender || 'mixed',
        max_participants: values.max_participants || null,
        referee_code: values.referee_code || "8888", // 提交口令
        // max_participants_per_class_gender: values.max_participants_per_class_gender || null,
        max_participants_per_class_male: values.max_participants_per_class_male || null,
        max_participants_per_class_female: values.max_participants_per_class_female || null,
        team_size: values.event_type === 'team' || values.event_type === 'relay' ? (values.team_size || 4) : null,
        grade_range: values.grade_range || [],
        description: values.description || '',
        rules: values.rules || '',
        equipment_needed: values.equipment_needed || '',
        scoring_rules: {
          ...(editingRecord?.scoring_rules || {}),
          estimated_duration: values.estimated_duration
        },
        scheduling_rules: {
          grouping_method: values.grouping_method,
          max_per_class: values.max_per_class,
          referee_count: values.referee_count,
          venue_type: values.venue_type
        }
      }

      if (editingRecord) {
        // 更新项目
        console.log('更新项目:', editingRecord.id, eventData)
        await dispatch(updateEventV2({
          meetId: selectedMeetId,
          eventId: editingRecord.id,
          eventData
        })).unwrap()
        message.success('项目更新成功')
      } else {
        // 创建项目
        console.log('创建项目:', eventData)
        await dispatch(createEventV2(eventData)).unwrap()
        message.success('项目创建成功')
      }

      setIsModalVisible(false)
      setEditingRecord(null)
      form.resetFields()
      dispatch(fetchEventsV2({ meetId: selectedMeetId }))
    } catch (error) {
      console.error('保存失败:', error)
      message.error('保存失败: ' + (error.message || error))
    } finally {
      setSubmitting(false)
    }
  }

  // 删除项目
  const handleDelete = (id) => {
    Modal.confirm({
      title: '确认删除',
      content: '您确定要删除这个项目吗？删除后数据不可恢复。',
      okText: '确认',
      okType: 'danger',
      cancelText: '取消',
      onOk: async () => {
        try {
          await dispatch(deleteEventV2({ meetId: selectedMeetId, eventId: id })).unwrap()
          message.success('项目删除成功')
          // 不需要重新fetch，因为reducer已经更新了state
        } catch (error) {
          message.error('删除失败: ' + (error.message || error))
        }
      }
    })
  }


  // 清理冗余数据 (孤儿记录)
  const handleCleanupOrphans = () => {
    Modal.confirm({
      title: '清理冗余数据',
      content: '该操作将删除所有【关联项目已不存在】的报名、赛程和成绩记录。通常用于修正统计人数与实际不符的情况。是否继续？',
      okText: '立即清理',
      cancelText: '取消',
      onOk: async () => {
        try {
          const result = await dispatch(cleanupOrphansV2(selectedMeetId)).unwrap();
          message.success(`${result.message || '清理完成'}! 共清理报名: ${result.registrations_cleaned}条`);
          // 刷新列表和运动会列表（更新统计）
          dispatch(fetchEventsV2({ meetId: selectedMeetId }));
          dispatch(fetchSportsMeets());
        } catch (error) {
          message.error('清理失败: ' + (error.message || error));
        }
      }
    });
  };

  // 批量删除
  const handleBatchDelete = () => {
    if (selectedEventKeys.length === 0) return

    Modal.confirm({
      title: '确认批量删除',
      content: `确定要删除选中的 ${selectedEventKeys.length} 个项目吗？这将同时删除所有相关的报名记录且无法恢复。`,
      okText: '确定删除',
      okType: 'danger',
      cancelText: '取消',
      onOk: async () => {
        try {
          await dispatch(batchDeleteEventsV2({
            meetId: selectedMeetId,
            eventIds: selectedEventKeys
          })).unwrap()
          message.success('批量删除成功')
          setSelectedEventKeys([])
          dispatch(fetchEventsV2({ meetId: selectedMeetId }))
        } catch (error) {
          message.error('删除失败: ' + (error.message || error))
        }
      }
    })
  }

  // 表格列配置
  const columns = [
    {
      title: '项目名称',
      dataIndex: 'name',
      key: 'name',
      width: 150
    },
    {
      title: '类别',
      dataIndex: 'category',
      key: 'category',
      width: 80,
      render: (val) => val || '-'
    },
    {
      title: '类型',
      dataIndex: 'event_type',
      key: 'event_type',
      width: 80,
      render: (type) => {
        const typeMap = { individual: '个人', team: '团体', relay: '接力' }
        return typeMap[type] || type
      }
    },
    {
      title: '性别',
      dataIndex: 'gender',
      key: 'gender',
      width: 80,
      render: (gender) => {
        const colorMap = { male: 'blue', female: 'pink', mixed: 'green' }
        return <Tag color={colorMap[gender] || 'default'}>{genderMap[gender] || gender}</Tag>
      }
    },
    {
      title: '人数限制',
      dataIndex: 'max_participants',
      key: 'max_participants',
      width: 80,
      render: (val) => val ? `${val}人` : '不限'
    },
    {
      title: '已报名',
      dataIndex: 'registration_count',
      key: 'registration_count',
      width: 80,
      render: (val) => val || 0
    },
    {
      title: '适用年级',
      dataIndex: 'grade_range',
      key: 'grade_range',
      width: 150,
      render: (grades) => grades?.length > 0 ? grades.join(', ') : '全年级'
    },
    {
      title: '操作',
      key: 'action',
      width: 150,
      render: (_, record) => (
        <Space size="small">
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
    <div style={{ padding: 24 }}>
      <div style={{ marginBottom: 24 }}>
        <Title level={2} style={{ margin: 0 }}>项目管理</Title>
        <Text type="secondary" style={{ fontSize: 16 }}>
          {currentMeet?.name || '正在加载运动会...'}
        </Text>
      </div>

      <Space direction="horizontal" size="middle" style={{ marginBottom: 16 }}>
        <Button icon={<ReloadOutlined />} onClick={handleRefresh} disabled={!selectedMeetId}>
          刷新
        </Button>
        <Button type="primary" icon={<PlusOutlined />} onClick={() => showModal()} disabled={!selectedMeetId}>
          添加项目
        </Button>
        <Button icon={<DownloadOutlined />} onClick={handleImportPreset} disabled={!selectedMeetId}>
          导入预设项目
        </Button>
        <Button danger icon={<ReloadOutlined />} onClick={handleCleanupOrphans} disabled={!selectedMeetId}>
          清理冗余数据
        </Button>
        {selectedEventKeys.length > 0 && (
          <Button type="primary" danger icon={<DeleteOutlined />} onClick={handleBatchDelete}>
            批量删除 ({selectedEventKeys.length})
          </Button>
        )}
      </Space>

      {!selectedMeetId ? (
        <Card><div style={{ textAlign: 'center', padding: 50, color: '#999' }}>请先选择一个运动会</div></Card>
      ) : (
        <Spin spinning={events?.loading}>
          <Table
            columns={columns}
            dataSource={events?.items || []}
            loading={!events || events.loading}
            rowKey="id"
            bordered
            pagination={{ pageSize: 15 }}
            rowSelection={{
              selectedRowKeys: selectedEventKeys,
              onChange: setSelectedEventKeys
            }}
          />
        </Spin>
      )}

      {/* 导入预设项目模态框 */}
      <Modal
        title="导入预设项目"
        open={isImportModalVisible}
        onOk={handleConfirmImport}
        onCancel={() => setIsImportModalVisible(false)}
        width={800}
        okText={`导入选中 (${selectedPresetKeys.length})`}
      >
        <Table
          dataSource={presetOptions}
          loading={loadingPresets}
          rowKey="name"
          pagination={false}
          scroll={{ y: 400 }}
          columns={[
            { title: '项目名称', dataIndex: 'name', width: 150 },
            { title: '类别', dataIndex: 'category', width: 100 },
            {
              title: '适用年级',
              dataIndex: 'grade_range',
              render: grades => grades ? <Tag>{grades.length > 3 ? `${grades[0]}...${grades[grades.length - 1]}` : grades.join(', ')}</Tag> : '-'
            },
            { title: '描述', dataIndex: 'description' }
          ]}
          rowSelection={{
            selectedRowKeys: selectedPresetKeys,
            onChange: setSelectedPresetKeys
          }}
        />
      </Modal>

      {/* 创建/编辑模态框 */}
      <Modal
        title={editingRecord ? "编辑项目" : "添加项目"}
        open={isModalVisible}
        onOk={handleOk}
        onCancel={handleCancel}
        confirmLoading={submitting}
        width={700}
      >
        <Form
          form={form}
          layout="vertical"
          initialValues={{
            event_type: 'individual',
            gender: 'mixed',
            max_participants: null
          }}
        >
          <Tabs defaultActiveKey="basic">
            <Tabs.TabPane tab="基础信息" key="basic">
              <Row gutter={16}>
                <Col span={12}>
                  <Form.Item
                    name="name"
                    label="项目名称"
                    rules={[{ required: true, message: '请输入项目名称!' }]}
                  >
                    <Input placeholder="例如：100米跑" />
                  </Form.Item>
                </Col>
                <Col span={12}>
                  <Form.Item name="category" label="类别">
                    <Select placeholder="选择类别" allowClear>
                      {eventCategories.map(cat => <Option key={cat} value={cat}>{cat}</Option>)}
                    </Select>
                  </Form.Item>
                </Col>
              </Row>

              <Row gutter={16}>
                <Col span={8}>
                  <Form.Item name="event_type" label="项目类型">
                    <Select>
                      <Option value="individual">个人项目</Option>
                      <Option value="team">团体项目</Option>
                      <Option value="relay">接力项目</Option>
                    </Select>
                  </Form.Item>
                </Col>
                <Col span={8}>
                  <Form.Item name="gender" label="性别要求">
                    <Select>
                      <Option value="male">男子</Option>
                      <Option value="female">女子</Option>
                      <Option value="mixed">男女不限</Option>
                    </Select>
                  </Form.Item>
                </Col>
                <Col span={8}>
                  <Form.Item name="max_participants" label="总人数限制">
                    <InputNumber min={1} placeholder="不填则不限" style={{ width: '100%' }} />
                  </Form.Item>
                </Col>
              </Row>

              <Row gutter={16}>
                <Col span={8}>
                  <Form.Item
                    name="referee_code"
                    label="扫码录入口令"
                    tooltip="裁判扫码后需输入此码才能录入成绩"
                  >
                    <Input placeholder="默认8888" style={{ color: '#ff4d4f', fontWeight: 'bold' }} />
                  </Form.Item>
                </Col>
              </Row>

              <Row gutter={16}>
                <Col span={12}>
                  <Form.Item name="grade_range" label="适用年级">
                    <Select mode="multiple" placeholder="不选则全年级可报">
                      <Option value="一年级">一年级</Option>
                      <Option value="二年级">二年级</Option>
                      <Option value="三年级">三年级</Option>
                      <Option value="四年级">四年级</Option>
                      <Option value="五年级">五年级</Option>
                      <Option value="六年级">六年级</Option>
                    </Select>
                  </Form.Item>
                </Col>
                <Col span={6}>
                  <Form.Item name="max_participants_per_class_male" label="每班男生限制">
                    <InputNumber min={1} placeholder="例如2" style={{ width: '100%' }} />
                  </Form.Item>
                </Col>
                <Col span={6}>
                  <Form.Item name="max_participants_per_class_female" label="每班女生限制">
                    <InputNumber min={1} placeholder="例如2" style={{ width: '100%' }} />
                  </Form.Item>
                </Col>
              </Row>
            </Tabs.TabPane>

            <Tabs.TabPane tab="竞赛规则" key="rules">
              <Form.Item name="description" label="项目描述">
                <TextArea rows={2} placeholder="项目简介" />
              </Form.Item>

              <Row gutter={16}>
                <Col span={12}>
                  <Form.Item name="rules" label="比赛规则">
                    <TextArea rows={3} placeholder="比赛规则说明" />
                  </Form.Item>
                </Col>
                <Col span={12}>
                  <Form.Item name="equipment_needed" label="所需器材">
                    <TextArea rows={3} placeholder="所需器材说明" />
                  </Form.Item>
                </Col>
              </Row>

              <Form.Item
                noStyle
                shouldUpdate={(prev, curr) => prev.event_type !== curr.event_type}
              >
                {({ getFieldValue }) =>
                  (getFieldValue('event_type') === 'team' || getFieldValue('event_type') === 'relay') && (
                    <Row>
                      <Col span={12}>
                        <Form.Item name="team_size" label="团队人数 (接力/团体)">
                          <InputNumber min={2} max={20} placeholder="每队人数" style={{ width: '100%' }} />
                        </Form.Item>
                      </Col>
                    </Row>
                  )
                }
              </Form.Item>
            </Tabs.TabPane>

            <Tabs.TabPane tab="编排设置" key="scheduling">
              <Row gutter={16}>
                <Col span={12}>
                  <Form.Item name="venue_type" label="场地要求 (决定分组人数上限)">
                    <Select>
                      <Option value="track">田径场 (径赛 - 跑道限制)</Option>
                      <Option value="field">田赛场 (田赛 - 场地人数)</Option>
                      <Option value="court">球场</Option>
                      <Option value="other">其他</Option>
                    </Select>
                  </Form.Item>
                </Col>
                <Col span={12}>
                  <Form.Item name="estimated_duration" label="预计每组耗时(分钟)">
                    <InputNumber min={1} max={180} placeholder="例如: 5" style={{ width: '100%' }} />
                  </Form.Item>
                </Col>
              </Row>

              <Row gutter={16}>
                <Col span={8}>
                  <Form.Item name="grouping_method" label="分组方式">
                    <Select>
                      <Option value="by_class">按班级分组 (同班尽量均分)</Option>
                      <Option value="random">随机分组</Option>
                      <Option value="by_performance">按成绩分组</Option>
                    </Select>
                  </Form.Item>
                </Col>
                <Col span={8}>
                  <Form.Item name="max_per_class" label="同班同组上限">
                    <InputNumber min={1} placeholder="默认1人" style={{ width: '100%' }} />
                  </Form.Item>
                </Col>
                <Col span={8}>
                  <Form.Item name="referee_count" label="所需裁判人数">
                    <InputNumber min={1} max={10} style={{ width: '100%' }} />
                  </Form.Item>
                </Col>
              </Row>
            </Tabs.TabPane>
          </Tabs>

        </Form>
      </Modal >
    </div >
  )
}

export default EventManagement