/**
 * 性别成绩对比图
 * 使用Ant Design Charts的Column组件
 */
import React from 'react'
import { Column } from '@ant-design/charts'
import { Empty } from 'antd'

const GenderComparisonChart = ({ data }) => {
  // 调试日志
  console.log('[GenderComparisonChart] 接收到的data:', data)
  console.log('[GenderComparisonChart] data类型:', typeof data)
  console.log('[GenderComparisonChart] 是否为数组:', Array.isArray(data))
  
  // 数据验证
  if (!data || !Array.isArray(data) || data.length === 0) {
    console.log('[GenderComparisonChart] 数据验证失败，显示Empty')
    return <Empty description="暂无数据" />
  }

  // 转换数据格式 - 确保score是数字，并过滤无效数据
  const chartData = data
    .filter(item => item && (item.gender || item.score !== undefined))
    .map(item => ({
      gender: item.gender === 'male' ? '男生' : item.gender === 'female' ? '女生' : String(item.gender || '未知'),
      score: typeof item.score === 'number' && !isNaN(item.score) ? item.score : 0
    }))

  console.log('[GenderComparisonChart] 转换后的chartData:', chartData)
  console.log('[GenderComparisonChart] chartData长度:', chartData.length)

  // 如果过滤后没有有效数据
  if (chartData.length === 0) {
    console.log('[GenderComparisonChart] 过滤后数据为空，显示Empty')
    return <Empty description="暂无有效数据" />
  }

  const config = {
    data: chartData,
    xField: 'gender',
    yField: 'score',
    color: ['#1890ff'],
    meta: {
      gender: {
        alias: '性别'
      },
      score: {
        alias: '平均分'
      }
    },
    label: {
      position: 'top',
      style: {
        fill: '#000',
        fontSize: 12,
      }
    }
  }

  return (
    <div style={{ height: 300 }}>
      <Column {...config} />
    </div>
  )
}

export default GenderComparisonChart
