import React, { useState, useEffect, useMemo } from 'react'
import { useNavigate } from 'react-router-dom'
import { Table, Button, Modal, Form, Input, InputNumber, Select, Space, Typography, message, Card } from 'antd'
import { EditOutlined, DeleteOutlined, PlusOutlined, EyeOutlined } from '@ant-design/icons'
import { useSelector, useDispatch } from 'react-redux'
import { fetchVenuesV2, createVenueV2, updateVenueV2, deleteVenueV2, fetchSportsMeets, setCurrentSportsMeet } from '../../store/sportsMeetSlice'

const { Title, Text } = Typography
const { Option } = Select

const VenueManagement = () => {
  const [form] = Form.useForm()
  const navigate = useNavigate()
  const [isModalVisible, setIsModalVisible] = useState(false)
  const [editingId, setEditingId] = useState(null)
  const [isViewModalVisible, setIsViewModalVisible] = useState(false)
  const [viewData, setViewData] = useState(null)

  const dispatch = useDispatch()
  const { venues = [], sportsMeets } = useSelector(state => state.sportsMeet || {})

  // 统一的 currentMeet 发现逻辑
  const currentMeet = useMemo(() => {
    return sportsMeets?.current || (sportsMeets?.items && sportsMeets.items[0])
  }, [sportsMeets])

  // 加载运动会列表
  useEffect(() => {
    dispatch(fetchSportsMeets())
  }, [dispatch])

  // 初始化数据
  useEffect(() => {
    if (currentMeet?.id) {
      dispatch(fetchVenuesV2({ meetId: currentMeet.id }))
    }
  }, [currentMeet?.id, dispatch])

  // 切换运动会
  const handleMeetChange = (meetId) => {
    const meet = (sportsMeets?.items || []).find(m => m.id === meetId)
    if (meet) {
      dispatch(setCurrentSportsMeet(meet))
    }
  }

  const selectedMeetId = currentMeet?.id

  // 显示创建/编辑模态框
  const showModal = (record = null) => {
    if (record) {
      setEditingId(record.id)
      form.setFieldsValue({
        name: record.name,
        type: record.type,
        capacity: record.capacity,
        status: record.status
      })
    } else {
      setEditingId(null)
      form.resetFields()
    }
    setIsModalVisible(true)
  }

  // 关闭模态框
  const handleCancel = () => {
    setIsModalVisible(false)
    setEditingId(null)
    form.resetFields()
  }

  // 保存场地
  const handleOk = () => {
    form.validateFields()
      .then(values => {
        const venueData = {
          name: values.name,
          type: values.type,
          capacity: values.capacity,
          status: values.status
        }

        if (!selectedMeetId) {
          message.error('未选择运动会，无法操作')
          return
        }

        if (editingId) {
          // 更新场地
          dispatch(updateVenueV2({
            meetId: selectedMeetId,
            venueId: editingId,
            venueData
          })).unwrap()
            .then(() => {
              message.success('场地更新成功')
              setIsModalVisible(false)
              setEditingId(null)
              form.resetFields()
            })
            .catch(err => message.error(err.message || '更新失败'))
        } else {
          // 创建场地
          dispatch(createVenueV2({
            meetId: selectedMeetId,
            venueData
          })).unwrap()
            .then(() => {
              message.success('场地创建成功')
              setIsModalVisible(false)
              setEditingId(null)
              form.resetFields()
            })
            .catch(err => message.error(err.message || '创建失败'))
        }
      })
      .catch(info => {
        console.log('表单验证失败:', info)
      })
  }

  // 删除场地
  const handleDelete = (id) => {
    Modal.confirm({
      title: '确认删除',
      content: '您确定要删除这个场地吗？',
      okText: '确认',
      okType: 'danger',
      cancelText: '取消',
      onOk: () => {
        dispatch(deleteVenueV2({
          meetId: selectedMeetId,
          venueId: id
        })).unwrap()
          .then(() => message.success('场地删除成功'))
          .catch(err => message.error(err.message || '删除失败'))
      }
    })
  }

  // 查看场地详情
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
      title: '场地名称',
      dataIndex: 'name',
      key: 'name',
      width: 150
    },
    {
      title: '场地类型',
      dataIndex: 'type',
      key: 'type',
      width: 120
    },
    {
      title: '容量',
      dataIndex: 'capacity',
      key: 'capacity',
      width: 80,
      render: (capacity, record) => {
        if (record.type === 'track') {
          return `${capacity}人/组`
        } else if (record.type === 'court') {
          return `${capacity}队`
        } else {
          return `${capacity}组`
        }
      }
    },
    {
      title: '状态',
      dataIndex: 'status',
      key: 'status',
      width: 80
    },
    {
      title: '操作',
      key: 'action',
      width: 150,
      render: (_, record) => (
        <Space size="middle">
          <Button type="link" icon={<EyeOutlined />} onClick={() => handleView(record)}>
            查看
          </Button>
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
    <div style={{ padding: 12 }}>
      <div style={{ marginBottom: 24 }}>
        <Title level={2} style={{ margin: 0 }}>场地管理</Title>
        <Text type="secondary" style={{ fontSize: 16 }}>
          {currentMeet?.name || '正在加载运动会...'}
        </Text>
      </div>

      <Space direction="horizontal" size="middle" style={{ marginBottom: 16 }}>
        <Button
          type="primary"
          icon={<PlusOutlined />}
          onClick={() => showModal()}
          disabled={!selectedMeetId}
        >
          创建场地
        </Button>
      </Space>

      {!selectedMeetId ? (
        <Card>
          <div style={{ textAlign: 'center', padding: '50px 0' }}>
            <div style={{ color: '#999', marginBottom: 16 }}>暂无数据，请先选择一个运动会</div>
          </div>
        </Card>
      ) : (
        <Table
          columns={columns}
          dataSource={venues?.items || []}
          rowKey="id"
          bordered
          pagination={false}
        />
      )}

      {/* 创建/编辑模态框 */}
      <Modal
        title={editingId ? "编辑场地" : "创建场地"}
        open={isModalVisible}
        onOk={handleOk}
        onCancel={handleCancel}
        width={600}
      >
        <Form
          form={form}
          layout="vertical"
          initialValues={{
            status: '可用'
          }}
        >
          <Form.Item
            name="name"
            label="场地名称"
            rules={[{ required: true, message: '请输入场地名称!' }]}
          >
            <Input placeholder="请输入场地名称" />
          </Form.Item>

          <Form.Item
            name="type"
            label="场地类型"
            rules={[{ required: true, message: '请选择场地类型!' }]}
          >
            <Select placeholder="请选择场地类型">
              <Select.Option value="track">田径场</Select.Option>
              <Select.Option value="field">田赛场</Select.Option>
              <Select.Option value="court">球场</Select.Option>
              <Select.Option value="other">其他</Select.Option>
            </Select>
          </Form.Item>

          <Form.Item
            noStyle
            shouldUpdate={(prev, curr) => prev.type !== curr.type}
          >
            {({ getFieldValue }) => {
              const type = getFieldValue('type');
              let helpText = '请输入该场地的最大容纳能力';
              let unit = '';

              if (type === 'track') {
                helpText = '即跑道数量（如：8道，4道）';
                unit = '道';
              } else if (type === 'field') {
                helpText = '指可同时进行的比赛组数（通常为1）';
                unit = '组';
              } else if (type === 'court') {
                helpText = '指可同时接纳的比赛队伍或场次';
                unit = '场';
              }

              return (
                <Form.Item
                  label="容量"
                  required
                  help={helpText}
                  style={{ marginBottom: 24 }}
                >
                  <Space.Compact style={{ width: '100%' }}>
                    <Form.Item
                      name="capacity"
                      noStyle
                      rules={[{ required: true, message: '请输入容量!' }, { type: 'number', min: 1 }]}
                    >
                      <InputNumber min={1} style={{ width: 'calc(100% - 40px)' }} placeholder="请输入" />
                    </Form.Item>
                    <Button disabled style={{ width: '40px', padding: 0, color: 'rgba(0, 0, 0, 0.45)', cursor: 'default', backgroundColor: '#fafafa', borderLeft: 0 }}>
                      {unit}
                    </Button>
                  </Space.Compact>
                </Form.Item>
              );
            }}
          </Form.Item>

          <Form.Item
            name="status"
            label="状态"
          >
            <Select placeholder="请选择状态">
              <Select.Option value="可用">可用</Select.Option>
              <Select.Option value="不可用">不可用</Select.Option>
              <Select.Option value="维修中">维修中</Select.Option>
            </Select>
          </Form.Item>
        </Form>
      </Modal>

      {/* 查看详情模态框 */}
      <Modal
        title="场地详情"
        open={isViewModalVisible}
        onCancel={handleViewCancel}
        footer={null}
        width={600}
      >
        {viewData && (
          <div>
            <p><strong>场地名称：</strong>{viewData.name}</p>
            <p><strong>场地类型：</strong>{viewData.type}</p>
            <p><strong>容量：</strong>{viewData.capacity}</p>
            <p><strong>状态：</strong>{viewData.status}</p>
          </div>
        )}
      </Modal>
    </div>
  )
}

export default VenueManagement