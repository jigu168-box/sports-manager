import { useState, useEffect } from 'react'
import { Form, Input, Select, Button, Card, Row, Col, message, Spin, InputNumber } from 'antd'
import { SaveOutlined, ReloadOutlined } from '@ant-design/icons'
import { useSelector, useDispatch } from 'react-redux'
import { fetchSchoolInfo, updateSchoolInfo } from '../store/dataSlice'
import { SCHOOL_TYPE_OPTIONS } from '../utils/gradeConfig'

const { Option } = Select
const { TextArea } = Input

const SchoolInfo = () => {
  const [form] = Form.useForm()
  const [loading, setLoading] = useState(false)
  
  const dispatch = useDispatch()
  const { schoolInfo } = useSelector(state => state.data)
  
  // 初始化加载学校信息
  useEffect(() => {
    dispatch(fetchSchoolInfo())
  }, [dispatch])
  
  // 当学校信息更新时，更新表单
  useEffect(() => {
    if (schoolInfo && !schoolInfo.loading) {
      form.setFieldsValue({
        schoolName: schoolInfo.schoolName,
        schoolLevel: schoolInfo.schoolLevel,
        principal: schoolInfo.principal,
        establishedYear: schoolInfo.establishedYear,
        phone: schoolInfo.phone,
        email: schoolInfo.email,
        address: schoolInfo.address,
        description: schoolInfo.description,
        totalStudents: schoolInfo.totalStudents,
        totalTeachers: schoolInfo.totalTeachers,
        campusArea: schoolInfo.campusArea,
        buildingArea: schoolInfo.buildingArea
      })
    }
  }, [schoolInfo, form])
  
  // 保存学校信息
  const handleSave = async () => {
    try {
      const values = await form.validateFields()
      setLoading(true)
      
      await dispatch(updateSchoolInfo(values)).unwrap()
      message.success('学校信息保存成功')
      
      // 重新获取学校信息以确保数据同步
      dispatch(fetchSchoolInfo())
      
    } catch (error) {
      message.error(error || '保存失败')
    } finally {
      setLoading(false)
    }
  }
  
  // 重置表单
  const handleReset = () => {
    form.resetFields()
    dispatch(fetchSchoolInfo())
  }
  
  if (schoolInfo.loading) {
    return (
      <div style={{ textAlign: 'center', padding: '50px' }}>
        <Spin size="large" />
        <p style={{ marginTop: 16 }}>加载学校信息中...</p>
      </div>
    )
  }
  
  return (
    <div className="page-container fade-in-up">
      <div className="page-header">
        <h1 className="page-title">学校信息管理</h1>
        <p className="page-description">配置学校基本信息和系统设置</p>
      </div>
      
      <div className="page-content">
        <Card title="基本信息" className="enhanced-card">
          <Form
            form={form}
            layout="vertical"
            className="enhanced-form"
          >
            <Row gutter={24}>
              <Col span={12}>
                <Form.Item
                  name="schoolName"
                  label="学校名称"
                  rules={[{ required: true, message: '请输入学校名称!' }]}
                >
                  <Input placeholder="请输入学校名称" />
                </Form.Item>
              </Col>
              <Col span={12}>
                <Form.Item
                  name="schoolLevel"
                  label="学校类型"
                  rules={[{ required: true, message: '请选择学校类型!' }]}
                  extra="学校类型将影响系统中可用的年级选项"
                >
                  <Select placeholder="请选择学校类型">
                    {SCHOOL_TYPE_OPTIONS.map(option => (
                      <Option key={option.value} value={option.value}>
                        {option.label}
                      </Option>
                    ))}
                  </Select>
                </Form.Item>
              </Col>
            </Row>
            
            <Row gutter={24}>
              <Col span={12}>
                <Form.Item
                  name="principal"
                  label="校长姓名"
                >
                  <Input placeholder="请输入校长姓名" />
                </Form.Item>
              </Col>
              <Col span={12}>
                <Form.Item
                  name="establishedYear"
                  label="建校年份"
                >
                  <InputNumber 
                    placeholder="请输入建校年份"
                    min={1900}
                    max={new Date().getFullYear()}
                    style={{ width: '100%' }}
                  />
                </Form.Item>
              </Col>
            </Row>
            
            <Row gutter={24}>
              <Col span={12}>
                <Form.Item
                  name="phone"
                  label="联系电话"
                  rules={[
                    { pattern: /^1[3-9]\d{9}$|^0\d{2,3}-?\d{7,8}$/, message: '请输入正确的电话号码!' }
                  ]}
                >
                  <Input placeholder="请输入联系电话" />
                </Form.Item>
              </Col>
              <Col span={12}>
                <Form.Item
                  name="email"
                  label="邮箱地址"
                  rules={[
                    { type: 'email', message: '请输入正确的邮箱地址!' }
                  ]}
                >
                  <Input placeholder="请输入邮箱地址" />
                </Form.Item>
              </Col>
            </Row>
            
            <Form.Item
              name="address"
              label="学校地址"
            >
              <Input placeholder="请输入学校地址" />
            </Form.Item>
            
            <Form.Item
              name="description"
              label="学校简介"
            >
              <TextArea 
                placeholder="请输入学校简介"
                rows={4}
                showCount
                maxLength={500}
              />
            </Form.Item>
          </Form>
        </Card>
        
        <Card title="统计信息" className="enhanced-card" style={{ marginTop: 24 }}>
          <Form form={form} layout="vertical" className="enhanced-form">
            <Row gutter={24}>
              <Col span={8}>
                <Form.Item
                  name="totalStudents"
                  label="学生总数"
                >
                  <InputNumber 
                    placeholder="学生总数"
                    min={0}
                    style={{ width: '100%' }}
                    formatter={value => `${value}`.replace(/\B(?=(\d{3})+(?!\d))/g, ',')}
                    parser={value => value.replace(/\$\s?|(,*)/g, '')}
                  />
                </Form.Item>
              </Col>
              <Col span={8}>
                <Form.Item
                  name="totalTeachers"
                  label="教师总数"
                >
                  <InputNumber 
                    placeholder="教师总数"
                    min={0}
                    style={{ width: '100%' }}
                    formatter={value => `${value}`.replace(/\B(?=(\d{3})+(?!\d))/g, ',')}
                    parser={value => value.replace(/\$\s?|(,*)/g, '')}
                  />
                </Form.Item>
              </Col>
              <Col span={8}>
                <Form.Item
                  name="establishedYear"
                  label="建校年份"
                >
                  <InputNumber 
                    placeholder="建校年份"
                    min={1900}
                    max={new Date().getFullYear()}
                    style={{ width: '100%' }}
                  />
                </Form.Item>
              </Col>
            </Row>
            
            <Row gutter={24}>
              <Col span={12}>
                <Form.Item
                  name="campusArea"
                  label="校园面积"
                  extra="单位：平方米"
                >
                  <Input placeholder="请输入校园面积" addonAfter="㎡" />
                </Form.Item>
              </Col>
              <Col span={12}>
                <Form.Item
                  name="buildingArea"
                  label="建筑面积"
                  extra="单位：平方米"
                >
                  <Input placeholder="请输入建筑面积" addonAfter="㎡" />
                </Form.Item>
              </Col>
            </Row>
          </Form>
        </Card>
        
        <div style={{ textAlign: 'center', marginTop: 32 }}>
          <Button 
            type="primary" 
            size="large"
            icon={<SaveOutlined />}
            loading={loading}
            onClick={handleSave}
            style={{ marginRight: 16 }}
          >
            保存设置
          </Button>
          <Button 
            size="large"
            icon={<ReloadOutlined />}
            onClick={handleReset}
          >
            重置
          </Button>
        </div>
      </div>
    </div>
  )
}

export default SchoolInfo