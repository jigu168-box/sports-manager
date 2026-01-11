import { useState, useEffect } from 'react'
import { Modal, Form, Input, Button, Table, message, Space, Tag } from 'antd'
import { EditOutlined, CheckOutlined } from '@ant-design/icons'
import { useSelector, useDispatch } from 'react-redux'
import { fetchClassesV2, updateClassV2 } from '../../store/dataSliceV2'

const ClassCompletionModalV2 = ({ visible, onClose, onComplete }) => {
  const [form] = Form.useForm()
  const [editingClass, setEditingClass] = useState(null)
  const [completedClasses, setCompletedClasses] = useState(new Set())
  
  const dispatch = useDispatch()
  const { classes } = useSelector(state => state.dataV2)
  
  useEffect(() => {
    if (visible) {
      dispatch(fetchClassesV2())
    }
  }, [visible, dispatch])
  
  // 筛选出需要补全信息的班级（班主任为空或"待分配"的班级）
  const incompleteClasses = classes.items?.filter(cls => 
    !cls.class_teacher_name || 
    cls.class_teacher_name === '待分配' || 
    cls.class_teacher_name.trim() === ''
  ) || []
  
  // 解析班级编码为友好格式
  const parseClassCode = (classCode) => {
    if (!classCode || classCode.length !== 5) return classCode
    
    const gradeCode = classCode.substring(0, 2)
    const schoolCode = classCode.substring(2, 4)
    const classNumber = classCode.substring(4, 5)
    
    const gradeMap = {
      '11': '一年级', '12': '二年级', '13': '三年级',
      '14': '四年级', '15': '五年级', '16': '六年级',
      '21': '初一', '22': '初二', '23': '初三',
      '31': '高一', '32': '高二', '33': '高三'
    }
    
    const schoolMap = {
      '01': '主校区',
      '02': '分校区',
      '03': '新校区'
    }
    
    const grade = gradeMap[gradeCode] || gradeCode
    const school = schoolMap[schoolCode] || '校区'
    
    return `${grade}${school}${classNumber}班`
  }
  
  const handleEdit = (classRecord) => {
    setEditingClass(classRecord)
    form.setFieldsValue({
      class_teacher_name: classRecord.class_teacher_name === '待分配' ? '' : classRecord.class_teacher_name,
      assistant_teacher_name: classRecord.assistant_teacher_name || '',
      classroom: classRecord.classroom || '',
      description: classRecord.description || ''
    })
  }
  
  const handleSave = () => {
    form.validateFields()
      .then(values => {
        // 调用更新班级API
        const updateData = {
          class_teacher_name: values.class_teacher_name || '待分配',
          assistant_teacher_name: values.assistant_teacher_name || '',
          classroom: values.classroom || '',
          description: values.description || ''
        }
        
        // 调用 Redux action 更新班级信息
        dispatch(updateClassV2({ 
          classId: editingClass.id, 
          classData: updateData 
        }))
          .unwrap()
          .then(() => {
            message.success(`${parseClassCode(editingClass.class_code)} 信息更新成功`)
            
            // 标记为已完成
            setCompletedClasses(prev => new Set([...prev, editingClass.id]))
            setEditingClass(null)
            form.resetFields()
            
            // 刷新班级数据
            dispatch(fetchClassesV2())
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
      render: (text) => {
        const gradeNames = {
          '1': '一年级', '2': '二年级', '3': '三年级',
          '4': '四年级', '5': '五年级', '6': '六年级',
          '7': '初一', '8': '初二', '9': '初三',
          '10': '高一', '11': '高二', '12': '高三'
        }
        return <span style={{ fontWeight: 500, color: '#1890ff' }}>
          {gradeNames[text] || `${text}年级`}
        </span>
      }
    },
    {
      title: '班级名称',
      dataIndex: 'class_code',
      key: 'class_code',
      width: 150,
      render: (text) => <span style={{ fontWeight: 600 }}>{parseClassCode(text)}</span>
    },
    {
      title: '班主任',
      dataIndex: 'class_teacher_name',
      key: 'class_teacher_name',
      width: 120,
      render: (text, record) => {
        if (completedClasses.has(record.id)) {
          return <Tag color="success">已完成</Tag>
        }
        return (!text || text === '待分配' || text.trim() === '') ? 
          <Tag color="warning">待分配</Tag> : 
          <span style={{ color: '#52c41a' }}>{text}</span>
      }
    },
    {
      title: '副班主任',
      dataIndex: 'assistant_teacher_name',
      key: 'assistant_teacher_name',
      width: 120,
      render: (text) => text || <span style={{ color: '#bfbfbf' }}>未设置</span>
    },
    {
      title: '教室',
      dataIndex: 'classroom',
      key: 'classroom',
      width: 100,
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
        return (!record.class_teacher_name || record.class_teacher_name === '待分配' || record.class_teacher_name.trim() === '') ? 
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
        title="班级信息补全 (V2)"
        open={visible}
        onCancel={onClose}
        width={900}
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
            检测到 {incompleteClasses.length} 个班级需要补全信息，请为这些班级分配班主任、副班主任和教室。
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
        title={`编辑班级信息 - ${editingClass ? parseClassCode(editingClass.class_code) : ''}`}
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
            name="class_teacher_name"
            label="班主任"
            rules={[{ required: true, message: '请输入班主任姓名!' }]}
          >
            <Input placeholder="请输入班主任姓名" />
          </Form.Item>
          
          <Form.Item
            name="assistant_teacher_name"
            label="副班主任"
          >
            <Input placeholder="请输入副班主任姓名" />
          </Form.Item>
          
          <Form.Item
            name="classroom"
            label="教室"
          >
            <Input placeholder="请输入教室位置，如：教学楼A101" />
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

export default ClassCompletionModalV2