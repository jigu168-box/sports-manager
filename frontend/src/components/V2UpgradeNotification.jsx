import React, { useState } from 'react'
import { Alert, Button, Space } from 'antd'
import { RocketOutlined, CloseOutlined } from '@ant-design/icons'
import { useNavigate } from 'react-router-dom'

const V2UpgradeNotification = () => {
  const [visible, setVisible] = useState(true)
  const navigate = useNavigate()

  if (!visible) return null

  return (
    <Alert
      message="🚀 系统已升级到V2版本！"
      description={
        <div>
          <p style={{ margin: '8px 0' }}>
            我们已经升级到更快、更稳定的V2系统。新版本提供了更好的用户体验和性能。
          </p>
          <Space>
            <Button 
              type="primary" 
              icon={<RocketOutlined />}
              onClick={() => navigate('/users-v2')}
              size="small"
            >
              体验V2用户管理
            </Button>
            <Button 
              onClick={() => navigate('/students-v2')}
              size="small"
            >
              V2学生管理
            </Button>
            <Button 
              onClick={() => navigate('/classes-v2')}
              size="small"
            >
              V2班级管理
            </Button>
          </Space>
        </div>
      }
      type="info"
      showIcon
      closable
      onClose={() => setVisible(false)}
      style={{
        margin: '16px 24px',
        borderRadius: '8px',
        background: 'linear-gradient(135deg, #e6f7ff 0%, #f0f9ff 100%)',
        border: '1px solid #91d5ff'
      }}
    />
  )
}

export default V2UpgradeNotification