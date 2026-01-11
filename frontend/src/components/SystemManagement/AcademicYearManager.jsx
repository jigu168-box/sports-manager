import React, { useState, useEffect } from 'react'
import { Card, Form, Input, Button, message, Alert, Space, Typography, Divider } from 'antd'
import { CalendarOutlined, EditOutlined, SaveOutlined, ReloadOutlined } from '@ant-design/icons'
import { academicV2Service } from '../../services'

const { Title, Text } = Typography

const AcademicYearManager = () => {
  const [form] = Form.useForm()
  const [loading, setLoading] = useState(false)
  const [currentYear, setCurrentYear] = useState('')
  const [isEditing, setIsEditing] = useState(false)
  
  // 获取当前学年
  const fetchCurrentAcademicYear = async () => {
    try {
      setLoading(true)
      const response = await academicV2Service.academicYear.getCurrent()
      setCurrentYear(response.current_academic_year)
      form.setFieldsValue({ academic_year: response.current_academic_year })
    } catch (error) {
      message.error(`获取当前学年失败: ${error.message}`)
    } finally {
      setLoading(false)
    }
  }
  
  // 更新学年
  const handleUpdateAcademicYear = async (values) => {
    try {
      setLoading(true)
      await academicV2Service.academicYear.updateCurrent(values.academic_year)
      message.success('学年更新成功')
      setCurrentYear(values.academic_year)
      setIsEditing(false)
      
      // 提示用户刷新页面
      message.info('学年已更新，建议刷新页面以同步所有数据', 5)
    } catch (error) {
      message.error(`更新学年失败: ${error.message}`)
    } finally {
      setLoading(false)
    }
  }
  
  // 生成学年选项
  const generateAcademicYearOptions = () => {
    const currentYear = new Date().getFullYear()
    const years = []
    
    // 生成前后3年的学年选项
    for (let i = -2; i <= 3; i++) {
      const startYear = currentYear + i
      const endYear = startYear + 1
      years.push(`${startYear}-${endYear}`)
    }
    
    return years
  }
  
  // 验证学年格式
  const validateAcademicYear = (_, value) => {
    if (!value) {
      return Promise.reject(new Error('请输入学年'))
    }
    
    const yearPattern = /^(\d{4})-(\d{4})$/
    const match = value.match(yearPattern)
    
    if (!match) {
      return Promise.reject(new Error('学年格式错误，应为 YYYY-YYYY'))
    }
    
    const startYear = parseInt(match[1])
    const endYear = parseInt(match[2])
    
    if (endYear !== startYear + 1) {
      return Promise.reject(new Error('结束年份应该是开始年份的下一年'))
    }
    
    const currentYear = new Date().getFullYear()
    if (startYear < currentYear - 5 || startYear > currentYear + 5) {
      return Promise.reject(new Error('学年范围应在当前年份前后5年内'))
    }
    
    return Promise.resolve()
  }
  
  useEffect(() => {
    fetchCurrentAcademicYear()
  }, [])
  
  return (
    <Card 
      title={
        <Space>
          <CalendarOutlined />
          <span>学年管理</span>
        </Space>
      }
      extra={
        <Button 
          icon={<ReloadOutlined />} 
          onClick={fetchCurrentAcademicYear}
          loading={loading}
        >
          刷新
        </Button>
      }
    >
      <Alert
        message="学年管理说明"
        description="当前学年设置会影响所有新创建的班级。修改学年后，建议通知相关用户刷新页面以同步数据。"
        type="info"
        showIcon
        style={{ marginBottom: 24 }}
      />
      
      <div style={{ marginBottom: 24 }}>
        <Title level={5}>当前学年</Title>
        <Text strong style={{ fontSize: '18px', color: '#1890ff' }}>
          {currentYear || '加载中...'}
        </Text>
      </div>
      
      <Divider />
      
      <Form
        form={form}
        layout="vertical"
        onFinish={handleUpdateAcademicYear}
      >
        <Form.Item
          name="academic_year"
          label="设置学年"
          rules={[
            { validator: validateAcademicYear }
          ]}
        >
          <Input
            placeholder="如: 2024-2025"
            disabled={!isEditing}
            style={{
              fontSize: '16px',
              fontWeight: isEditing ? 'normal' : 'bold',
              backgroundColor: isEditing ? '#fff' : '#f5f5f5'
            }}
          />
        </Form.Item>
        
        <Form.Item>
          <Space>
            {!isEditing ? (
              <Button
                type="primary"
                icon={<EditOutlined />}
                onClick={() => setIsEditing(true)}
              >
                修改学年
              </Button>
            ) : (
              <>
                <Button
                  type="primary"
                  icon={<SaveOutlined />}
                  htmlType="submit"
                  loading={loading}
                >
                  保存修改
                </Button>
                <Button
                  onClick={() => {
                    setIsEditing(false)
                    form.setFieldsValue({ academic_year: currentYear })
                  }}
                >
                  取消
                </Button>
              </>
            )}
          </Space>
        </Form.Item>
      </Form>
      
      <Alert
        message="学年格式说明"
        description={
          <div>
            <p>学年格式为 YYYY-YYYY，例如：</p>
            <ul style={{ marginBottom: 0, paddingLeft: 20 }}>
              {generateAcademicYearOptions().map(year => (
                <li key={year}>{year}</li>
              ))}
            </ul>
          </div>
        }
        type="warning"
        showIcon
      />
    </Card>
  )
}

export default AcademicYearManager