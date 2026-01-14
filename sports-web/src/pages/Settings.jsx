import React, { useEffect, useState } from 'react'
import { Card, Form, Switch, Select, Button, message, Row, Col, Space, Divider } from 'antd'
import { SettingOutlined, SaveOutlined, ReloadOutlined } from '@ant-design/icons'
import { authService } from '../services'

const { Option } = Select

const Settings = () => {
  const [loading, setLoading] = useState(false)
  const [form] = Form.useForm()
  const [settings, setSettings] = useState({
    theme: 'light',
    language: 'zh-CN',
    pageSize: 20,
    emailNotifications: true,
    systemNotifications: true,
    soundEnabled: true,
    autoSave: true,
    confirmDelete: true
  })

  const fetchUserSettings = async () => {
    try {
      setLoading(true)
      const response = await authService.getSettings()
      setSettings({ ...settings, ...response })
      form.setFieldsValue({ ...settings, ...response })
    } catch (error) {
      message.error(`获取设置失败: ${error.message}`)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { fetchUserSettings() }, [])

  const handleSaveSettings = async (values) => {
    try {
      setLoading(true)
      await authService.updateSettings(values)
      setSettings({ ...settings, ...values })
      message.success('设置保存成功')
    } catch (error) {
      message.error(`保存失败: ${error.message}`)
    } finally {
      setLoading(false)
    }
  }

  const handleResetSettings = () => {
    const defaultSettings = {
      theme: 'light', language: 'zh-CN', pageSize: 20,
      emailNotifications: true, systemNotifications: true, soundEnabled: true,
      autoSave: true, confirmDelete: true
    }
    setSettings(defaultSettings)
    form.setFieldsValue(defaultSettings)
    message.info('已重置为默认值')
  }

  return (
    <div style={{ display: 'flex', flexDirection: 'column', height: '100%', padding: '16px', overflow: 'auto' }}>
      <div style={{ marginBottom: '16px' }}>
        <h1 style={{ margin: 0, fontSize: '20px', fontWeight: 'bold' }}>
          <SettingOutlined style={{ marginRight: '8px' }} />用户设置
        </h1>
      </div>

      <Form form={form} layout="vertical" onFinish={handleSaveSettings} initialValues={settings}>
        <Row gutter={16}>
          <Col xs={24} md={12}>
            <Card size="small" title="界面设置" style={{ marginBottom: '16px' }}>
              <Row gutter={16}>
                <Col span={12}>
                  <Form.Item name="theme" label="主题模式">
                    <Select>
                      <Option value="light">浅色</Option>
                      <Option value="dark">深色</Option>
                      <Option value="auto">自动</Option>
                    </Select>
                  </Form.Item>
                </Col>
                <Col span={12}>
                  <Form.Item name="language" label="界面语言">
                    <Select>
                      <Option value="zh-CN">简体中文</Option>
                      <Option value="en-US">English</Option>
                    </Select>
                  </Form.Item>
                </Col>
              </Row>
              <Form.Item name="pageSize" label="每页显示条数">
                <Select>
                  <Option value={10}>10 条/页</Option>
                  <Option value={20}>20 条/页</Option>
                  <Option value={50}>50 条/页</Option>
                </Select>
              </Form.Item>
            </Card>
          </Col>

          <Col xs={24} md={12}>
            <Card size="small" title="通知设置" style={{ marginBottom: '16px' }}>
              <Form.Item name="emailNotifications" label="邮件通知" valuePropName="checked">
                <Switch />
              </Form.Item>
              <Form.Item name="systemNotifications" label="系统通知" valuePropName="checked">
                <Switch />
              </Form.Item>
              <Form.Item name="soundEnabled" label="通知声音" valuePropName="checked">
                <Switch />
              </Form.Item>
            </Card>
          </Col>
        </Row>

        <Row gutter={16}>
          <Col xs={24} md={12}>
            <Card size="small" title="系统设置" style={{ marginBottom: '16px' }}>
              <Form.Item name="autoSave" label="自动保存" valuePropName="checked">
                <Switch />
              </Form.Item>
              <Form.Item name="confirmDelete" label="删除确认" valuePropName="checked">
                <Switch />
              </Form.Item>
            </Card>
          </Col>
        </Row>

        <Divider />
        
        <div style={{ textAlign: 'center' }}>
          <Space>
            <Button icon={<ReloadOutlined />} onClick={handleResetSettings}>重置为默认</Button>
            <Button type="primary" htmlType="submit" icon={<SaveOutlined />} loading={loading}>保存设置</Button>
          </Space>
        </div>
      </Form>
    </div>
  )
}

export default Settings
