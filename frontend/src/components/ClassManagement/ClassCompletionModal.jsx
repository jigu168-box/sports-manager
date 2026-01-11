import { useState, useEffect } from 'react'
import { Modal, Form, Input, Select, Button, Table, message, Space, Tag } from 'antd'
import { EditOutlined, CheckOutlined } from '@ant-design/icons'
import { useSelector, useDispatch } from 'react-redux'
import { fetchClasses, updateClass } from '../../store/dataSlice'

const { Option } = Select

const ClassCompletionModal = ({ visible, onClose, onComplete }) => {
  const [form] = Form.useForm()
  const [editingClass, setEditingClass] = useState(null)
  const [completedClasses, setCompletedClasses] = useState(new Set())
  
  const dispatch = useDispatch()
  const { classes } = useSelector(state => state.data)
  
  useEffect(() => {
    if (visible) {
      dispatch(fetchClasses())
    }
  }, [visible, dispatch])
  
  // 筛选出需要补全信息的班级（班主任为"待分配"的班级）
  const incompleteClasses = classes.items?.filter(cls => 
    cls.coach === '待分配' || !cls.coach || cls.coach.trim() === ''
  ) || []
  
  const handleEdit = (classRecord) => {
    setEditingClass(classRecord)
    form.setFieldsValue({
      coach: classRecord.coach === '待分配' ? '' : classRecord.coach,
      physicalTeacher: classRecord.physicalTeacher || '',
      description: classRecord.description || ''
    })
  }
  
  const handleSave = () => {
    form.validateFields()
      .then(values => {
        // 调用更新班级API
        const updateData = {
          class_teacher_name: values.coach || '待分配',
          assistant_teacher_name: values.physicalTeacher || '',
          description: values.description || ''
        }
        
        // 调用 Redux action 更新班级信息
        dispatch(updateClass({ id: editingClass.id, data: updateData }))
          .unwrap()
          .then(() => {
            message.success(`${editingClass.className} 信息更新成功`)
            
            // 标记为已完成
            setCompletedClasses(prev => new Set([...prev, editingClass.id]))
            setEditingClass(null)
            form.resetFields()
            
            // 刷新班级数据
            dispatch(fetchClasses())
          })
          .catch((error) => {
            message.error(`更新失败: ${error}`)
          })
      })
      .catch(info => {
        console.log('表单验证失败:', info)
      })
  }
  
  const handleCancel = () => {
    setEditingClass(null)
    form.resetFields()
  }
  
  const handleComplete = () => {
    if (onComplete) {
      onComplete(completedClasses.size)
    }
    onClose()
    setCompletedClasses(new Set())
  }
  
  const columns = [
    {
      title: '年级',
      dataIndex: 'grade',
      key: 'grade',
      width: 100,
      render: (text) => <span style={{ fontWeight: 500, color: '#1890ff' }}>{text}</span>
    },
    {
      title: '班级名称',
      dataIndex: 'className',
      key: 'className',
      width: 150,
      render: (text) => <span style={{ fontWeight: 600 }}>{text}</span>
    },
    {
      title: '班主任',
      dataIndex: 'coach',
      key: 'coach',
      width: 120,
      render: (text, record) => {
        if (completedClasses.has(record.id)) {
          return <Tag color="success">已完成</Tag>
        }
        return text === '待分配' || !text ? 
          <Tag color="warning">待分配</Tag> : 
          <span style={{ color: '#52c41a' }}>{text}</span>
      }
    },
    {
      title: '体育老师',
      dataIndex: 'physicalTeacher',
      key: 'physicalTeacher',
      width: 120,
      render: (text) => text || <span style={{ color: '#bfbfbf' }}>未设置</span>
    },
    {
      title: '状态',
      key: 'status',
      width: 100,
      render: (_, record) => {
        if (completedClasses.has(record.id)) {
          return <Tag color="success">已完成</Tag>
        }
        return record.coach === '待分配' || !record.coach ? 
          <Tag color="warning">待完善</Tag> : 
          <Tag color="success">已完成</Tag>
      }
    },
    {
      title: '操作',
      key: 'action',
      width: 100,
      render: (_, record) => (
        <Space size="small">
          {completedClasses.has(record.id) ? (
            <Button type="link" icon={<CheckOutlined />} disabled>
              已完成
            </Button>
          ) : (
            <Button 
              type="link" 
              icon={<EditOutlined />} 
              onClick={() => handleEdit(record)}
            >
              编辑
            </Button>
          )}
        </Space>
      )
    }
  ]
  
  return (
    <>
      <Modal
        title="班级信息补全"
        open={visible}
        onCancel={onClose}
        width={800}
        footer={[
          <Button key="cancel" onClick={onClose}>
            取消
          </Button>,
          <Button key="complete" type="primary" onClick={handleComplete}>
            完成 ({completedClasses.size}/{incompleteClasses.length})
          </Button>
        ]}
      >
        <div style={{ marginBottom: 16 }}>
          <p style={{ color: '#666' }}>
            检测到 {incompleteClasses.length} 个班级需要补全信息，请为这些班级分配班主任和体育老师。
          </p>
        </div>
        
        <Table
          columns={columns}
          dataSource={incompleteClasses}
          rowKey="id"
          pagination={false}
          scroll={{ y: 300 }}
          size="small"
        />
      </Modal>
      
      {/* 编辑班级信息模态框 */}
      <Modal
        title={`编辑班级信息 - ${editingClass?.className}`}
        open={!!editingClass}
        onOk={handleSave}
        onCancel={handleCancel}
        width={500}
      >
        <Form
          form={form}
          layout="vertical"
        >
          <Form.Item
            name="coach"
            label="班主任"
            rules={[{ required: true, message: '请输入班主任姓名!' }]}
          >
            <Input placeholder="请输入班主任姓名" />
          </Form.Item>
          
          <Form.Item
            name="physicalTeacher"
            label="体育老师"
          >
            <Input placeholder="请输入体育老师姓名" />
          </Form.Item>
          
          <Form.Item
            name="description"
            label="班级描述"
          >
            <Input.TextArea placeholder="请输入班级描述" rows={3} />
          </Form.Item>
        </Form>
      </Modal>
    </>
  )
}

export default ClassCompletionModal