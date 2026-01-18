import React from 'react'
import { Pie } from '@ant-design/plots'
import { Empty } from 'antd'

const GradeDistributionChart = ({ data }) => {
  if (!data || data.length === 0) {
    return <Empty description="暂无数据" />
  }

  const config = {
    data,
    angleField: 'value',
    colorField: 'type',
    radius: 0.8,
    label: {
      type: 'outer',
      content: '{name} {percentage}',
    },
    interactions: [
      {
        type: 'element-active',
      },
    ],
    color: ['#52c41a', '#1890ff', '#faad14', '#ff4d4f'],
    legend: {
      position: 'bottom',
    },
    statistic: {
      title: false,
      content: {
        style: {
          whiteSpace: 'pre-wrap',
          overflow: 'hidden',
          textOverflow: 'ellipsis',
        },
        content: '成绩分布',
      },
    },
  }

  return <Pie {...config} />
}

export default GradeDistributionChart