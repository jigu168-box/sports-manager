/**
 * 成绩分布雷达图
 * 使用Ant Design Charts的Bar组件（改用柱状图更清晰）
 */
import React from 'react'
import { Bar } from '@ant-design/charts'
import { Empty } from 'antd'

const ScoreRadarChart = ({ data }) => {
  // 数据验证
  if (!data || !Array.isArray(data) || data.length === 0) {
    return <Empty description="暂无数据" />
  }

  // 转换数据格式 - 确保value是数字，并过滤无效数据
  const chartData = data
    .filter(item => item && (item.range || item.item || item.count !== undefined || item.score !== undefined))
    .map(item => ({
      name: String(item.range || item.item || '未知'),
      value: typeof (item.count || item.score) === 'number' && !isNaN(item.count || item.score) 
        ? (item.count || item.score) 
        : 0
    }))

  // 如果过滤后没有有效数据
  if (chartData.length === 0) {
    return <Empty description="暂无有效数据" />
  }

  const config = {
    data: chartData,
    xField: 'value',
    yField: 'name',
    seriesField: 'name',
    color: ['#1890ff'],
    meta: {
      name: {
        alias: '分数区间'
      },
      value: {
        alias: '人数'
      }
    },
    label: {
      position: 'right',
      style: {
        fill: '#000',
        fontSize: 11,
      }
    }
  }

  return (
    <div style={{ height: 300 }}>
      <Bar {...config} />
    </div>
  )
}

export default ScoreRadarChart
