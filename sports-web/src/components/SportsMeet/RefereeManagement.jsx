import React, { useState, useEffect, useRef, useMemo } from 'react'
import {
  Table, Button, Modal, Form, Input, Select, Space, Typography,
  message, Tag, Upload, Divider, Card, Row, Col, Statistic, Empty
} from 'antd'
import {
  EditOutlined,
  DeleteOutlined,
  PlusOutlined,
  ImportOutlined,
  ExportOutlined,
  PrinterOutlined,
  SearchOutlined,
  TeamOutlined,
  TrophyOutlined
} from '@ant-design/icons'
import { useSelector, useDispatch } from 'react-redux'
import {
  fetchReferees,
  createReferee,
  updateReferee,
  deleteReferee,
  importReferees,
  fetchEvents
} from '../../store/sportsMeetSlice'
import { useReactToPrint } from 'react-to-print'
import * as XLSX from 'xlsx'
import RefereeCardTemplate from './Referee/RefereeCardTemplate'

const { Title, Text } = Typography
const { Option } = Select

const RefereeManagement = () => {
  const [form] = Form.useForm()
  const dispatch = useDispatch()
  const [isModalVisible, setIsModalVisible] = useState(false)
  const [editingId, setEditingId] = useState(null)
  const [searchText, setSearchText] = useState('')
  const [specialtyFilter, setSpecialtyFilter] = useState(null)

  const { referees = { items: [], loading: false }, sportsMeets, events = { items: [] } } = useSelector(state => state.sportsMeet || {})
  const currentMeet = sportsMeets?.current || (sportsMeets?.items && sportsMeets.items[0])

  const printRef = useRef()
  const handlePrint = useReactToPrint({
    contentRef: printRef,
    documentTitle: `${currentMeet?.name || ''}-裁判员证件`,
  })

  // 加载数据
  useEffect(() => {
    if (currentMeet?.id) {
      dispatch(fetchReferees(currentMeet.id))
      dispatch(fetchEvents({ meetId: currentMeet.id }))
    }
  }, [currentMeet, dispatch])

  // 统计属性
  const stats = useMemo(() => {
    const items = referees.items || []
    return {
      total: items.length,
      assigned: items.filter(r => r.assigned_events?.length > 0).length,
      track: items.filter(r => r.specialty === '径赛').length,
      field: items.filter(r => r.specialty === '田赛').length
    }
  }, [referees.items])

  // 过滤后的列表
  const filteredData = useMemo(() => {
    let items = Array.isArray(referees.items) ? referees.items : []
    if (searchText) {
      const keyword = searchText.toLowerCase()
      items = items.filter(r => r.name?.toLowerCase().includes(keyword))
    }
    if (specialtyFilter) {
      items = items.filter(r => r.specialty === specialtyFilter)
    }
    return items
  }, [referees.items, searchText, specialtyFilter])

  // 显示创建/编辑模态框
  const showModal = (record = null) => {
    if (record) {
      setEditingId(record.id)
      form.setFieldsValue({
        name: record.name,
        gender: record.gender,
        specialty: record.specialty,
        phone: record.phone,
        work_type: record.work_type,
        assigned_events: record.assigned_events || [],
        remarks: record.remarks
      })
    } else {
      setEditingId(null)
      form.resetFields()
    }
    setIsModalVisible(true)
  }

  // 保存裁判员
  const handleOk = () => {
    form.validateFields()
      .then(values => {
        const refereeData = {
          ...values,
          sports_meet_id: currentMeet.id
        }

        if (editingId) {
          dispatch(updateReferee({ meetId: currentMeet.id, refereeId: editingId, refereeData }))
            .unwrap()
            .then(() => {
              message.success('裁判员更新成功')
              setIsModalVisible(false)
            })
        } else {
          dispatch(createReferee(refereeData))
            .unwrap()
            .then(() => {
              message.success('裁判员创建成功')
              setIsModalVisible(false)
            })
        }
      })
  }

  // 删除裁判员
  const handleDelete = (id) => {
    Modal.confirm({
      title: '确认删除',
      content: '您确定要删除这个裁判员吗？',
      okText: '确认',
      okType: 'danger',
      cancelText: '取消',
      onOk: () => {
        dispatch(deleteReferee({ meetId: currentMeet.id, refereeId: id }))
          .unwrap()
          .then(() => message.success('裁判员删除成功'))
      }
    })
  }

  // 真实 Excel 导入
  const handleImport = (file) => {
    const reader = new FileReader()
    reader.onload = (e) => {
      try {
        const data = e.target.result
        const workbook = XLSX.read(data, { type: 'binary' })
        const sheetName = workbook.SheetNames[0]
        const sheet = workbook.Sheets[sheetName]
        const json = XLSX.utils.sheet_to_json(sheet)

        if (json.length === 0) {
          message.warning('Excel 文件中没有有效数据')
          return
        }

        // 格式转换：处理表头映射
        const processedReferees = json.map(row => ({
          name: row['姓名'] || row['name'],
          gender: row['性别'] || row['gender'] || '男',
          phone: row['电话'] || row['联系电话'] || row['phone'],
          specialty: row['类别'] || row['专业分类'] || row['specialty'],
          work_type: row['职责'] || row['工作性质'] || row['work_type'],
          remarks: row['备注'] || row['remarks'],
          sports_meet_id: currentMeet.id
        }))

        dispatch(importReferees({ meetId: currentMeet.id, referees: processedReferees }))
          .unwrap()
          .then(() => message.success(`成功导入 ${processedReferees.length} 名裁判员`))
          .catch(err => message.error('导入失败: ' + err))
      } catch (error) {
        console.error('Excel 解析失败:', error)
        message.error('Excel 文件解析失败，请检查文件格式')
      }
    }
    reader.readAsBinaryString(file)
    return false
  }

  // 导出数据（兼做模版）
  const handleExport = () => {
    // 定义导出数据
    const items = filteredData.length > 0 ? filteredData : [
      { name: '示例裁判', gender: '男', phone: '13800000000', specialty: '径赛', work_type: '发令员', remarks: '示例备注' }
    ]

    const exportData = items.map(r => ({
      '姓名': r.name,
      '性别': r.gender,
      '联系电话': r.phone,
      '类别': r.specialty,
      '职责': r.work_type,
      '备注': r.remarks
    }))

    const worksheet = XLSX.utils.json_to_sheet(exportData)
    const workbook = XLSX.utils.book_new()
    XLSX.utils.book_append_sheet(workbook, worksheet, '裁判员列表')

    // 下载文件
    XLSX.writeFile(workbook, `${currentMeet?.name || '运动会'}-裁判员名册.xlsx`)
    message.success('导出成功，可用此文件作为导入模版')
  }

  const columns = [
    {
      title: '姓名',
      dataIndex: 'name',
      key: 'name',
      width: 120,
      render: (text, record) => (
        <Space>
          <Text strong>{text}</Text>
          {record.gender === '女' ? <Tag color="pink">女</Tag> : <Tag color="blue">男</Tag>}
        </Space>
      )
    },
    {
      title: '类别',
      dataIndex: 'specialty',
      key: 'specialty',
      width: 100,
      render: text => <Tag color="cyan">{text || '未分类'}</Tag>
    },
    {
      title: '职责',
      dataIndex: 'work_type',
      key: 'work_type',
      width: 120,
      render: text => <Text type="secondary">{text || '-'}</Text>
    },
    {
      title: '负责项目',
      dataIndex: 'assigned_events',
      key: 'assigned_events',
      render: (eventIds) => (
        <Space wrap>
          {(eventIds || []).map(id => {
            const event = events.items.find(e => e.id === id)
            return <Tag color="processing" key={id}>{event?.name || id}</Tag>
          })}
          {(eventIds || []).length === 0 && <Text type="secondary" italic style={{ fontSize: 12 }}>未分配</Text>}
        </Space>
      )
    },
    {
      title: '录入口令',
      key: 'codes',
      width: 180,
      render: (_, record) => (
        <div style={{ fontSize: 11 }}>
          {(record.assigned_events || []).slice(0, 3).map(id => {
            const event = events.items.find(e => e.id === id);
            return (
              <div key={id} style={{ color: '#fa8c16' }}>
                {event?.name}: <Text strong style={{ color: '#fa8c16' }}>{event?.referee_code || '8888'}</Text>
              </div>
            );
          })}
          {(record.assigned_events || []).length > 3 && <Text type="secondary">...</Text>}
        </div>
      )
    },
    {
      title: '操作',
      key: 'action',
      width: 120,
      fixed: 'right',
      render: (_, record) => (
        <Space size="middle">
          <Button type="link" icon={<EditOutlined />} onClick={() => showModal(record)} style={{ padding: 0 }}>
            编辑
          </Button>
          <Button type="link" danger icon={<DeleteOutlined />} onClick={() => handleDelete(record.id)} style={{ padding: 0 }}>
            删除
          </Button>
        </Space>
      )
    }
  ]

  return (
    <div style={{ padding: 12 }}>
      {/* 顶部上下文 */}
      <div style={{ marginBottom: 24 }}>
        <Title level={2} style={{ margin: 0 }}>裁判管理</Title>
        <Text type="secondary" style={{ fontSize: 16 }}>{currentMeet?.name || '正在加载运动会...'}</Text>
      </div>

      {/* 统计概览 */}
      <Row gutter={16} style={{ marginBottom: 16 }}>
        <Col span={6}>
          <Card size="small" bordered={false} style={{ background: '#f0f5ff' }}>
            <Statistic title="裁判员总数" value={stats.total} prefix={<TeamOutlined />} valueStyle={{ color: '#1890ff' }} />
          </Card>
        </Col>
        <Col span={6}>
          <Card size="small" bordered={false} style={{ background: '#f6ffed' }}>
            <Statistic title="已分配项目" value={stats.assigned} prefix={<TrophyOutlined />} valueStyle={{ color: '#52c41a' }} />
          </Card>
        </Col>
        <Col span={6}>
          <Card size="small" bordered={false} style={{ background: '#fff7e6' }}>
            <Statistic title="径赛裁判" value={stats.track} valueStyle={{ color: '#fa8c16' }} />
          </Card>
        </Col>
        <Col span={6}>
          <Card size="small" bordered={false} style={{ background: '#e6fffb' }}>
            <Statistic title="田赛裁判" value={stats.field} valueStyle={{ color: '#13c2c2' }} />
          </Card>
        </Col>
      </Row>

      <Card size="small" title="裁判员配置中心" extra={
        <Space>
          <Button icon={<ExportOutlined />} onClick={handleExport}>数据导出</Button>
          <Upload showUploadList={false} beforeUpload={handleImport}>
            <Button icon={<ImportOutlined />}>Excel 导入</Button>
          </Upload>
          <Button type="primary" icon={<PlusOutlined />} onClick={() => showModal()}>
            新增裁判
          </Button>
        </Space>
      }>
        {/* 筛选区域 */}
        <div style={{ marginBottom: 16, display: 'flex', justifyContent: 'space-between' }}>
          <Space>
            <Input
              placeholder="搜索姓名"
              prefix={<SearchOutlined />}
              style={{ width: 200 }}
              value={searchText}
              onChange={e => setSearchText(e.target.value)}
              allowClear
            />
            <Select
              placeholder="分类筛选"
              style={{ width: 120 }}
              allowClear
              value={specialtyFilter}
              onChange={setSpecialtyFilter}
            >
              <Option value="径赛">径赛</Option>
              <Option value="田赛">田赛</Option>
              <Option value="团体">团体</Option>
              <Option value="后勤">后勤</Option>
            </Select>
          </Space>
          <Button icon={<PrinterOutlined />} onClick={handlePrint} disabled={filteredData.length === 0}>
            打印证件 ({filteredData.length})
          </Button>
        </div>

        <Table
          columns={columns}
          dataSource={filteredData}
          rowKey="id"
          loading={referees.loading}
          bordered
          size="small"
          pagination={{ pageSize: 20 }}
          locale={{ emptyText: <Empty description="暂无裁判员数据" /> }}
          scroll={{ x: 1000 }}
        />
      </Card>

      {/* 编辑模态框 */}
      <Modal
        title={editingId ? "编辑裁判员信息" : "录入名裁判员"}
        open={isModalVisible}
        onOk={handleOk}
        onCancel={() => setIsModalVisible(false)}
        width={700}
        okText="保存"
        cancelText="取消"
      >
        <Form form={form} layout="vertical" initialValues={{ gender: '男' }}>
          <Row gutter={16}>
            <Col span={8}>
              <Form.Item name="name" label="姓名" rules={[{ required: true, message: '请输入姓名' }]}>
                <Input placeholder="姓名" />
              </Form.Item>
            </Col>
            <Col span={8}>
              <Form.Item name="gender" label="性别">
                <Select>
                  <Option value="男">男</Option>
                  <Option value="女">女</Option>
                </Select>
              </Form.Item>
            </Col>
            <Col span={8}>
              <Form.Item name="phone" label="联系电话">
                <Input placeholder="可选" />
              </Form.Item>
            </Col>
          </Row>

          <Row gutter={16}>
            <Col span={12}>
              <Form.Item name="specialty" label="专业分类">
                <Select placeholder="分类">
                  <Option value="径赛">径赛</Option>
                  <Option value="田赛">田赛</Option>
                  <Option value="团体">团体</Option>
                  <Option value="后勤">后勤</Option>
                </Select>
              </Form.Item>
            </Col>
            <Col span={12}>
              <Form.Item name="work_type" label="主要职责">
                <Input placeholder="如: 发令员、计时员" />
              </Form.Item>
            </Col>
          </Row>

          <Form.Item name="assigned_events" label="负责项目 (决定裁判证上显示的口令)">
            <Select
              mode="multiple"
              placeholder="可多选项目"
              style={{ width: '100%' }}
              allowClear
            >
              {events.items?.map(e => (
                <Option key={e.id} value={e.id}>{e.name}</Option>
              ))}
            </Select>
          </Form.Item>

          <Form.Item name="remarks" label="工作详细说明">
            <Input.TextArea rows={3} placeholder="备注信息" />
          </Form.Item>
        </Form>
      </Modal>

      {/* 隐藏的打印区域 */}
      <div style={{ display: 'none' }}>
        <RefereeCardTemplate
          ref={printRef}
          referees={filteredData}
          events={events.items || []}
          sportsMeetName={currentMeet?.name}
        />
      </div>
    </div>
  )
}

export default RefereeManagement
