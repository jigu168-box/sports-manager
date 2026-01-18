/**
 * 项目达标率分析图
 * 使用Ant Design Charts的Column组件
 */
import React from 'react'
import { Column } from '@ant-design/charts'
import { Empty } from 'antd'

const ItemAnalysisChart = ({ data }) => {
  // 数据验证
  if (!data || !Array.isArray(data) || data.length === 0) {
    return <Empty description="暂无数据" />
  }

  // 转换数据格式 - 确保score是数字，并过滤无效数据
  const chartData = data
    .filter(item => item && (item.item || item.score !== undefined))
    .map(item => ({
      item: String(item.item || '未知'),
      score: typeof item.score === 'number' && !isNaN(item.score) ? item.score : 0
    }))

  // 如果过滤后没有有效数据
  if (chartData.length === 0) {
    return <Empty description="暂无有效数据" />
  }

  const config = {
    data: chartData,
    xField: 'item',
    yField: 'score',
    color: ['#1890ff'],
    meta: {
      item: {
        alias: '测试项目'
      },
      score: {
        alias: '平均分'
      }
    },
    label: {
      position: 'top',
      style: {
        fill: '#000',
        fontSize: 11,
      }
    }
  }

  return (
    <div style={{ height: 300 }}>
      <Column {...config} />
    </div>
  )
}

export default ItemAnalysisChart
