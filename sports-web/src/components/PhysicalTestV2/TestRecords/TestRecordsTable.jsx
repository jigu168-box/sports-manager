import React, { useState, useEffect } from 'react'
import { 
  Card, 
  Table, 
  Button, 
  Space, 
  Modal, 
  Form, 
  Input, 
  Select, 
  DatePicker, 
  InputNumber,
  Tag,
  message,
  Popconfirm,
  Row,
  Col
} from 'antd'
import { 
  PlusOutlined, 
  EditOutlined, 
  DeleteOutlined, 
  CheckOutlined,
  SearchOutlined,
  DownloadOutlined
} from '@ant-design/icons'
import { useSelector, useDispatch } from 'react-redux'
import { 
  fetchTestRecordsV2, 
  createTestRecordV2, 
  updateTestRecordV2, 
  deleteTestRecordV2,
  approveTestRecordV2
} from '../../../store/physicalTestSlice'
import dayjs from 'dayjs'

const { Option } = Select
const { RangePicker } = DatePicker

const TestRecordsTable = () => {
  const dispatch = useDispatch()
  const { testRecords, testItems, loading } = useSelector(state => state.physicalTest)
  const [form] = Form.useForm()
  const [searchForm] = Form.useForm()
  const [modalVisible, setModalVisible] = useState(false)
  const [editingRecord, setEditingRecord] = useState(null)
  const [filters, setFilters] = useState({})

  useEffect(() => {
    dispatch(fetchTestRecords(filters))
  }, [dispatch, filters])

  const handleAdd = () => {
    setEditingRecord(null)
    form.resetFields()
    setModalVisible(true)
  }

  const handleEdit = (record) => {
    setEditingRecord(record)
    form.setFieldsValue({
      ...record,
      testDate: record.testDate ? dayjs(record.testDate) : null
    })
    setModalVisible(true)
  }

  const handleDelete = async (id) => {
    try {
      await dispatch(deleteTestRecord(id)).unwrap()
      message.success('删除成功')
    } catch (error) {
      message.error('删除失败：' + error.message)
    }
  }

  const handleApprove = async (id) => {
    try {
      await dispatch(approveTestRecord(id)).unwrap()
      message.success('审核成功')
    } catch (error) {
      message.error('审核失败：' + error.message)
    }
  }

  const handleSubmit = async (values) => {
    try {
      const submitData = {
        ...values,
        testDate: values.testDate ? values.testDate.format('YYYY-MM-DD') : null
      }
      
      if (editingRecord) {
        await dispatch(updateTestRecord({ ...submitData, id: editingRecord.id })).unwrap()
        message.success('更新成功')
      } else {
        await dispatch(createTestRecord(submitData)).unwrap()
        message.success('创建成功')
      }
      setModalVisible(false)
      form.resetFields()
    } catch (error) {
      message.error('操作失败：' + error.message)
    }
  }

  const handleSearch = (values) => {
    const searchFilters = {}
    if (values.grade) searchFilters.grade = values.grade
    if (values.className) searchFilters.className = values.className
    if (values.gender) searchFilters.gender = values.gender
    if (values.approved !== undefined) searchFilters.approved = values.approved
    if (values.dateRange) {
      searchFilters.startDate = values.dateRange[0].format('YYYY-MM-DD')
      searchFilters.endDate = values.dateRange[1].format('YYYY-MM-DD')
    }
    setFilters(searchFilters)
  }

  const handleReset = () => {
    searchForm.resetFields()
    setFilters({})
  }

  const columns = [
    {
      title: '学生姓名',
      dataIndex: 'studentName',
      key: 'studentName',
      width: 100
    },
    {
      title: '学籍号',
      dataIndex: 'educationId',
      key: 'educationId',
      width: 120
    },
    {
      title: '性别',
      dataIndex: 'gender',
      key: 'gender',
      width: 60,
      render: (gender) => (
        <Tag color={gender === 'male' ? 'blue' : 'pink'}>
          {gender === 'male' ? '男' : '女'}
        </Tag>
      )
    },
    {
      title: '年级',
      dataIndex: 'grade',
      key: 'grade',
      width: 80
    },
    {
      title: '班级',
      dataIndex: 'className',
      key: 'className',
      width: 100
    },
    {
      title: '测试日期',
      dataIndex: 'testDate',
      key: 'testDate',
      width: 100
    },
    {
      title: '学年',
      dataIndex: 'schoolYearName',
      key: 'schoolYearName',
      width: 120
    },
    {
      title: '总分',
      dataIndex: 'totalScore',
      key: 'totalScore',
      width: 80,
      render: (score) => (
        <span style={{ fontWeight: 'bold' }}>{score}</span>
      )
    },
    {
      title: '成绩等级',
      dataIndex: 'gradeLevel',
      key: 'gradeLevel',
      width: 100,
      render: (level) => {
        const color = level === '优秀' ? 'green' : 
                     level === '良好' ? 'blue' : 
                     level === '及格' ? 'orange' : 'red'
        return <Tag color={color}>{level}</Tag>
      }
    },
    {
      title: '审核状态',
      dataIndex: 'isApproved',
      key: 'isApproved',
      width: 100,
      render: (isApproved, record) => (
        <div>
          <Tag color={isApproved ? 'green' : 'orange'}>
            {isApproved ? '已审核' : '待审核'}
          </Tag>
          {isApproved && record.approvedBy && (
            <div style={{ fontSize: '12px', color: '#666' }}>
              {record.approvedBy}
            </div>
          )}
        </div>
      )
    },
    {
      title: '操作',
      key: 'action',
      width: 200,
      render: (_, record) => (
        <Space size="small">
          <Button 
            type="link" 
            icon={<EditOutlined />} 
            onClick={() => handleEdit(record)}
          >
            编辑
          </Button>
          {!record.isApproved && (
            <Popconfirm
              title="确定要审核通过这条记录吗？"
              onConfirm={() => handleApprove(record.id)}
              okText="确定"
              cancelText="取消"
            >
              <Button 
                type="link" 
                icon={<CheckOutlined />}
              >
                审核
              </Button>
            </Popconfirm>
          )}
          <Popconfirm
            title="确定要删除这条记录吗？"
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
      title="测试记录管理"
      extra={
        <Space>
          <Button icon={<DownloadOutlined />}>导出</Button>
          <Button 
            type="primary" 
            icon={<PlusOutlined />} 
            onClick={handleAdd}
          >
            新增记录
          </Button>
        </Space>
      }
    >
      {/* 搜索表单 */}
      <Card size="small" style={{ marginBottom: 16 }}>
        <Form
          form={searchForm}
          layout="inline"
          onFinish={handleSearch}
        >
          <Form.Item name="grade" label="年级">
            <Select placeholder="选择年级" style={{ width: 120 }} allowClear>
              <Option value="一年级">一年级</Option>
              <Option value="二年级">二年级</Option>
              <Option value="三年级">三年级</Option>
              <Option value="四年级">四年级</Option>
              <Option value="五年级">五年级</Option>
              <Option value="六年级">六年级</Option>
            </Select>
          </Form.Item>
          
          <Form.Item name="className" label="班级">
            <Input placeholder="班级名称" style={{ width: 120 }} />
          </Form.Item>
          
          <Form.Item name="gender" label="性别">
            <Select placeholder="选择性别" style={{ width: 100 }} allowClear>
              <Option value="male">男</Option>
              <Option value="female">女</Option>
            </Select>
          </Form.Item>
          
          <Form.Item name="approved" label="审核状态">
            <Select placeholder="审核状态" style={{ width: 120 }} allowClear>
              <Option value={true}>已审核</Option>
              <Option value={false}>待审核</Option>
            </Select>
          </Form.Item>
          
          <Form.Item name="dateRange" label="测试日期">
            <RangePicker />
          </Form.Item>
          
          <Form.Item>
            <Space>
              <Button type="primary" htmlType="submit" icon={<SearchOutlined />}>
                搜索
              </Button>
              <Button onClick={handleReset}>重置</Button>
            </Space>
          </Form.Item>
        </Form>
      </Card>

      <Table
        columns={columns}
        dataSource={testRecords.items}
        loading={loading}
        rowKey="id"
        pagination={{
          total: testRecords.total,
          current: testRecords.currentPage,
          pageSize: testRecords.pageSize,
          showSizeChanger: true,
          showQuickJumper: true,
          showTotal: (total) => `共 ${total} 条记录`
        }}
        scroll={{ x: 1400 }}
      />

      <Modal
        title={editingRecord ? '编辑测试记录' : '新增测试记录'}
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
          <Row gutter={16}>
            <Col span={12}>
              <Form.Item
                name="studentName"
                label="学生姓名"
                rules={[{ required: true, message: '请输入学生姓名' }]}
              >
                <Input placeholder="请输入学生姓名" />
              </Form.Item>
            </Col>
            <Col span={12}>
              <Form.Item
                name="educationId"
                label="学籍号"
                rules={[{ required: true, message: '请输入学籍号' }]}
              >
                <Input placeholder="请输入学籍号" />
              </Form.Item>
            </Col>
          </Row>

          <Row gutter={16}>
            <Col span={8}>
              <Form.Item
                name="gender"
                label="性别"
                rules={[{ required: true, message: '请选择性别' }]}
              >
                <Select placeholder="请选择性别">
                  <Option value="male">男</Option>
                  <Option value="female">女</Option>
                </Select>
              </Form.Item>
            </Col>
            <Col span={8}>
              <Form.Item
                name="grade"
                label="年级"
                rules={[{ required: true, message: '请选择年级' }]}
              >
                <Select placeholder="请选择年级">
                  <Option value="一年级">一年级</Option>
                  <Option value="二年级">二年级</Option>
                  <Option value="三年级">三年级</Option>
                  <Option value="四年级">四年级</Option>
                  <Option value="五年级">五年级</Option>
                  <Option value="六年级">六年级</Option>
                </Select>
              </Form.Item>
            </Col>
            <Col span={8}>
              <Form.Item
                name="className"
                label="班级"
                rules={[{ required: true, message: '请输入班级' }]}
              >
                <Input placeholder="请输入班级" />
              </Form.Item>
            </Col>
          </Row>

          <Row gutter={16}>
            <Col span={12}>
              <Form.Item
                name="testDate"
                label="测试日期"
                rules={[{ required: true, message: '请选择测试日期' }]}
              >
                <DatePicker style={{ width: '100%' }} />
              </Form.Item>
            </Col>
            <Col span={12}>
              <Form.Item
                name="schoolYearName"
                label="学年"
                rules={[{ required: true, message: '请输入学年' }]}
              >
                <Input placeholder="请输入学年" />
              </Form.Item>
            </Col>
          </Row>

          <Form.Item
            name="totalScore"
            label="总分"
            rules={[{ required: true, message: '请输入总分' }]}
          >
            <InputNumber 
              min={0} 
              max={100} 
              placeholder="请输入总分" 
              style={{ width: '100%' }}
            />
          </Form.Item>

          <Form.Item
            name="gradeLevel"
            label="成绩等级"
            rules={[{ required: true, message: '请选择成绩等级' }]}
          >
            <Select placeholder="请选择成绩等级">
              <Option value="优秀">优秀</Option>
              <Option value="良好">良好</Option>
              <Option value="及格">及格</Option>
              <Option value="不及格">不及格</Option>
            </Select>
          </Form.Item>
        </Form>
      </Modal>
    </Card>
  )
}

export default TestRecordsTable