/**
 * 统计数据调试组件
 * 用于调试统计API数据
 */
import { useEffect, useState } from 'react'
import { Card, Button, Space } from 'antd'

const StatisticsDebug = () => {
  const [statistics, setStatistics] = useState(null)
  const [loading, setLoading] = useState(false)

  const loadStatistics = async () => {
    setLoading(true)
    try {
      const response = await fetch('/api/sports/tests/statistics/overview', {
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('access_token')}`,
          'Content-Type': 'application/json'
        }
      })
      
      console.log('API响应状态:', response.status)
      
      if (response.ok) {
        const result = await response.json()
        console.log('API返回原始数据:', result)
        setStatistics(result)
      } else {
        const errorText = await response.text()
        console.error('API错误:', errorText)
      }
    } catch (error) {
      console.error('请求异常:', error)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadStatistics()
  }, [])

  return (
    <div style={{ padding: 20 }}>
      <Card title="统计数据调试">
        <Space direction="vertical" style={{ width: '100%' }}>
          <Button onClick={loadStatistics} loading={loading}>
            重新加载数据
          </Button>
          
          <div>
            <h3>原始API数据:</h3>
            <pre style={{ background: '#f5f5f5', padding: 10, overflow: 'auto' }}>
              {JSON.stringify(statistics, null, 2)}
            </pre>
          </div>
          
          {statistics?.success && statistics?.data && (
            <div>
              <h3>解析后的数据:</h3>
              <p>已测人数: {statistics.data.tested}</p>
              <p>优秀率: {statistics.data.excellentRate}%</p>
              <p>良好率: {statistics.data.goodRate}%</p>
              <p>等级分布: {JSON.stringify(statistics.data.gradeDistribution)}</p>
            </div>
          )}
        </Space>
      </Card>
    </div>
  )
}

export default StatisticsDebug