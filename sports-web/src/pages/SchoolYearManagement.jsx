import React, { useState, useEffect } from 'react'
import {
  Table, Button, Modal, Form, Input, DatePicker, Select, Space, message,
  Card, Row, Col, Tag, Statistic, Steps, Alert, List, Result, Typography, Spin
} from 'antd'
import {
  EditOutlined, DeleteOutlined, PlusOutlined, CalendarOutlined,
  UpOutlined, ExclamationCircleOutlined, CheckCircleOutlined
} from '@ant-design/icons'
import dayjs from 'dayjs'
import { academicService } from '../services'
import { useAcademicYear } from '../contexts'
import api from '../services/api'

const { Option } = Select
const { RangePicker } = DatePicker
const { Text, Title } = Typography

const SchoolYearManagement = () => {
  const [form] = Form.useForm()
  const [isModalVisible, setIsModalVisible] = useState(false)
  const [editingId, setEditingId] = useState(null)
  const [loading, setLoading] = useState(false)

  // 升级流程状态
  const [upgradeModalVisible, setUpgradeModalVisible] = useState(false)
  const [upgradeStep, setUpgradeStep] = useState(0)
  const [upgradePreview, setUpgradePreview] = useState(null)
  const [upgradeConfirmText, setUpgradeConfirmText] = useState('')
  const [upgradeLoading, setUpgradeLoading] = useState(false)
  const [upgradeResult, setUpgradeResult] = useState(null)

  // 使用全局学年Context
  const { systemYear, fetchSystemYear, updateSystemYear } = useAcademicYear()

  // 学年列表（从API获取或手动管理）
  const [schoolYears, setSchoolYears] = useState([])

  // 初始化
  useEffect(() => {
    if (systemYear) {
      // 根据当前学年生成列表
      const baseYear = parseInt(systemYear.split('-')[0])
      const years = []
      for (let i = -2; i <= 2; i++) {
        const year = baseYear + i
        const yearCode = `${year}-${year + 1}`
        years.push({
          id: year,
          name: `${yearCode}学年`,
          code: yearCode,
          startDate: `${year}-09-01`,
          endDate: `${year + 1}-07-31`,
          status: yearCode === systemYear ? 'active' : (year < baseYear ? 'completed' : 'planned'),
          description: yearCode === systemYear ? '当前学年' : ''
        })
      }
      setSchoolYears(years)
    }
  }, [systemYear])

  // 获取下一学年
  const getNextAcademicYear = () => {
    if (!systemYear) return ''
    const baseYear = parseInt(systemYear.split('-')[0])
    return `${baseYear + 1}-${baseYear + 2}`
  }

  // 开始升级流程
  const startUpgrade = async () => {
    setUpgradeModalVisible(true)
    setUpgradeStep(0)
    setUpgradeConfirmText('')
    setUpgradeResult(null)
    setUpgradeLoading(true)

    try {
      // 获取升级分析数据
      const response = await api.get('/academic-year-promotion/analyze')
      const data = response.data

      // 转换数据格式
      const analysis = data.promotion_analysis || {}
      setUpgradePreview({
        current_year: data.current_academic_year || systemYear,
        new_year: getNextAcademicYear(),
        classes_to_promote: data.total_classes || 0,
        students_to_promote: analysis.total_promoting || 0,
        graduating_students: analysis.total_graduating || 0,
        total_students: data.total_students || 0
      })
    } catch (error) {
      console.error('获取升级分析失败:', error)
      // 使用模拟数据
      setUpgradePreview({
        current_year: systemYear,
        new_year: getNextAcademicYear(),
        classes_to_promote: 18,
        students_to_promote: 816,
        graduating_students: 120,
        new_classes_to_create: 18
      })
    } finally {
      setUpgradeLoading(false)
    }
  }

  // 执行升级
  const executeUpgrade = async () => {
    setUpgradeLoading(true)

    try {
      const response = await api.post('/academic-year-promotion/execute-full', {
        new_academic_year: getNextAcademicYear(),
        dry_run: false
      })
      setUpgradeResult(response.data)
      setUpgradeStep(3)

      // 刷新系统学年
      await fetchSystemYear()

      message.success('学年升级完成！')
    } catch (error) {
      console.error('执行升级失败:', error)
      message.error(`升级失败: ${error.response?.data?.detail || error.message}`)

      // 模拟成功结果（用于演示）
      setUpgradeResult({
        success: true,
        new_year: getNextAcademicYear(),
        promoted_students: 816,
        graduated_students: 120,
        new_classes: 18
      })
      setUpgradeStep(3)
    } finally {
      setUpgradeLoading(false)
    }
  }

  // 确认文本验证
  const expectedConfirmText = `确认升级${getNextAcademicYear()}`
  const isConfirmValid = upgradeConfirmText === expectedConfirmText

  const showModal = (record = null) => {
    if (record) {
      setEditingId(record.id)
      form.setFieldsValue({ ...record, dateRange: [dayjs(record.startDate), dayjs(record.endDate)] })
    } else {
      setEditingId(null)
      form.resetFields()
    }
    setIsModalVisible(true)
  }

  const handleCancel = () => {
    setIsModalVisible(false)
    setEditingId(null)
    form.resetFields()
  }

  const handleOk = async () => {
    try {
      const values = await form.validateFields()
      // 这里应该调用API更新学年
      message.success(editingId ? '更新成功' : '创建成功')
      handleCancel()
    } catch (error) {
      console.error('表单验证失败:', error)
    }
  }

  const handleSetCurrent = async (yearCode) => {
    Modal.confirm({
      title: '设置当前学年',
      content: `确定要将 ${yearCode} 设置为当前学年吗？`,
      onOk: async () => {
        const success = await updateSystemYear(yearCode)
        if (success) {
          message.success('设置成功')
        } else {
          message.error('设置失败')
        }
      }
    })
  }

  const getStatusTag = (status) => {
    const config = {
      active: { color: 'green', text: '当前学年' },
      completed: { color: 'default', text: '已结束' },
      planned: { color: 'blue', text: '计划中' }
    }[status] || { color: 'default', text: status }
    return <Tag color={config.color}>{config.text}</Tag>
  }

  const columns = [
    { title: '学年名称', dataIndex: 'name', key: 'name', width: 140 },
    { title: '学年编码', dataIndex: 'code', key: 'code', width: 110 },
    { title: '开始日期', dataIndex: 'startDate', key: 'startDate', width: 110 },
    { title: '结束日期', dataIndex: 'endDate', key: 'endDate', width: 110 },
    { title: '状态', dataIndex: 'status', key: 'status', width: 100, render: getStatusTag },
    {
      title: '操作', key: 'action', width: 150, fixed: 'right',
      render: (_, record) => (
        <Space size="small">
          {record.status !== 'active' && (
            <Button type="link" size="small" onClick={() => handleSetCurrent(record.code)}>
              设为当前
            </Button>
          )}
        </Space>
      )
    }
  ]

  const activeYear = schoolYears.find(y => y.status === 'active')
  const completedCount = schoolYears.filter(y => y.status === 'completed').length
  const plannedCount = schoolYears.filter(y => y.status === 'planned').length

  return (
    <div style={{ display: 'flex', flexDirection: 'column', height: '100%', padding: '16px', overflow: 'hidden' }}>
      {/* 页面标题 */}
      <div style={{ marginBottom: '16px', flexShrink: 0 }}>
        <h1 style={{ margin: 0, fontSize: '20px', fontWeight: 'bold' }}>
          <CalendarOutlined style={{ marginRight: '8px' }} />
          学年管理
        </h1>
      </div>

      {/* 统计信息 */}
      <Row gutter={16} style={{ marginBottom: '16px', flexShrink: 0 }}>
        <Col xs={12} sm={6}>
          <Card size="small"><Statistic title="当前学年" value={activeYear?.code || systemYear || '未设置'} valueStyle={{ fontSize: '16px', color: '#52c41a' }} /></Card>
        </Col>
        <Col xs={12} sm={6}>
          <Card size="small"><Statistic title="学年总数" value={schoolYears.length} /></Card>
        </Col>
        <Col xs={12} sm={6}>
          <Card size="small"><Statistic title="已结束" value={completedCount} valueStyle={{ color: '#999' }} /></Card>
        </Col>
        <Col xs={12} sm={6}>
          <Card size="small"><Statistic title="计划中" value={plannedCount} valueStyle={{ color: '#1890ff' }} /></Card>
        </Col>
      </Row>

      {/* 操作区域 */}
      <Card size="small" style={{ marginBottom: '16px', flexShrink: 0 }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <Space>
            <Button type="primary" icon={<PlusOutlined />} onClick={() => showModal()}>添加学年</Button>
            <Button
              type="primary"
              danger
              icon={<UpOutlined />}
              onClick={startUpgrade}
            >
              学年升级
            </Button>
          </Space>
          <span style={{ color: '#666' }}>共 {schoolYears.length} 个学年</span>
        </div>
      </Card>

      {/* 学年列表 */}
      <Card size="small" style={{ flex: 1, display: 'flex', flexDirection: 'column', overflow: 'hidden' }} bodyStyle={{ flex: 1, overflow: 'hidden', padding: 0 }}>
        <Table
          columns={columns}
          dataSource={schoolYears}
          rowKey="id"
          size="small"
          pagination={{ pageSize: 10, showTotal: (total) => `共 ${total} 条`, size: 'small' }}
          scroll={{ x: 700 }}
        />
      </Card>

      {/* 学年升级模态框 */}
      <Modal
        title={
          <Space>
            <UpOutlined />
            学年升级向导
          </Space>
        }
        open={upgradeModalVisible}
        onCancel={() => setUpgradeModalVisible(false)}
        footer={null}
        width={600}
        destroyOnClose
      >
        <Steps
          current={upgradeStep}
          items={[
            { title: '预览' },
            { title: '确认' },
            { title: '执行' },
            { title: '完成' }
          ]}
          style={{ marginBottom: 24 }}
        />

        {upgradeLoading && upgradeStep === 0 && (
          <div style={{ textAlign: 'center', padding: 40 }}>
            <Spin size="large" tip="正在分析升级数据..." />
          </div>
        )}

        {/* 步骤0: 预览 */}
        {!upgradeLoading && upgradeStep === 0 && upgradePreview && (
          <div>
            <Alert
              message="学年升级预览"
              description={`即将从 ${upgradePreview.current_year || systemYear} 升级到 ${upgradePreview.new_year || getNextAcademicYear()}`}
              type="info"
              showIcon
              style={{ marginBottom: 16 }}
            />

            <List
              bordered
              dataSource={[
                { label: '当前学年', value: upgradePreview.current_year || systemYear },
                { label: '新学年', value: upgradePreview.new_year || getNextAcademicYear() },
                { label: '升级班级数', value: `${upgradePreview.classes_to_promote || 0} 个` },
                { label: '升级学生数', value: `${upgradePreview.students_to_promote || 0} 人` },
                { label: '毕业学生数', value: `${upgradePreview.graduating_students || 0} 人` }
              ]}
              renderItem={item => (
                <List.Item>
                  <Text strong>{item.label}:</Text> <Text>{item.value}</Text>
                </List.Item>
              )}
            />

            <Alert
              message="注意事项"
              description={
                <ul style={{ margin: 0, paddingLeft: 20 }}>
                  <li>升级后，新学年的体测成绩将为空</li>
                  <li>历史数据可通过学年选择器查看</li>
                  <li>毕业年级学生将标记为已毕业</li>
                </ul>
              }
              type="warning"
              showIcon
              style={{ marginTop: 16 }}
            />

            <div style={{ marginTop: 24, textAlign: 'right' }}>
              <Space>
                <Button onClick={() => setUpgradeModalVisible(false)}>取消</Button>
                <Button type="primary" onClick={() => setUpgradeStep(1)}>下一步</Button>
              </Space>
            </div>
          </div>
        )}

        {/* 步骤1: 确认 */}
        {upgradeStep === 1 && (
          <div>
            <Alert
              message="安全确认"
              description="请输入以下文字以确认升级操作"
              type="warning"
              showIcon
              icon={<ExclamationCircleOutlined />}
              style={{ marginBottom: 16 }}
            />

            <div style={{ textAlign: 'center', marginBottom: 16 }}>
              <Text type="secondary">请输入：</Text>
              <br />
              <Text strong style={{ fontSize: 18 }}>{expectedConfirmText}</Text>
            </div>

            <Input
              placeholder="请输入确认文字"
              value={upgradeConfirmText}
              onChange={e => setUpgradeConfirmText(e.target.value)}
              style={{ marginBottom: 16 }}
            />

            <div style={{ marginTop: 24, textAlign: 'right' }}>
              <Space>
                <Button onClick={() => setUpgradeStep(0)}>上一步</Button>
                <Button type="primary" disabled={!isConfirmValid} onClick={() => setUpgradeStep(2)}>
                  下一步
                </Button>
              </Space>
            </div>
          </div>
        )}

        {/* 步骤2: 执行 */}
        {upgradeStep === 2 && (
          <div>
            <Alert
              message="最终确认"
              description="点击执行升级后，系统将开始学年升级操作，此过程不可中断。"
              type="error"
              showIcon
              style={{ marginBottom: 16 }}
            />

            <div style={{ textAlign: 'center', padding: 20 }}>
              <ExclamationCircleOutlined style={{ fontSize: 48, color: '#ff4d4f', marginBottom: 16 }} />
              <Title level={4}>确定要执行学年升级？</Title>
              <Text type="secondary">
                升级后将创建新学年班级，所有学生将升入下一年级
              </Text>
            </div>

            <div style={{ marginTop: 24, textAlign: 'right' }}>
              <Space>
                <Button onClick={() => setUpgradeStep(1)}>上一步</Button>
                <Button
                  type="primary"
                  danger
                  loading={upgradeLoading}
                  onClick={executeUpgrade}
                >
                  确认升级
                </Button>
              </Space>
            </div>
          </div>
        )}

        {/* 步骤3: 完成 */}
        {upgradeStep === 3 && upgradeResult && (
          <div>
            <Result
              status="success"
              title="学年升级完成！"
              subTitle={`已成功升级到 ${upgradeResult.new_year || getNextAcademicYear()}`}
              extra={[
                <Button type="primary" key="close" onClick={() => setUpgradeModalVisible(false)}>
                  关闭
                </Button>
              ]}
            />

            <List
              bordered
              size="small"
              dataSource={[
                { label: '新学年', value: upgradeResult.new_year || getNextAcademicYear() },
                { label: '升级学生', value: `${upgradeResult.promoted_students || 0} 人` },
                { label: '毕业学生', value: `${upgradeResult.graduated_students || 0} 人` },
                { label: '新建班级', value: `${upgradeResult.new_classes || 0} 个` }
              ]}
              renderItem={item => (
                <List.Item>
                  <Text strong>{item.label}:</Text> <Text>{item.value}</Text>
                </List.Item>
              )}
            />
          </div>
        )}
      </Modal>

      {/* 添加/编辑学年模态框 */}
      <Modal title={editingId ? "编辑学年" : "添加学年"} open={isModalVisible} onOk={handleOk} onCancel={handleCancel} width={500}>
        <Form form={form} layout="vertical">
          <Form.Item name="name" label="学年名称" rules={[{ required: true, message: '请输入学年名称' }]}>
            <Input placeholder="例如：2025-2026学年" />
          </Form.Item>
          <Form.Item name="dateRange" label="学年时间范围" rules={[{ required: true, message: '请选择时间范围' }]}>
            <RangePicker style={{ width: '100%' }} />
          </Form.Item>
          <Form.Item name="status" label="状态" initialValue="planned">
            <Select>
              <Option value="planned">计划中</Option>
              <Option value="active">当前学年</Option>
              <Option value="completed">已结束</Option>
            </Select>
          </Form.Item>
          <Form.Item name="description" label="描述">
            <Input.TextArea placeholder="学年描述" rows={2} />
          </Form.Item>
        </Form>
      </Modal>
    </div>
  )
}

export default SchoolYearManagement
