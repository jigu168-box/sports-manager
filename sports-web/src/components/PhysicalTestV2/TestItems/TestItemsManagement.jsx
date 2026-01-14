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
  InputNumber, 
  Switch,
  Tag,
  message,
  Popconfirm
} from 'antd'
import { PlusOutlined, EditOutlined, DeleteOutlined, SettingOutlined } from '@ant-design/icons'
import { useSelector, useDispatch } from 'react-redux'
import { 
  fetchTestItemsV2, 
  createTestItemV2, 
  updateTestItemV2, 
  deleteTestItemV2 
} from '../../../store/physicalTestSlice'

const { Option } = Select

const TestItemsManagement = () => {
  const dispatch = useDispatch()
  const { testItems, loading } = useSelector(state => state.physicalTest)
  const [form] = Form.useForm()
  const [modalVisible, setModalVisible] = useState(false)
  const [editingItem, setEditingItem] = useState(null)

  useEffect(() => {
    dispatch(fetchTestItems())
  }, [dispatch])

  const handleAdd = () => {
    setEditingItem(null)
    form.resetFields()
    setModalVisible(true)
  }

  const handleEdit = (record) => {
    setEditingItem(record)
    form.setFieldsValue(record)
    setModalVisible(true)
  }

  const handleDelete = async (id) => {
    try {
      await dispatch(deleteTestItem(id)).unwrap()
      message.success('删除成功')
    } catch (error) {
      message.error('删除失败：' + error.message)
    }
  }

  const handleSubmit = async (values) => {
    try {
      if (editingItem) {
        await dispatch(updateTestItem({ ...values, id: editingItem.id })).unwrap()
        message.success('更新成功')
      } else {
        await dispatch(createTestItem(values)).unwrap()
        message.success('创建成功')
      }
      setModalVisible(false)
      form.resetFields()
    } catch (error) {
      message.error('操作失败：' + error.message)
    }
  }

  const columns = [
    {
      title: '项目名称',
      dataIndex: 'itemName',
      key: 'itemName',
      width: 150
    },
    {
      title: '项目代码',
      dataIndex: 'itemCode',
      key: 'itemCode',
      width: 120
    },
    {
      title: '项目类型',
      dataIndex: 'itemType',
      key: 'itemType',
      width: 100,
      render: (type) => (
        <Tag color={type === 'required' ? 'red' : 'blue'}>
          {type === 'required' ? '必测' : '选测'}
        </Tag>
      )
    },
    {
      title: '单位',
      dataIndex: 'unit',
      key: 'unit',
      width: 80
    },
    {
      title: '取值范围',
      key: 'range',
      width: 120,
      render: (_, record) => `${record.minValue} - ${record.maxValue}`
    },
    {
      title: '权重',
      dataIndex: 'weight',
      key: 'weight',
      width: 80,
      render: (weight) => `${weight}%`
    },
    {
      title: '适用年级',
      dataIndex: 'applicableGrades',
      key: 'applicableGrades',
      width: 200,
      render: (grades) => (
        <div>
          {grades?.slice(0, 3).map(grade => (
            <Tag key={grade} size="small">{grade}</Tag>
          ))}
          {grades?.length > 3 && <Tag size="small">+{grades.length - 3}</Tag>}
        </div>
      )
    },
    {
      title: '适用性别',
      dataIndex: 'applicableGenders',
      key: 'applicableGenders',
      width: 100,
      render: (genders) => (
        <div>
          {genders?.map(gender => (
            <Tag key={gender} size="small">
              {gender === 'male' ? '男' : '女'}
            </Tag>
          ))}
        </div>
      )
    },
    {
      title: '预设项目',
      dataIndex: 'isPreset',
      key: 'isPreset',
      width: 100,
      render: (isPreset) => (
        <Tag color={isPreset ? 'green' : 'default'}>
          {isPreset ? '是' : '否'}
        </Tag>
      )
    },
    {
      title: '操作',
      key: 'action',
      width: 150,
      render: (_, record) => (
        <Space size="small">
          <Button 
            type="link" 
            icon={<EditOutlined />} 
            onClick={() => handleEdit(record)}
          >
            编辑
          </Button>
          <Popconfirm
            title="确定要删除这个测试项目吗？"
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
      title="测试项目管理" 
      extra={
        <Button 
          type="primary" 
          icon={<PlusOutlined />} 
          onClick={handleAdd}
        >
          新增项目
        </Button>
      }
    >
      <Table
        columns={columns}
        dataSource={testItems.items}
        loading={loading}
        rowKey="id"
        pagination={{
          total: testItems.total,
          pageSize: 10,
          showSizeChanger: true,
          showQuickJumper: true,
          showTotal: (total) => `共 ${total} 条记录`
        }}
        scroll={{ x: 1200 }}
      />

      <Modal
        title={editingItem ? '编辑测试项目' : '新增测试项目'}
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
            name="itemName"
            label="项目名称"
            rules={[{ required: true, message: '请输入项目名称' }]}
          >
            <Input placeholder="请输入项目名称" />
          </Form.Item>

          <Form.Item
            name="itemCode"
            label="项目代码"
            rules={[{ required: true, message: '请输入项目代码' }]}
          >
            <Input placeholder="请输入项目代码" />
          </Form.Item>

          <Form.Item
            name="itemType"
            label="项目类型"
            rules={[{ required: true, message: '请选择项目类型' }]}
          >
            <Select placeholder="请选择项目类型">
              <Option value="required">必测</Option>
              <Option value="optional">选测</Option>
            </Select>
          </Form.Item>

          <Form.Item
            name="unit"
            label="单位"
            rules={[{ required: true, message: '请输入单位' }]}
          >
            <Input placeholder="请输入单位" />
          </Form.Item>

          <Form.Item label="取值范围">
            <Input.Group compact>
              <Form.Item
                name="minValue"
                noStyle
                rules={[{ required: true, message: '请输入最小值' }]}
              >
                <InputNumber 
                  placeholder="最小值" 
                  style={{ width: '45%' }}
                />
              </Form.Item>
              <Input
                style={{ width: '10%', textAlign: 'center', pointerEvents: 'none' }}
                placeholder="~"
                disabled
              />
              <Form.Item
                name="maxValue"
                noStyle
                rules={[{ required: true, message: '请输入最大值' }]}
              >
                <InputNumber 
                  placeholder="最大值" 
                  style={{ width: '45%' }}
                />
              </Form.Item>
            </Input.Group>
          </Form.Item>

          <Form.Item
            name="weight"
            label="权重(%)"
            rules={[{ required: true, message: '请输入权重' }]}
          >
            <InputNumber 
              min={0} 
              max={100} 
              placeholder="请输入权重" 
              style={{ width: '100%' }}
            />
          </Form.Item>

          <Form.Item
            name="applicableGrades"
            label="适用年级"
            rules={[{ required: true, message: '请选择适用年级' }]}
          >
            <Select 
              mode="multiple" 
              placeholder="请选择适用年级"
              options={[
                { label: '一年级', value: '一年级' },
                { label: '二年级', value: '二年级' },
                { label: '三年级', value: '三年级' },
                { label: '四年级', value: '四年级' },
                { label: '五年级', value: '五年级' },
                { label: '六年级', value: '六年级' },
                { label: '初一', value: '初一' },
                { label: '初二', value: '初二' },
                { label: '初三', value: '初三' },
                { label: '高一', value: '高一' },
                { label: '高二', value: '高二' },
                { label: '高三', value: '高三' },
                { label: '大学一二年级', value: '大学一二年级' },
                { label: '大学三四年级', value: '大学三四年级' }
              ]}
            />
          </Form.Item>

          <Form.Item
            name="applicableGenders"
            label="适用性别"
            rules={[{ required: true, message: '请选择适用性别' }]}
          >
            <Select 
              mode="multiple" 
              placeholder="请选择适用性别"
              options={[
                { label: '男', value: 'male' },
                { label: '女', value: 'female' }
              ]}
            />
          </Form.Item>

          <Form.Item
            name="applicableStages"
            label="适用学段"
            rules={[{ required: true, message: '请选择适用学段' }]}
          >
            <Select 
              mode="multiple" 
              placeholder="请选择适用学段"
              options={[
                { label: '小学', value: '小学' },
                { label: '初中', value: '初中' },
                { label: '高中', value: '高中' },
                { label: '大学', value: '大学' }
              ]}
            />
          </Form.Item>

          <Form.Item
            name="isPreset"
            label="预设项目"
            valuePropName="checked"
          >
            <Switch />
          </Form.Item>
        </Form>
      </Modal>
    </Card>
  )
}

export default TestItemsManagement