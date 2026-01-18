import React from 'react'
import { Column, Line } from '@ant-design/plots'
import { Empty } from 'antd'

const ComparisonCharts = ({ data, type }) => {
  if (!data || data.length === 0) {
    return <Empty description="暂无数据" />
  }

  const getConfig = () => {
    const baseConfig = {
      data,
      height: 300,
      autoFit: true,
    }

    switch (type) {
      case 'grade':
        return {
          ...baseConfig,
          xField: 'grade',
          yField: 'averageScore',
          seriesField: 'category',
          color: ['#1890ff', '#52c41a', '#faad14'],
          meta: {
            grade: { alias: '年级' },
            averageScore: { alias: '平均分' },
          },
        }
      
      case 'gender':
        return {
          ...baseConfig,
          xField: 'gender',
          yField: 'averageScore',
          seriesField: 'category',
          color: ['#1890ff', '#ff4d4f'],
          meta: {
            gender: { alias: '性别' },
            averageScore: { alias: '平均分' },
          },
        }
      
      case 'item':
        return {
          ...baseConfig,
          xField: 'itemName',
          yField: 'averageScore',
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
            itemName: { alias: '测试项目' },
            averageScore: { alias: '平均分' },
          },
          color: '#722ed1',
        }
      
      default:
        return baseConfig
    }
  }

  const config = getConfig()

  // 根据类型选择图表组件
  const ChartComponent = type === 'grade' ? Line : Column

  return <ChartComponent {...config} />
}

export default ComparisonCharts