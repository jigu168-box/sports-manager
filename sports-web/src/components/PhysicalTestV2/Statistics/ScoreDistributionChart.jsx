import React from 'react'
import { Column } from '@ant-design/plots'
import { Empty } from 'antd'

const ScoreDistributionChart = ({ data }) => {
  if (!data || data.length === 0) {
    return <Empty description="暂无数据" />
  }

  const config = {
    data,
    xField: 'range',
    yField: 'count',
    label: {
      position: 'middle',
      style: {
        fill: '#FFFFFF',
        opacity: 0.6,
      },
    },
    xAxis: {
      label: {
        autoHide: true,
        autoRotate: false,
      },
    },
    meta: {
      range: {
        alias: '分数区间',
      },
      count: {
        alias: '人数',
      },
    },
    color: '#1890ff',
  }

  return <Column {...config} />
}

export default ScoreDistributionChart