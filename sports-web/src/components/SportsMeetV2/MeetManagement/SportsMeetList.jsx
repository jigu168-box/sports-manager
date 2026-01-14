import React, { useState, useEffect } from 'react'
import { 
  Card, 
  Table, 
  Button, 
  Space, 
  Modal, 
  Form, 
  Input, 
  DatePicker, 
  Select,
  Tag,
  message,
  Popconfirm
} from 'antd'
import { 
  PlusOutlined, 
  EditOutlined, 
  DeleteOutlined, 
  EyeOutlined,
  SettingOutlined
} from '@ant-design/icons'
import { useSelector, useDispatch } from 'react-redux'
import { 
  fetchSportsMeets, 
  createSportsMeetV2, 
  updateSportsMeetV2, 
  deleteSportsMeetV2,
  setCurrentSportsMeetV2
} from '../../../store/sportsMeetSlice'
import dayjs from 'dayjs'

const { Option } = Select
const { RangePicker } = DatePicker
const { TextArea } = Input

const SportsMeetList = () => {
  const dispatch = useDispatch()
  const { sportsMeets = { items: [] }, loading } = useSelector(state => state.sportsMeet || {})
  const [form] = Form.useForm()
  const [modalVisible, setModalVisible] = useState(false)
  const [editingMeet, setEditingMeet] = useState(null)

  useEffect(() => {
    dispatch(fetchSportsMeets())
;  }, [dispatch]);

  const handleAdd = () => {
    setEditingMeet(null)
    form.resetFields()
    setModalVisible(true)
  }

  const handleEdit = (record) => {
    setEditingMeet(record)
    form.setFieldsValue({
      ...record,
      dateRange: record.startDate && record.endDate ? [
        dayjs(record.startDate),
        dayjs(record.endDate)
      ] : null,
      registrationRange: record.registrationStart && record.registrationEnd ? [
        dayjs(record.registrationStart),
        dayjs(record.registrationEnd)
      ] : null
    })
    setModalVisible(true)
  }

  const handleDelete = async (id) => {
    try {
      await dispatch(deleteSportsMeet(id)).unwrap()
      message.success('删除成功')
    } catch (error) {
      message.error('删除失败：' + error.message)
    }
  }

  const handleView = (record) => {
    dispatch(setCurrentSportsMeet(record))
    // 这里可以跳转到详情页面或打开详情模态框
    message.info('查看运动会详情')
  }

  const handleSubmit = async (values) => {
    try {
      const submitData = {
        ...values,
        startDate: values.dateRange ? values.dateRange[0].format('YYYY-MM-DD') : null,
        endDate: values.dateRange ? values.dateRange[1].format('YYYY-MM-DD') : null,
        registrationStart: values.registrationRange ? values.registrationRange[0].format('YYYY-MM-DD HH:mm:ss') : null,
        registrationEnd: values.registrationRange ? values.registrationRange[1].format('YYYY-MM-DD HH:mm:ss') : null
      }
      delete submitData.dateRange
      delete submitData.registrationRange
      
      if (editingMeet) {
        await dispatch(updateSportsMeet({ ...submitData, id: editingMeet.id })).unwrap()
        message.success('更新成功')
      } else {
        await dispatch(createSportsMeet(submitData)).unwrap()
        message.success('创建成功')
      }
      setModalVisible(false)
      form.resetFields()
    } catch (error) {
      message.error('操作失败：' + error.message)
    }
  }

  const getStatusColor = (status) => {
    switch (status) {
      case 'planning': return 'orange'
      case 'registration': return 'blue'
      case 'ongoing': return 'green'
      case 'finished': return 'default'
      default: return 'default'
    }
  }

  const getStatusText = (status) => {
    switch (status) {
      case 'planning': return '筹备中'
      case 'registration': return '报名中'
      case 'ongoing': return '进行中'
      case 'finished': return '已结束'
      default: return '未知'
    }
  }

  const columns = [
    {
      title: '运动会名称',
      dataIndex: 'name',
      key: 'name',
      width: 200,
      ellipsis: true
    },
    {
      title: '举办日期',
      key: 'dateRange',
      width: 180,
      render: (_, record) => (
        <div>
          <div>{record.startDate}</div>
          <div style={{ color: '#666', fontSize: '12px' }}>至 {record.endDate}</div>
        </div>
      )
    },
    {
      title: '状态',
      dataIndex: 'status',
      key: 'status',
      width: 100,
      render: (status) => (
        <Tag color={getStatusColor(status)}>
          {getStatusText(status)}
        </Tag>
      )
    },
    {
      title: '场地',
      dataIndex: 'venue',
      key: 'venue',
      width: 150,
      ellipsis: true
    },
    {
      title: '主办方',
      dataIndex: 'organizer',
      key: 'organizer',
      width: 120,
      ellipsis: true
    },
    {
      title: '报名时间',
      key: 'registrationRange',
      width: 180,
      render: (_, record) => (
        <div style={{ fontSize: '12px' }}>
          <div>{record.registrationStart}</div>
          <div style={{ color: '#666' }}>至 {record.registrationEnd}</div>
        </div>
      )
    },
    {
      title: '描述',
      dataIndex: 'description',
      key: 'description',
      width: 200,
      ellipsis: true
    },
    {
      title: '操作',
      key: 'action',
      width: 200,
      render: (_, record) => (
        <Space size="small">
          <Button 
            type="link" 
            icon={<EyeOutlined />} 
            onClick={() => handleView(record)}
          >
            查看
          </Button>
          <Button 
            type="link" 
            icon={<EditOutlined />} 
            onClick={() => handleEdit(record)}
          >
            编辑
          </Button>
          <Popconfirm
            title="确定要删除这个运动会吗？"
            onConfirm={() => handleDelete(record.id)}
            okText="确定"
            cancelText="取消"
          >
            <Button 
              type="link" 
              danger 
              icon={<DeleteOutlined />}
            >
              删除
            </Button>
          </Popconfirm>
        </Space>
      )
    }
  ]

  return (
    <Card 
      title="运动会管理" 
      extra={
        <Button 
          type="primary" 
          icon={<PlusOutlined />} 
          onClick={handleAdd}
        >
          新建运动会
        </Button>
      }
    >
      <Table
        columns={columns}
        dataSource={sportsMeets??.items || []}
        loading={loading}
        rowKey="id"
        pagination={{
          total: sportsMeets.total,
          pageSize: 10,
          showSizeChanger: true,
          showQuickJumper: true,
          showTotal: (total) => `共 ${total} 条记录`
        }}
        scroll={{ x: 1200 }}
      />

      <Modal
        title={editingMeet ? '编辑运动会' : '新建运动会'}
        open={modalVisible}
        onCancel={() => setModalVisible(false)}
        onOk={() => form.submit()}
        width={800}
      >
        <Form
          form={form}
          layout="vertical"
          onFinish={handleSubmit}
        >
          <Form.Item
            name="name"
            label="运动会名称"
            rules={[{ required: true, message: '请输入运动会名称' }]}
          >
            <Input placeholder="请输入运动会名称" />
          </Form.Item>

          <Form.Item
            name="description"
            label="运动会描述"
          >
            <TextArea 
              rows={3} 
              placeholder="请输入运动会描述" 
            />
          </Form.Item>

          <Form.Item
            name="dateRange"
            label="举办日期"
            rules={[{ required: true, message: '请选择举办日期' }]}
          >
            <RangePicker style={{ width: '100%' }} />
          </Form.Item>

          <Form.Item
            name="registrationRange"
            label="报名时间"
            rules={[{ required: true, message: '请选择报名时间' }]}
          >
            <RangePicker 
              showTime 
              style={{ width: '100%' }}
              format="YYYY-MM-DD HH:mm:ss"
            />
          </Form.Item>

          <Form.Item
            name="venue"
            label="比赛场地"
            rules={[{ required: true, message: '请输入比赛场地' }]}
          >
            <Input placeholder="请输入比赛场地" />
          </Form.Item>

          <Form.Item
            name="organizer"
            label="主办方"
            rules={[{ required: true, message: '请输入主办方' }]}
          >
            <Input placeholder="请输入主办方" />
          </Form.Item>

          <Form.Item
            name="status"
            label="运动会状态"
            rules={[{ required: true, message: '请选择运动会状态' }]}
          >
            <Select placeholder="请选择运动会状态">
              <Option value="planning">筹备中</Option>
              <Option value="registration">报名中</Option>
              <Option value="ongoing">进行中</Option>
              <Option value="finished">已结束</Option>
            </Select>
          </Form.Item>
        </Form>
      </Modal>
    </Card>
  )
}

;export default SportsMeetList