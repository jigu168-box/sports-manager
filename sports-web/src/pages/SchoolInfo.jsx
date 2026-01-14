import { useState, useEffect } from 'react'
import { Form, Input, Select, Button, Card, Row, Col, message, Spin, InputNumber, Space } from 'antd'
import { SaveOutlined, ReloadOutlined, BankOutlined } from '@ant-design/icons'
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
  
  useEffect(() => { dispatch(fetchSchoolInfo()) }, [dispatch])
  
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
  
  const handleSave = async () => {
    try {
      const values = await form.validateFields()
      setLoading(true)
      await dispatch(updateSchoolInfo(values)).unwrap()
      message.success('保存成功')
      dispatch(fetchSchoolInfo())
    } catch (error) {
      message.error(error || '保存失败')
    } finally {
      setLoading(false)
    }
  }
  
  const handleReset = () => {
    form.resetFields()
    dispatch(fetchSchoolInfo())
  }
  
  if (schoolInfo.loading) {
    return (
      <div style={{ display: 'flex', justifyContent: 'center', alignItems: 'center', height: '100%' }}>
        <Spin size="large" />
      </div>
    )
  }
  
  return (
    <div style={{ display: 'flex', flexDirection: 'column', height: '100%', padding: '16px', overflow: 'auto' }}>
      {/* 页面标题 */}
      <div style={{ marginBottom: '16px', flexShrink: 0 }}>
        <h1 style={{ margin: 0, fontSize: '20px', fontWeight: 'bold' }}>
          <BankOutlined style={{ marginRight: '8px' }} />
          学校信息管理
        </h1>
      </div>
      
      <Form form={form} layout="vertical">
        {/* 基本信息 */}
        <Card size="small" title="基本信息" style={{ marginBottom: '16px' }}>
          <Row gutter={16}>
            <Col xs={24} sm={12}>
              <Form.Item name="schoolName" label="学校名称" rules={[{ required: true, message: '请输入学校名称' }]}>
                <Input placeholder="学校名称" />
              </Form.Item>
            </Col>
            <Col xs={24} sm={12}>
              <Form.Item name="schoolLevel" label="学校类型" rules={[{ required: true, message: '请选择学校类型' }]}>
                <Select placeholder="选择学校类型">
                  {SCHOOL_TYPE_OPTIONS.map(opt => <Option key={opt.value} value={opt.value}>{opt.label}</Option>)}
                </Select>
              </Form.Item>
            </Col>
          </Row>
          <Row gutter={16}>
            <Col xs={24} sm={12}>
              <Form.Item name="principal" label="校长姓名">
                <Input placeholder="校长姓名" />
              </Form.Item>
            </Col>
            <Col xs={24} sm={12}>
              <Form.Item name="establishedYear" label="建校年份">
                <InputNumber placeholder="建校年份" min={1900} max={new Date().getFullYear()} style={{ width: '100%' }} />
              </Form.Item>
            </Col>
          </Row>
          <Row gutter={16}>
            <Col xs={24} sm={12}>
              <Form.Item name="phone" label="联系电话" rules={[{ pattern: /^1[3-9]\d{9}$|^0\d{2,3}-?\d{7,8}$/, message: '请输入正确的电话号码' }]}>
                <Input placeholder="联系电话" />
              </Form.Item>
            </Col>
            <Col xs={24} sm={12}>
              <Form.Item name="email" label="邮箱地址" rules={[{ type: 'email', message: '请输入正确的邮箱' }]}>
                <Input placeholder="邮箱地址" />
              </Form.Item>
            </Col>
          </Row>
          <Form.Item name="address" label="学校地址">
            <Input placeholder="学校地址" />
          </Form.Item>
          <Form.Item name="description" label="学校简介">
            <TextArea placeholder="学校简介" rows={3} showCount maxLength={500} />
          </Form.Item>
        </Card>
        
        {/* 统计信息 */}
        <Card size="small" title="统计信息" style={{ marginBottom: '16px' }}>
          <Row gutter={16}>
            <Col xs={12} sm={6}>
              <Form.Item name="totalStudents" label="学生总数">
                <InputNumber placeholder="学生数" min={0} style={{ width: '100%' }} />
              </Form.Item>
            </Col>
            <Col xs={12} sm={6}>
              <Form.Item name="totalTeachers" label="教师总数">
                <InputNumber placeholder="教师数" min={0} style={{ width: '100%' }} />
              </Form.Item>
            </Col>
            <Col xs={12} sm={6}>
              <Form.Item name="campusArea" label="校园面积(㎡)">
                <Input placeholder="校园面积" />
              </Form.Item>
            </Col>
            <Col xs={12} sm={6}>
              <Form.Item name="buildingArea" label="建筑面积(㎡)">
                <Input placeholder="建筑面积" />
              </Form.Item>
            </Col>
          </Row>
        </Card>
        
        {/* 操作按钮 */}
        <div style={{ textAlign: 'center', flexShrink: 0 }}>
          <Space>
            <Button type="primary" icon={<SaveOutlined />} loading={loading} onClick={handleSave}>保存设置</Button>
            <Button icon={<ReloadOutlined />} onClick={handleReset}>重置</Button>
          </Space>
        </div>
      </Form>
    </div>
  )
}

export default SchoolInfo
