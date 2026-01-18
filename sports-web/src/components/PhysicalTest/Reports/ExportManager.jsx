import React, { useState } from 'react'
import { 
  Card, 
  Form, 
  Select, 
  DatePicker, 
  Button, 
  Space, 
  Radio,
  Checkbox,
  Row,
  Col,
  message,
  Progress
} from 'antd'
import { DownloadOutlined, FileExcelOutlined, FilePdfOutlined } from '@ant-design/icons'
import { useSelector, useDispatch } from 'react-redux'
import { exportPhysicalTestData } from '../../../store/physicalTestSlice'

const { Option } = Select
const { RangePicker } = DatePicker

const ExportManager = () => {
  const dispatch = useDispatch()
  const { loading } = useSelector(state => state.physicalTest)
  const [form] = Form.useForm()
  const [exportProgress, setExportProgress] = useState(0)
  const [exporting, setExporting] = useState(false)

  const handleExport = async (values) => {
    try {
      setExporting(true)
      setExportProgress(0)

      // 模拟导出进度
      const progressInterval = setInterval(() => {
        setExportProgress(prev => {
          if (prev >= 90) {
            clearInterval(progressInterval)
            return 90
          }
          return prev + 10
        })
      }, 200)

      const exportData = {
        ...values,
        dateRange: values.dateRange ? [
          values.dateRange[0].format('YYYY-MM-DD'),
          values.dateRange[1].format('YYYY-MM-DD')
        ] : null
      }

      await dispatch(exportPhysicalTestData(exportData)).unwrap()
      
      clearInterval(progressInterval)
      setExportProgress(100)
      message.success('导出成功')
      
      setTimeout(() => {
        setExportProgress(0)
        setExporting(false)
      }, 1000)
    } catch (error) {
      setExporting(false)
      setExportProgress(0)
      message.error('导出失败：' + error.message)
    }
  }

  const exportTemplates = [
    {
      label: '学生体测成绩单',
      value: 'student_report',
      description: '包含学生基本信息和各项测试成绩'
    },
    {
      label: '班级体测统计表',
      value: 'class_statistics',
      description: '按班级统计的体测数据汇总'
    },
    {
      label: '年级体测分析报告',
      value: 'grade_analysis',
      description: '年级整体体测情况分析'
    },
    {
      label: '国家标准合规报告',
      value: 'national_standard',
      description: '符合国家学生体质健康标准的报告格式'
    }
  ]

  const exportFields = [
    { label: '学生基本信息', value: 'basic_info' },
    { label: '身体形态指标', value: 'body_shape' },
    { label: '身体机能指标', value: 'body_function' },
    { label: '身体素质指标', value: 'body_quality' },
    { label: '总分和等级', value: 'score_grade' },
    { label: '审核信息', value: 'audit_info' }
  ]

  return (
    <Card title="数据导出管理">
      <Form
        form={form}
        layout="vertical"
        onFinish={handleExport}
        initialValues={{
          format: 'excel',
          template: 'student_report',
          fields: ['basic_info', 'score_grade']
        }}
      >
        <Row gutter={16}>
          <Col xs={24} md={12}>
            <Form.Item
              name="template"
              label="导出模板"
              rules={[{ required: true, message: '请选择导出模板' }]}
            >
              <Select placeholder="请选择导出模板">
                {exportTemplates.map(template => (
                  <Option key={template.value} value={template.value}>
                    <div>
                      <div>{template.label}</div>
                      <div style={{ fontSize: '12px', color: '#666' }}>
                        {template.description}
                      </div>
                    </div>
                  </Option>
                ))}
              </Select>
            </Form.Item>
          </Col>

          <Col xs={24} md={12}>
            <Form.Item
              name="format"
              label="导出格式"
              rules={[{ required: true, message: '请选择导出格式' }]}
            >
              <Radio.Group>
                <Radio.Button value="excel">
                  <FileExcelOutlined /> Excel
                </Radio.Button>
                <Radio.Button value="pdf">
                  <FilePdfOutlined /> PDF
                </Radio.Button>
              </Radio.Group>
            </Form.Item>
          </Col>
        </Row>

        <Row gutter={16}>
          <Col xs={24} md={12}>
            <Form.Item name="grade" label="年级筛选">
              <Select 
                mode="multiple" 
                placeholder="选择年级（不选则导出全部）"
                allowClear
              >
                <Option value="一年级">一年级</Option>
                <Option value="二年级">二年级</Option>
                <Option value="三年级">三年级</Option>
                <Option value="四年级">四年级</Option>
                <Option value="五年级">五年级</Option>
                <Option value="六年级">六年级</Option>
              </Select>
            </Form.Item>
          </Col>

          <Col xs={24} md={12}>
            <Form.Item name="className" label="班级筛选">
              <Select 
                mode="multiple" 
                placeholder="选择班级（不选则导出全部）"
                allowClear
              >
                <Option value="1班">1班</Option>
                <Option value="2班">2班</Option>
                <Option value="3班">3班</Option>
                <Option value="4班">4班</Option>
              </Select>
            </Form.Item>
          </Col>
        </Row>

        <Row gutter={16}>
          <Col xs={24} md={12}>
            <Form.Item name="dateRange" label="测试日期范围">
              <RangePicker style={{ width: '100%' }} />
            </Form.Item>
          </Col>

          <Col xs={24} md={12}>
            <Form.Item name="schoolYear" label="学年">
              <Select placeholder="选择学年" allowClear>
                <Option value="2025-2026">2025-2026学年</Option>
                <Option value="2024-2025">2024-2025学年</Option>
                <Option value="2023-2024">2023-2024学年</Option>
              </Select>
            </Form.Item>
          </Col>
        </Row>

        <Form.Item
          name="fields"
          label="导出字段"
          rules={[{ required: true, message: '请选择要导出的字段' }]}
        >
          <Checkbox.Group>
            <Row>
              {exportFields.map(field => (
                <Col span={8} key={field.value}>
                  <Checkbox value={field.value}>
                    {field.label}
                  </Checkbox>
                </Col>
              ))}
            </Row>
          </Checkbox.Group>
        </Form.Item>

        <Form.Item name="approved" label="审核状态筛选">
          <Radio.Group>
            <Radio value={undefined}>全部</Radio>
            <Radio value={true}>仅已审核</Radio>
            <Radio value={false}>仅未审核</Radio>
          </Radio.Group>
        </Form.Item>

        {exporting && (
          <div style={{ marginBottom: 16 }}>
            <div style={{ marginBottom: 8 }}>导出进度：</div>
            <Progress 
              percent={exportProgress} 
              status={exportProgress === 100 ? 'success' : 'active'}
            />
          </div>
        )}

        <Form.Item>
          <Space>
            <Button 
              type="primary" 
              htmlType="submit" 
              icon={<DownloadOutlined />}
              loading={exporting}
              disabled={exporting}
            >
              {exporting ? '导出中...' : '开始导出'}
            </Button>
            <Button onClick={() => form.resetFields()}>
              重置
            </Button>
          </Space>
        </Form.Item>
      </Form>
    </Card>
  )
}

export default ExportManager