import React, { useState } from 'react'
import { Button, Card, Typography, message } from 'antd'

const { Title, Text } = Typography

/**
 * 最小化测试组件
 * 用于验证基本功能是否正常
 */
const MinimalTest = () => {
  const [count, setCount] = useState(0)
  const [data, setData] = useState([])

  const handleAddData = () => {
    const newItem = {
      id: Date.now().toString(),
      name: `测试项目 ${count + 1}`,
      created: new Date().toLocaleString()
    }
    setData([...data, newItem])
    setCount(count + 1)
    message.success('添加成功')
  }

  const handleClearData = () => {
    setData([])
    setCount(0)
    message.info('数据已清空')
  }

  return (
    <div style={{ padding: '24px', maxWidth: '800px', margin: '0 auto' }}>
      <Title level={2}>最小化测试</Title>
      
      <Card title="基本功能测试" style={{ marginBottom: 16 }}>
        <div style={{ marginBottom: 16 }}>
          <Button type="primary" onClick={handleAddData} style={{ marginRight: 8 }}>
            添加数据
          </Button>
          <Button onClick={handleClearData}>
            清空数据
          </Button>
        </div>
        
        <Text>当前数据数量: {data.length}</Text>
      </Card>

      <Card title="数据列表">
        {data.length === 0 ? (
          <Text type="secondary">暂无数据</Text>
        ) : (
          <div>
            {data.map((item, index) => (
              <div key={item.id} style={{ 
                padding: '8px', 
                marginBottom: '8px', 
                backgroundColor: '#f5f5f5', 
                borderRadius: '4px' 
              }}>
                <Text strong>{index + 1}. {item.name}</Text>
                <br />
                <Text type="secondary" style={{ fontSize: '12px' }}>
                  创建时间: {item.created}
                </Text>
              </div>
            ))}
          </div>
        )}
      </Card>

      <Card title="系统信息" style={{ marginTop: 16 }}>
        <Text>React 版本: {React.version}</Text>
        <br />
        <Text>当前时间: {new Date().toLocaleString()}</Text>
        <br />
        <Text>页面状态: 正常</Text>
      </Card>
    </div>
  )
}

export default MinimalTest