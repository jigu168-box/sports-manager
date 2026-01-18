/**
 * 年级成绩趋势图
 * 使用Ant Design Charts的Column组件
 */
import React from 'react'
import { Column } from '@ant-design/charts'
import { Empty } from 'antd'

const GradeTrendChart = ({ data }) => {
  // 调试日志
  console.log('[GradeTrendChart] 接收到的data:', data)
  console.log('[GradeTrendChart] data类型:', typeof data)
  console.log('[GradeTrendChart] 是否为数组:', Array.isArray(data))
  
  // 数据验证
  if (!data || !Array.isArray(data) || data.length === 0) {
    console.log('[GradeTrendChart] 数据验证失败，显示Empty')
    return <Empty description="暂无数据" />
  }

  // 转换数据格式 - 确保score是数字，并过滤无效数据
  const chartData = data
    .filter(item => item && (item.grade || item.score !== undefined))
    .map(item => ({
      grade: String(item.grade || '未知'),
      score: typeof item.score === 'number' && !isNaN(item.score) ? item.score : 0
    }))

  console.log('[GradeTrendChart] 转换后的chartData:', chartData)
  console.log('[GradeTrendChart] chartData长度:', chartData.length)

  // 如果过滤后没有有效数据
  if (chartData.length === 0) {
    console.log('[GradeTrendChart] 过滤后数据为空，显示Empty')
    return <Empty description="暂无有效数据" />
  }

  const config = {
    data: chartData,
    xField: 'grade',
    yField: 'score',
    color: ['#1890ff'],
    meta: {
      grade: {
        alias: '年级'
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

export default GradeTrendChart
