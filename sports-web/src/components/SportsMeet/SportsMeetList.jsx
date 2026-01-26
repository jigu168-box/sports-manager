import React, { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { Table, Button, Modal, Form, Input, Select, Space, Typography, message, DatePicker, Row, Col, Spin, Tag, Tabs, Card, Checkbox, InputNumber, Divider, Alert } from 'antd'
import { EditOutlined, DeleteOutlined, PlusOutlined, EyeOutlined, ReloadOutlined, QrcodeOutlined } from '@ant-design/icons'
import { QRCodeCanvas } from 'qrcode.react'
import { useSelector, useDispatch } from 'react-redux'
import {
  fetchSportsMeets,
  createSportsMeet,
  updateSportsMeetAsync,
  deleteSportsMeetAsync,
  setCurrentSportsMeet
} from '../../store/sportsMeetSlice'
import dayjs from 'dayjs'

const { Title, Text } = Typography
const { RangePicker } = DatePicker

// 状态映射：中文 <-> 英文
const statusMap = {
  'planning': '筹备中',
  'registration': '报名中',
  'scheduling': '编排中',
  'ongoing': '进行中',
  'finished': '已结束',
  'cancelled': '已取消'
}

const statusReverseMap = {
  '筹备中': 'planning',
  '报名中': 'registration',
  '编排中': 'scheduling',
  '进行中': 'ongoing',
  '已结束': 'finished',
  '已取消': 'cancelled'
}

const statusColorMap = {
  'planning': 'blue',
  'registration': 'green',
  'scheduling': 'geekblue',
  'ongoing': 'orange',
  'finished': 'default',
  'cancelled': 'red'
}

const SportsMeetList = () => {
  const [form] = Form.useForm()
  const [isModalVisible, setIsModalVisible] = useState(false)
  const [editingRecord, setEditingRecord] = useState(null)
  const [isViewModalVisible, setIsViewModalVisible] = useState(false)
  const [viewData, setViewData] = useState(null)
  const [submitting, setSubmitting] = useState(false)
  const [isQRModalVisible, setIsQRModalVisible] = useState(false)
  const [qrData, setQrData] = useState(null)

  const dispatch = useDispatch()
  const { sportsMeets, current } = useSelector(state => state.sportsMeet || {})
  const navigate = useNavigate()

  // 加载数据
  useEffect(() => {
    dispatch(fetchSportsMeets())
  }, [dispatch])

  // 自动选择逻辑：如果只有一个运动会且未选择，自动选中
  useEffect(() => {
    if (sportsMeets?.items?.length === 1 && !current) {
      dispatch(setCurrentSportsMeet(sportsMeets.items[0]))
      // message.success(`已自动进入: ${sportsMeets.items[0].name}`)
    }
  }, [sportsMeets?.items, current, dispatch])

  // 刷新数据
  const handleRefresh = () => {
    dispatch(fetchSportsMeets())
    message.success('刷新成功')
  }

  // 显示创建/编辑模态框
  const showModal = (record = null) => {
    setEditingRecord(record)

    // 默认的积分配置
    const defaultTeamScoring = {
      enabled: true,
      pointSystem: 'standard_8',
      individualPoints: [9, 7, 6, 5, 4, 3, 2, 1],
      relayMultiplier: 1.5,
      teamEventMultiplier: 2.0,
      participationPoints: 0
    }

    if (record) {
      // 合并已有配置和默认配置
      const existingRules = record.rules || {}
      const mergedTeamScoring = {
        ...defaultTeamScoring,
        ...(existingRules.teamScoring || {})
      }

      form.setFieldsValue({
        name: record.name,
        dateRange: [dayjs(record.start_date), dayjs(record.end_date)],
        registrationRange: [dayjs(record.registration_start), dayjs(record.registration_end)],
        venue: record.venue,
        organizer: record.organizer,
        contact_person: record.contact_person,
        contact_phone: record.contact_phone,
        max_events_per_student: record.max_events_per_student || 3,
        status: record.status,
        rules: {
          ...existingRules,
          teamScoring: mergedTeamScoring
        }
      })
    } else {
      form.resetFields()
      // 设置新建时的默认积分规则
      form.setFieldsValue({
        rules: {
          teamScoring: defaultTeamScoring
        }
      })
    }
    setIsModalVisible(true)
  }

  // 关闭模态框
  const handleCancel = () => {
    setIsModalVisible(false)
    setEditingRecord(null)
    form.resetFields()
  }

  // 保存运动会
  const handleOk = async () => {
    try {
      const values = await form.validateFields()
      console.log('表单数据:', values)

      setSubmitting(true)

      const sportsMeetData = {
        name: values.name,
        start_date: values.dateRange[0].format('YYYY-MM-DD'),
        end_date: values.dateRange[1].format('YYYY-MM-DD'),
        registration_start: values.registrationRange[0].toISOString(),
        registration_end: values.registrationRange[1].toISOString(),
        venue: values.venue || '',
        organizer: values.organizer || '',
        contact_person: values.contact_person || '',
        contact_phone: values.contact_phone || '',
        max_events_per_student: values.max_events_per_student || 3,
        description: '',
        rules: values.rules || {}  // 包含积分规则配置
      }

      if (editingRecord) {
        // 更新运动会
        sportsMeetData.status = values.status
        console.log('更新运动会:', editingRecord.id, sportsMeetData)
        await dispatch(updateSportsMeetAsync({
          meetId: editingRecord.id,
          meetData: sportsMeetData
        })).unwrap()
        message.success('运动会更新成功')
      } else {
        // 创建运动会
        console.log('创建运动会:', sportsMeetData)
        await dispatch(createSportsMeet(sportsMeetData)).unwrap()
        message.success('运动会创建成功')
      }

      setIsModalVisible(false)
      setEditingRecord(null)
      form.resetFields()
      dispatch(fetchSportsMeets())
    } catch (error) {
      console.error('保存失败:', error)
      message.error('保存失败: ' + (error.message || error))
    } finally {
      setSubmitting(false)
    }
  }

  // 删除运动会
  const handleDelete = (id) => {
    Modal.confirm({
      title: '确认删除',
      content: '您确定要删除这个运动会吗？删除后数据不可恢复。',
      okText: '确认',
      okType: 'danger',
      cancelText: '取消',
      onOk: async () => {
        try {
          // 调用删除API
          await dispatch(deleteSportsMeetAsync(id)).unwrap()
          message.success('运动会删除成功')
        } catch (error) {
          message.error('删除失败: ' + (error.message || error))
        }
      }
    })
  }

  // 查看运动会详情
  const handleView = (record) => {
    setViewData(record)
    setIsViewModalVisible(true)
  }

  // 关闭详情模态框
  const handleViewCancel = () => {
    setIsViewModalVisible(false)
    setViewData(null)
  }

  // 表格列配置
  const columns = [
    {
      title: '运动会名称',
      dataIndex: 'name',
      key: 'name',
      width: 200
    },
    {
      title: '举办日期',
      key: 'date',
      width: 160, // 增加宽度以确保双行显示不拥挤
      render: (_, record) => `${record.start_date} ~ ${record.end_date}`
    },
    {
      title: '状态',
      dataIndex: 'status',
      key: 'status',
      width: 100,
      render: (status) => (
        <Tag color={statusColorMap[status] || 'default'}>
          {statusMap[status] || status}
        </Tag>
      )
    },
    {
      title: '项目数',
      dataIndex: 'total_events',
      key: 'total_events',
      width: 100,
      render: (val) => val || 0
    },
    {
      title: '报名人次',
      dataIndex: 'total_registrations',
      key: 'total_registrations',
      width: 110,
      render: (val) => val || 0
    },
    {
      title: '操作',
      key: 'action',
      width: 200,
      render: (_, record) => (
        <Space size="small">
          <Button type="link" onClick={() => {
            dispatch(setCurrentSportsMeet(record))
            navigate('/sports-meet')
            message.success(`已切换到: ${record.name}`)
          }}>
            进入
          </Button>
          <Button type="link" icon={<EyeOutlined />} onClick={() => handleView(record)}>
            详情
          </Button>
          <Button type="link" icon={<EditOutlined />} onClick={() => showModal(record)}>
            编辑
          </Button>
          <Button type="link" icon={<QrcodeOutlined />} onClick={() => {
            setQrData(record)
            setIsQRModalVisible(true)
          }}>
            码上办事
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
      <Space direction="horizontal" size="middle" style={{ marginBottom: 16 }}>
        <Button icon={<ReloadOutlined />} onClick={handleRefresh}>刷新</Button>
        <Button type="primary" icon={<PlusOutlined />} onClick={() => showModal()}>
          创建运动会
        </Button>
      </Space>

      <Spin spinning={sportsMeets?.loading}>
        <Table
          columns={columns}
          dataSource={sportsMeets?.items || []}
          rowKey="id"
          bordered
          pagination={{ pageSize: 10 }}
        />
      </Spin>

      {/* 创建/编辑模态框 */}
      <Modal
        title={editingRecord ? "编辑运动会" : "创建运动会"}
        open={isModalVisible}
        onOk={handleOk}
        onCancel={handleCancel}
        confirmLoading={submitting}
        width={850}
        destroyOnClose
      >
        <Form
          form={form}
          layout="vertical"
          initialValues={{
            max_events_per_student: 3,
            status: 'planning'
          }}
        >
          <Tabs defaultActiveKey="basic" items={[
            {
              key: 'basic',
              label: '📝 基本信息',
              children: (
                <>
                  <Form.Item
                    name="name"
                    label="运动会名称"
                    rules={[{ required: true, message: '请输入运动会名称!' }]}
                  >
                    <Input placeholder="例如：2026年春季田径运动会" />
                  </Form.Item>

                  <Row gutter={16}>
                    <Col span={12}>
                      <Form.Item
                        name="dateRange"
                        label="举办日期"
                        rules={[{ required: true, message: '请选择举办日期!' }]}
                      >
                        <RangePicker style={{ width: '100%' }} />
                      </Form.Item>
                    </Col>
                    <Col span={12}>
                      <Form.Item
                        name="registrationRange"
                        label="报名时间"
                        rules={[{ required: true, message: '请选择报名时间!' }]}
                      >
                        <RangePicker showTime style={{ width: '100%' }} />
                      </Form.Item>
                    </Col>
                  </Row>

                  <Row gutter={16}>
                    <Col span={12}>
                      <Form.Item name="venue" label="举办地点">
                        <Input placeholder="例如：学校田径场" />
                      </Form.Item>
                    </Col>
                    <Col span={12}>
                      <Form.Item name="organizer" label="主办单位">
                        <Input placeholder="例如：体育教研组" />
                      </Form.Item>
                    </Col>
                  </Row>

                  <Row gutter={16}>
                    <Col span={8}>
                      <Form.Item name="contact_person" label="联系人">
                        <Input placeholder="联系人姓名" />
                      </Form.Item>
                    </Col>
                    <Col span={8}>
                      <Form.Item name="contact_phone" label="联系电话">
                        <Input placeholder="联系电话" />
                      </Form.Item>
                    </Col>
                    <Col span={8}>
                      <Form.Item name="max_events_per_student" label="每人限报项目数">
                        <Select>
                          {[1, 2, 3, 4, 5].map(n => <Select.Option key={n} value={n}>{n}项</Select.Option>)}
                        </Select>
                      </Form.Item>
                    </Col>
                  </Row>

                  {editingRecord && (
                    <Form.Item name="status" label="状态">
                      <Select>
                        <Select.Option value="planning">筹备中</Select.Option>
                        <Select.Option value="registration">报名中</Select.Option>
                        <Select.Option value="scheduling">编排中</Select.Option>
                        <Select.Option value="ongoing">进行中</Select.Option>
                        <Select.Option value="finished">已结束</Select.Option>
                        <Select.Option value="cancelled">已取消</Select.Option>
                      </Select>
                    </Form.Item>
                  )}
                </>
              )
            },
            {
              key: 'rules',
              label: '🏆 比赛规则',
              children: (
                <>
                  <Alert
                    message="团体积分规则设置"
                    description="设置本次运动会的团体积分计算规则，包括各名次积分、接力项目倍数等。这些规则将应用于所有项目的积分计算。"
                    type="info"
                    showIcon
                    style={{ marginBottom: 16 }}
                  />

                  <Card title="团体计分规则" size="small" style={{ marginBottom: 16 }}>
                    <Row gutter={16}>
                      <Col span={8}>
                        <Form.Item
                          name={['rules', 'teamScoring', 'enabled']}
                          valuePropName="checked"
                        >
                          <Checkbox>启用团体计分</Checkbox>
                        </Form.Item>
                      </Col>
                      <Col span={16}>
                        <Form.Item
                          name={['rules', 'teamScoring', 'pointSystem']}
                          label="积分模板"
                        >
                          <Select
                            style={{ width: '100%' }}
                            onChange={(value) => {
                              const presets = {
                                elementary_6: { points: [7, 5, 4, 3, 2, 1], relay: 1.5, team: 2.0, participation: 1 },
                                standard_8: { points: [9, 7, 6, 5, 4, 3, 2, 1], relay: 1.5, team: 2.0, participation: 0 },
                                professional_10: { points: [10, 8, 6, 5, 4, 3, 2, 1.5, 1, 0.5], relay: 2.0, team: 2.0, participation: 0 }
                              }
                              if (presets[value]) {
                                form.setFieldsValue({
                                  rules: {
                                    teamScoring: {
                                      ...form.getFieldValue(['rules', 'teamScoring']),
                                      individualPoints: presets[value].points,
                                      relayMultiplier: presets[value].relay,
                                      teamEventMultiplier: presets[value].team,
                                      participationPoints: presets[value].participation
                                    }
                                  }
                                })
                              }
                            }}
                          >
                            <Select.Option value="elementary_6">🏫 小学6人制 (7,5,4,3,2,1)</Select.Option>
                            <Select.Option value="standard_8">🎓 标准8人制 (9,7,6,5,4,3,2,1)</Select.Option>
                            <Select.Option value="professional_10">🏆 专业10人制 (10,8,6,5,4,3,2,1.5,1,0.5)</Select.Option>
                            <Select.Option value="custom">✏️ 自定义</Select.Option>
                          </Select>
                        </Form.Item>
                      </Col>
                    </Row>

                    <Divider orientation="left" orientationMargin={0}>各名次积分</Divider>
                    <Form.Item
                      name={['rules', 'teamScoring', 'individualPoints']}
                      label="各名次积分（从第1名开始）"
                      tooltip="用逗号分隔各名次积分，如: 9,7,6,5,4,3,2,1"
                    >
                      <Select
                        mode="tags"
                        tokenSeparators={[',']}
                        style={{ width: '100%' }}
                        placeholder="输入积分值，用逗号分隔"
                        onChange={(values) => {
                          const nums = values.map(v => parseFloat(v)).filter(n => !isNaN(n))
                          form.setFieldsValue({
                            rules: {
                              teamScoring: {
                                ...form.getFieldValue(['rules', 'teamScoring']),
                                individualPoints: nums,
                                pointSystem: 'custom'
                              }
                            }
                          })
                        }}
                      />
                    </Form.Item>

                    <Divider orientation="left" orientationMargin={0}>项目倍数</Divider>
                    <Row gutter={16}>
                      <Col span={8}>
                        <Form.Item
                          name={['rules', 'teamScoring', 'relayMultiplier']}
                          label="接力项目倍数"
                          tooltip="接力项目积分 = 基础积分 × 此倍数"
                        >
                          <InputNumber min={1} max={5} step={0.5} style={{ width: '100%' }} />
                        </Form.Item>
                      </Col>
                      <Col span={8}>
                        <Form.Item
                          name={['rules', 'teamScoring', 'teamEventMultiplier']}
                          label="团体项目倍数"
                          tooltip="团体项目积分 = 基础积分 × 此倍数"
                        >
                          <InputNumber min={1} max={5} step={0.5} style={{ width: '100%' }} />
                        </Form.Item>
                      </Col>
                      <Col span={8}>
                        <Form.Item
                          name={['rules', 'teamScoring', 'participationPoints']}
                          label="参与分"
                          tooltip="所有完赛选手获得的基础积分"
                        >
                          <InputNumber min={0} max={5} step={0.5} style={{ width: '100%' }} />
                        </Form.Item>
                      </Col>
                    </Row>
                  </Card>

                  <Card title="积分预览" size="small">
                    <Form.Item noStyle shouldUpdate>
                      {() => {
                        const teamScoring = form.getFieldValue(['rules', 'teamScoring']) || {}
                        const points = teamScoring.individualPoints || [9, 7, 6, 5, 4, 3, 2, 1]
                        const relayMultiplier = teamScoring.relayMultiplier || 1.5

                        return (
                          <div style={{ display: 'flex', flexWrap: 'wrap', gap: 8 }}>
                            {Array.isArray(points) && points.map((p, i) => (
                              <Tag key={i} color={i === 0 ? 'gold' : i === 1 ? 'silver' : i === 2 ? 'orange' : 'default'}>
                                第{i + 1}名: {p}分 {i < 3 && `(接力: ${(p * relayMultiplier).toFixed(1)}分)`}
                              </Tag>
                            ))}
                          </div>
                        )
                      }}
                    </Form.Item>
                  </Card>
                </>
              )
            }
          ]} />
        </Form>
      </Modal>

      {/* 查看详情模态框 */}
      <Modal
        title="运动会详情"
        open={isViewModalVisible}
        onCancel={handleViewCancel}
        footer={null}
        width={600}
      >
        {viewData && (
          <div>
            <p><strong>运动会名称：</strong>{viewData.name}</p>
            <p><strong>举办日期：</strong>{viewData.start_date} ~ {viewData.end_date}</p>
            <p><strong>报名时间：</strong>{viewData.registration_start?.split('T')[0]} ~ {viewData.registration_end?.split('T')[0]}</p>
            <p><strong>举办地点：</strong>{viewData.venue || '-'}</p>
            <p><strong>主办单位：</strong>{viewData.organizer || '-'}</p>
            <p><strong>联系人：</strong>{viewData.contact_person || '-'} {viewData.contact_phone || ''}</p>
            <p><strong>每人限报：</strong>{viewData.max_events_per_student || 3}项</p>
            <p><strong>状态：</strong><Tag color={statusColorMap[viewData.status]}>{statusMap[viewData.status] || viewData.status}</Tag></p>
            <p><strong>项目数：</strong>{viewData.total_events || 0}</p>
            <p><strong>报名人次：</strong>{viewData.total_registrations || 0}</p>
          </div>
        )}
      </Modal>

      {/* 二维码中心模态框 */}
      <Modal
        title="赛事码上办事中心"
        open={isQRModalVisible}
        onCancel={() => setIsQRModalVisible(false)}
        footer={[
          <Button key="close" onClick={() => setIsQRModalVisible(false)}>关闭</Button>,
          <Button key="go" type="primary" onClick={() => navigate('/sports-meet/reports')}>去报表中心打印海报</Button>
        ]}
        width={400}
      >
        {qrData && (
          <div style={{ textAlign: 'center', padding: '20px 0' }}>
            <div style={{ marginBottom: 20 }}>
              <Text strong style={{ fontSize: 16 }}>{qrData.name}</Text>
            </div>

            <Card size="small" title="观众公开直播间 (Pocket Live)" style={{ marginBottom: 16 }}>
              <div style={{ padding: 16 }}>
                <QRCodeCanvas
                  value={`${window.location.protocol}//${window.location.host}/sports-meet/live?meetId=${qrData.id}`}
                  size={180}
                  style={{ margin: '0 auto' }}
                />
                <div style={{ marginTop: 12, color: '#666', fontSize: 12 }}>
                  无需登录，扫码实时查看战报和积分榜
                </div>
              </div>
            </Card>

            <Alert
              message="打印建议"
              description="如需张贴在校内，请前往「报表中心」打印官方高清宣传海报。"
              type="info"
              showIcon
            />
          </div>
        )}
      </Modal>
    </div>
  )
}

export default SportsMeetList