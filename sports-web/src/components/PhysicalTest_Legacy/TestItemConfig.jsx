import { useState, useEffect } from 'react'
import {
  Card, Table, Select, Space, Typography, Tag, Statistic,
  Row, Col, message, Spin
} from 'antd'
import {
  CheckCircleOutlined, TrophyOutlined, TeamOutlined
} from '@ant-design/icons'
import api from '../../services/api'

const { Title, Text } = Typography
const { Option } = Select

// 年级选项（按顺序）
const GRADE_OPTIONS = [
  '小学一年级', '小学二年级', '小学三年级', '小学四年级', '小学五年级', '小学六年级',
  '初中一年级', '初中二年级', '初中三年级',
  '高中一年级', '高中二年级', '高中三年级'
]

const TestItemConfig = () => {
  const [loading, setLoading] = useState(false)
  const [testItems, setTestItems] = useState([])
  const [selectedGrade, setSelectedGrade] = useState('小学一年级')
  const [selectedGender, setSelectedGender] = useState('男')
  const [statistics, setStatistics] = useState({})

  useEffect(() => {
    fetchTestItems()
  }, [])

  const fetchTestItems = async () => {
    setLoading(true)
    try {
      const versionResponse = await api.get('/national-standards/versions/active')
      const activeVersion = versionResponse.data?.data
      
      if (!activeVersion?.id) {
        throw new Error('未找到激活版本')
      }
      
      const itemsResponse = await api.get(`/national-standards/versions/${activeVersion.id}/items`)
      const items = itemsResponse.data?.data || []
      
      setTestItems(items)
      calculateStatistics(items)
      message.success(`成功加载 ${items.length} 个测试项目`)
    } catch (error) {
      console.error('加载测试项目失败:', error)
      message.error('加载测试项目失败: ' + (error.response?.data?.detail || error.message))
    } finally {
      setLoading(false)
    }
  }

  const calculateStatistics = (items) => {
    const stats = {
      total: items.length,
      byGrade: {},
      byGender: { '男': 0, '女': 0 }
    }
    
    items.forEach(item => {
      if (!stats.byGrade[item.grade]) {
        stats.byGrade[item.grade] = { total: 0, male: 0, female: 0 }
      }
      stats.byGrade[item.grade].total++
      if (item.gender === '男') {
        stats.byGrade[item.grade].male++
        stats.byGender['男']++
      } else {
        stats.byGrade[item.grade].female++
        stats.byGender['女']++
      }
    })
    
    setStatistics(stats)
  }

  const getCurrentItems = () => {
    return testItems
      .filter(item => item.grade === selectedGrade && item.gender === selectedGender)
      .sort((a, b) => a.sort_order - b.sort_order)
  }

  // 格式化时间显示（处理分秒格式）
  const formatTimeValue = (value) => {
    if (!value) return value
    
    // 清理多余的引号和转义字符
    let cleaned = String(value).replace(/["""]/g, '')
    
    // 如果包含单引号，说明是分秒格式 (如 "1'36" 或 "3'40")
    if (cleaned.includes("'")) {
      // 已经是 分'秒 格式，直接返回
      return cleaned
    }
    
    // 如果是纯数字（秒），转换为分秒格式
    const seconds = parseFloat(cleaned)
    if (!isNaN(seconds) && seconds >= 60) {
      const minutes = Math.floor(seconds / 60)
      const secs = Math.round(seconds % 60)
      return `${minutes}'${secs.toString().padStart(2, '0')}`
    }
    
    return cleaned
  }

  const renderCriteriaValue = (criteria, unit) => {
    if (!criteria) return '-'
    
    // 新格式：直接从value字段获取
    if (criteria.value !== undefined) {
      let value = criteria.value
      
      // 处理时间格式（分秒）
      if (typeof value === 'string' && value.includes('"')) {
        value = formatTimeValue(value)
        return value
      }
      
      // 如果value已经包含范围或比较符号，直接返回（不加单位）
      if (typeof value === 'string' && (value.includes('~') || value.includes('≤') || value.includes('≥'))) {
        return value
      }
      
      // 否则添加单位（带括号）
      return `${value} (${unit})`
    }
    
    // 兼容旧格式
    // BMI处理
    if (criteria.min_bmi !== undefined && criteria.max_bmi !== undefined) {
      return `${criteria.min_bmi} - ${criteria.max_bmi}`
    }
    
    // 数值范围
    if (criteria.min_value !== undefined && criteria.max_value !== undefined) {
      return `${criteria.min_value} - ${criteria.max_value} (${unit})`
    }
    if (criteria.min_value !== undefined) return `≥ ${criteria.min_value} (${unit})`
    if (criteria.max_value !== undefined) return `≤ ${criteria.max_value} (${unit})`
    
    // 时间、距离、次数
    if (criteria.max_time !== undefined) return `≤ ${formatTimeValue(criteria.max_time)}`
    if (criteria.min_distance !== undefined) return `≥ ${criteria.min_distance} (${unit})`
    if (criteria.min_count !== undefined) return `≥ ${criteria.min_count} (${unit})`
    
    return '-'
  }

  const columns = [
    {
      title: '序号',
      dataIndex: 'sort_order',
      width: 70,
      align: 'center',
      render: (text) => <Tag color="blue">{text}</Tag>
    },
    {
      title: '项目名称',
      dataIndex: 'item_name',
      width: 140,
      render: (text, record) => (
        <Space>
          <Text strong>{text}</Text>
          {record.item_type === 'required' && (
            <Tag color="red" icon={<CheckCircleOutlined />}>必测</Tag>
          )}
        </Space>
      )
    },
    {
      title: '单位',
      dataIndex: 'unit',
      width: 80,
      align: 'center'
    },
    {
      title: '优秀标准',
      key: 'excellent',
      width: 150,
      render: (_, record) => {
        const criteria = record.scoring_criteria?.excellent
        return criteria ? renderCriteriaValue(criteria, record.unit) : '-'
      }
    },
    {
      title: '良好标准',
      key: 'good',
      width: 150,
      render: (_, record) => {
        const criteria = record.scoring_criteria?.good
        return criteria ? renderCriteriaValue(criteria, record.unit) : '-'
      }
    },
    {
      title: '及格标准',
      key: 'pass',
      width: 150,
      render: (_, record) => {
        const criteria = record.scoring_criteria?.pass
        return criteria ? renderCriteriaValue(criteria, record.unit) : '-'
      }
    },
    {
      title: '权重',
      dataIndex: 'weight',
      width: 80,
      align: 'center',
      render: (weight) => `${weight}%`
    },
    {
      title: '状态',
      dataIndex: 'is_active',
      width: 80,
      align: 'center',
      render: (active) => (
        <Tag color={active ? 'success' : 'default'}>
          {active ? '启用' : '禁用'}
        </Tag>
      )
    }
  ]

  const currentItems = getCurrentItems()
  const currentStats = statistics.byGrade?.[selectedGrade] || { total: 0, male: 0, female: 0 }

  return (
    <div style={{ padding: '24px', background: '#f0f2f5', minHeight: '100vh' }}>
      <Card bordered={false}>
        {/* 顶部标题和统计 */}
        <div style={{ marginBottom: 24 }}>
          <Title level={3} style={{ marginBottom: 16 }}>
            <TrophyOutlined style={{ marginRight: 8 }} />
            国家学生体质健康标准测试项目
          </Title>
          
          <Row gutter={16} style={{ marginBottom: 24 }}>
            <Col span={6}>
              <Card>
                <Statistic
                  title="总项目数"
                  value={statistics.total || 0}
                  suffix="项"
                  valueStyle={{ color: '#3f8600' }}
                />
              </Card>
            </Col>
            <Col span={6}>
              <Card>
                <Statistic
                  title="当前年级项目"
                  value={currentStats.total}
                  suffix="项"
                  valueStyle={{ color: '#1890ff' }}
                />
              </Card>
            </Col>
            <Col span={6}>
              <Card>
                <Statistic
                  title="男生项目"
                  value={currentStats.male}
                  suffix="项"
                  prefix={<TeamOutlined />}
                />
              </Card>
            </Col>
            <Col span={6}>
              <Card>
                <Statistic
                  title="女生项目"
                  value={currentStats.female}
                  suffix="项"
                  prefix={<TeamOutlined />}
                />
              </Card>
            </Col>
          </Row>

          {/* 筛选器 */}
          <Space size="large">
            <Space>
              <Text strong>年级：</Text>
              <Select
                value={selectedGrade}
                onChange={setSelectedGrade}
                style={{ width: 160 }}
              >
                {GRADE_OPTIONS.map(grade => (
                  <Option key={grade} value={grade}>{grade}</Option>
                ))}
              </Select>
            </Space>
            
            <Space>
              <Text strong>性别：</Text>
              <Select
                value={selectedGender}
                onChange={setSelectedGender}
                style={{ width: 100 }}
              >
                <Option value="男">男生</Option>
                <Option value="女">女生</Option>
              </Select>
            </Space>

            <Text type="secondary">
              当前显示：{selectedGrade} {selectedGender}生 ({currentItems.length} 项)
            </Text>
          </Space>
        </div>

        {/* 表格 */}
        <Spin spinning={loading}>
          <Table
            columns={columns}
            dataSource={currentItems}
            rowKey="id"
            pagination={false}
            bordered
            size="middle"
          />
        </Spin>
      </Card>
    </div>
  )
}

export default TestItemConfig
