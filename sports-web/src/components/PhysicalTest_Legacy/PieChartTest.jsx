/**
 * 饼图测试组件
 */
import { Card } from 'antd'
import { Pie } from '@ant-design/charts'

const PieChartTest = () => {
  const data = [
    { grade: '优秀', count: 587 },
    { grade: '良好', count: 174 },
    { grade: '及格', count: 51 },
    { grade: '不及格', count: 5 }
  ]

  const config = {
    data,
    angleField: 'count',
    colorField: 'grade',
    radius: 0.8,
    label: {
      type: 'outer',
      content: '{name} {percentage}'
    },
    interactions: [{ type: 'element-active' }]
  }

  console.log('测试饼图数据:', data)
  console.log('测试饼图配置:', config)

  return (
    <div style={{ padding: 20 }}>
      <Card title="饼图测试">
        <div style={{ height: 400 }}>
          <Pie {...config} />
        </div>
      </Card>
    </div>
  )
}

export default PieChartTest
