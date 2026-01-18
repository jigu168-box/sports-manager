import React, { useState, useEffect } from 'react'
import { Button, Card, Space, Typography, message, Table, Modal, Form, Input, Select } from 'antd'
import { PlusOutlined, EditOutlined, DeleteOutlined } from '@ant-design/icons'
import { useSelector, useDispatch } from 'react-redux'
import { setSportsMeets, addSportsMeet, updateSportsMeet, deleteSportsMeet } from '../../store/sportsMeetSlice'

const { Title, Text } = Typography

/**
 * 运动会管理测试组件
 * 用于测试运动会创建、显示、编辑、删除功能
 */
const SportsMeetTest = () => {
  const [form] = Form.useForm()
  const [isModalVisible, setIsModalVisible] = useState(false)
  const [editingId, setEditingId] = useState(null)
  
  const dispatch = useDispatch()
  const { sportsMeets } = useSelector(state => state.sportsMeet || {})
  
  // 初始化测试数据
  useEffect(() => {
    const mockData = [
      {
        id: '1',
        name: '2025-2026学年春季运动会',
        startDate: '2026-04-15',
        endDate: '2026-04-17',
        status: '筹备中'
      },
      {
        id: '2',
        name: '2024-2025学年秋季运动会',
        startDate: '2024-10-20',
        endDate: '2024-10-22',
        status: '已结束'
      }
    ]
    
    // 只在没有数据时初始化
    if ((sportsMeets?.items || []).length === 0) {
      console.log('初始化运动会数据:', mockData)
      dispatch(setSportsMeets(mockData))
    }
  }, [dispatch, sportsMeets])
  
  // 显示创建/编辑模态框
  const showModal = (record = null) => {
    if (record) {
      setEditingId(record.id)
      form.setFieldsValue({
        name: record.name,
        startDate: record.startDate,
        endDate: record.endDate,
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
  
  // 保存运动会
  const handleOk = () => {
    form.validateFields()
      .then(values => {
        console.log('表单数据:', values)
        
        const sportsMeetData = {
          name: values.name,
          startDate: values.startDate,
          endDate: values.endDate,
          status: values.status || '筹备中'
        }
        
        if (editingId) {
          // 更新运动会
          const updatedSportsMeet = { ...sportsMeetData, id: editingId }
          console.log('更新运动会:', updatedSportsMeet)
          dispatch(updateSportsMeet(updatedSportsMeet))
          message.success('运动会更新成功')
        } else {
          // 创建运动会
          const newSportsMeet = { ...sportsMeetData, id: Date.now().toString() }
          console.log('创建运动会:', newSportsMeet)
          dispatch(addSportsMeet(newSportsMeet))
          message.success('运动会创建成功')
        }
        
        setIsModalVisible(false)
        setEditingId(null)
        form.resetFields()
      })
      .catch(info => {
        console.log('表单验证失败:', info)
        message.error('表单验证失败，请检查输入')
      })
  }
  
  // 删除运动会
  const handleDelete = (id) => {
    Modal.confirm({
      title: '确认删除',
      content: '您确定要删除这个运动会吗？',
      okText: '确认',
      okType: 'danger',
      cancelText: '取消',
      onOk: () => {
        console.log('删除运动会:', id)
        dispatch(deleteSportsMeet(id))
        message.success('运动会删除成功')
      }
    })
  }
  
  // 清空所有数据
  const clearAllData = () => {
    dispatch(setSportsMeets([]))
    message.info('已清空所有运动会数据')
  }
  
  // 重新加载测试数据
  const reloadTestData = () => {
    const mockData = [
      {
        id: '1',
        name: '2025-2026学年春季运动会',
        startDate: '2026-04-15',
        endDate: '2026-04-17',
        status: '筹备中'
      },
      {
        id: '2',
        name: '2024-2025学年秋季运动会',
        startDate: '2024-10-20',
        endDate: '2024-10-22',
        status: '已结束'
      }
    ]
    dispatch(setSportsMeets(mockData))
    message.success('测试数据已重新加载')
  }
  
  // 表格列配置
  const columns = [
    {
      title: 'ID',
      dataIndex: 'id',
      key: 'id',
      width: 80
    },
    {
      title: '运动会名称',
      dataIndex: 'name',
      key: 'name',
      width: 200
    },
    {
      title: '开始日期',
      dataIndex: 'startDate',
      key: 'startDate',
      width: 120
    },
    {
      title: '结束日期',
      dataIndex: 'endDate',
      key: 'endDate',
      width: 120
    },
    {
      title: '状态',
      dataIndex: 'status',
      key: 'status',
      width: 100
    },
    {
      title: '操作',
      key: 'action',
      width: 150,
      render: (_, record) => (
        <Space size="small">
          <Button type="link" size="small" icon={<EditOutlined />} onClick={() => showModal(record)}>
            编辑
          </Button>
          <Button type="link" size="small" danger icon={<DeleteOutlined />} onClick={() => handleDelete(record.id)}>
            删除
          </Button>
        </Space>
      )
    }
  ]
  
  return (
    <div style={{ padding: '24px', maxWidth: '1200px', margin: '0 auto' }}>
      <Title level={2}>运动会管理测试</Title>
      
      <Space direction="vertical" size="large" style={{ width: '100%' }}>
        {/* 控制面板 */}
        <Card title="测试控制面板">
          <Space>
            <Button type="primary" icon={<PlusOutlined />} onClick={() => showModal()}>
              创建运动会
            </Button>
            <Button onClick={reloadTestData}>
              重新加载测试数据
            </Button>
            <Button danger onClick={clearAllData}>
              清空所有数据
            </Button>
          </Space>
        </Card>

        {/* 状态显示 */}
        <Card title="当前状态">
          <Space direction="vertical">
            <Text>
              <strong>Redux 状态:</strong> {sportsMeets ? '已连接' : '未连接'}
            </Text>
            <Text>
              <strong>运动会数量:</strong> {(sportsMeets?.items || []).length}
            </Text>
            <Text>
              <strong>数据结构:</strong> {JSON.stringify(sportsMeets, null, 2)}
            </Text>
          </Space>
        </Card>

        {/* 运动会列表 */}
        <Card title="运动会列表">
          <Table
            columns={columns}
            dataSource={sportsMeets?.items || []}
            rowKey="id"
            bordered
            pagination={false}
            size="small"
          />
        </Card>

        {/* 原始数据显示 */}
        <Card title="原始数据 (JSON)">
          <pre style={{ 
            backgroundColor: '#f5f5f5', 
            padding: '16px', 
            borderRadius: '4px',
            overflow: 'auto',
            maxHeight: '300px',
            fontSize: '12px'
          }}>
            {JSON.stringify(sportsMeets, null, 2)}
          </pre>
        </Card>
      </Space>
      
      {/* 创建/编辑模态框 */}
      <Modal
        title={editingId ? "编辑运动会" : "创建运动会"}
        open={isModalVisible}
        onOk={handleOk}
        onCancel={handleCancel}
        width={600}
      >
        <Form
          form={form}
          layout="vertical"
          initialValues={{
            status: '筹备中'
          }}
        >
          <Form.Item
            name="name"
            label="运动会名称"
            rules={[{ required: true, message: '请输入运动会名称!' }]}
          >
            <Input placeholder="请输入运动会名称" />
          </Form.Item>
          
          <Form.Item
            name="startDate"
            label="开始日期"
            rules={[{ required: true, message: '请输入开始日期!' }]}
          >
            <Input type="date" placeholder="请选择开始日期" />
          </Form.Item>
          
          <Form.Item
            name="endDate"
            label="结束日期"
            rules={[{ required: true, message: '请输入结束日期!' }]}
          >
            <Input type="date" placeholder="请选择结束日期" />
          </Form.Item>
          
          <Form.Item
            name="status"
            label="状态"
          >
            <Select placeholder="请选择状态">
              <Select.Option value="筹备中">筹备中</Select.Option>
              <Select.Option value="报名中">报名中</Select.Option>
              <Select.Option value="编排中">编排中</Select.Option>
              <Select.Option value="进行中">进行中</Select.Option>
              <Select.Option value="已结束">已结束</Select.Option>
            </Select>
          </Form.Item>
        </Form>
      </Modal>
    </div>
  )
}

export default SportsMeetTest