import { useState, useEffect } from 'react'
import {
  Card, Table, Button, Modal, Form, Input, InputNumber, Select,
  message, Space, Typography, Tag, Descriptions, Divider,
  Row, Col, Statistic, Alert, Tooltip, Tabs
} from 'antd'
import {
  EditOutlined, InfoCircleOutlined,
  CheckCircleOutlined, ExperimentOutlined, TrophyOutlined
} from '@ant-design/icons'

// 使用项目统一的API服务
import api from '../../services/api'

const { Title, Text } = Typography

// 年级分组配置
const GRADE_GROUPS = [
  {
    key: 'primary_12',
    label: '小学1-2年级',
    grades: ['小学一年级', '小学二年级'],
    icon: '📚',
    color: '#52c41a'
  },
  {
    key: 'primary_34',
    label: '小学3-4年级',
    grades: ['小学三年级', '小学四年级'],
    icon: '📖',
    color: '#1890ff'
  },
  {
    key: 'primary_56',
    label: '小学5-6年级',
    grades: ['小学五年级', '小学六年级'],
    icon: '📘',
    color: '#722ed1'
  },
  {
    key: 'junior',
    label: '初中1-3年级',
    grades: ['初中一年级', '初中二年级', '初中三年级'],
    icon: '🎓',
    color: '#fa8c16'
  },
  {
    key: 'senior',
    label: '高中1-3年级',
    grades: ['高中一年级', '高中二年级', '高中三年级'],
    icon: '🏆',
    color: '#eb2f96'
  }
]

const TestItemConfig = () => {
  const [loading, setLoading] = useState(false)
  const [testItems, setTestItems] = useState([])
  const [selectedGrade, setSelectedGrade] = useState('小学一年级')
  const [selectedGender, setSelectedGender] = useState('男')
  const [isModalVisible, setIsModalVisible] = useState(false)
  const [editingItem, setEditingItem] = useState(null)
  const [form] = Form.useForm()
  const [statistics, setStatistics] = useState({})

  // 加载测试项目数据
  useEffect(() => {
    fetchTestItems()
  }, [])

  const fetchTestItems = async () => {
    setLoading(true)
    try {
      console.log('正在加载测试项目...')
      
      // 1. 先获取当前激活版本（去掉/api/v2前缀，因为baseURL已经包含）
      const versionResponse = await api.get('/sports/standards/versions/active')
      console.log('激活版本响应:', versionResponse.data)
      
      const activeVersion = versionResponse.data?.data
      if (!activeVersion?.id) {
        throw new Error('未找到激活版本')
      }
      
      // 2. 使用版本ID获取测试项目（去掉/api/v2前缀，因为baseURL已经包含）
      const itemsResponse = await api.get(`/sports/standards/versions/${activeVersion.id}/items`)
      console.log('测试项目响应:', itemsResponse.data)
      
      // 处理响应数据结构
      const items = itemsResponse.data?.data || []
      console.log('解析到的项目数:', items.length)
      
      // 打印前几个项目的详细信息，特别是评分标准
      console.log('前3个项目详细信息:', JSON.stringify(items.slice(0, 3), null, 2))
      
      // 检查评分标准数据结构
      if (items.length > 0) {
        const firstItem = items[0]
        console.log('第一个项目的评分标准:', JSON.stringify(firstItem.scoring_criteria, null, 2))
      }
      
      // 确保身高和体重作为独立项目处理
      // 检查是否存在BMI项目但缺少身高或体重项目
      const hasBMIItem = items.some(item => 
        item.item_name.includes('BMI') || item.item_code === 'bmi'
      )
      const hasHeightItem = items.some(item => 
        item.item_name.includes('身高') || item.item_code === 'height'
      )
      const hasWeightItem = items.some(item => 
        item.item_name.includes('体重') || item.item_code === 'weight'
      )
      
      console.log('项目检查结果:', {
        hasBMIItem,
        hasHeightItem,
        hasWeightItem
      })
      
      // 向用户提供身高体重项目状态反馈
      if (hasBMIItem && (!hasHeightItem || !hasWeightItem)) {
        console.warn('警告：存在BMI项目，但缺少身高或体重项目。根据国家体质健康标准，身高和体重应作为独立项目。')
        message.warning('根据国家体质健康标准，身高和体重应作为独立项目，请检查后端配置。')
      }
      
      setTestItems(items)
      calculateStatistics(items)
      message.success(`成功加载 ${items.length} 个测试项目`)
    } catch (error) {
      console.error('加载测试项目失败:', error)
      console.error('错误详情:', error.response?.data || error.message)
      message.error(`加载测试项目失败: ${error.response?.data?.detail || error.message || '未知错误'}`)
    } finally {
      setLoading(false)
    }
  }

  // 计算统计数据
  const calculateStatistics = (items) => {
    const stats = {}
    GRADE_GROUPS.forEach(group => {
      group.grades.forEach(grade => {
        const gradeItems = items.filter(item => item.grade === grade)
        stats[grade] = {
          total: gradeItems.length,
          male: gradeItems.filter(item => item.gender === '男').length,
          female: gradeItems.filter(item => item.gender === '女').length
        }
      })
    })
    setStatistics(stats)
  }

  // 获取当前选中年级和性别的测试项目
  const getCurrentItems = () => {
    return testItems.filter(
      item => item.grade === selectedGrade && item.gender === selectedGender
    ).sort((a, b) => a.sort_order - b.sort_order)
  }

  // 显示编辑弹窗
  const showEditModal = (item) => {
    setEditingItem(item)
    form.setFieldsValue({
      ...item,
      scoring_criteria: JSON.stringify(item.scoring_criteria, null, 2)
    })
    setIsModalVisible(true)
  }

  // 保存编辑
  const handleSave = async () => {
    try {
      const values = await form.validateFields()
      setLoading(true)
      
      // 解析评分标准JSON
      let scoringCriteria = values.scoring_criteria
      if (typeof scoringCriteria === 'string') {
        scoringCriteria = JSON.parse(scoringCriteria)
      }

      const updatedItem = {
        ...editingItem,
        ...values,
        scoring_criteria: scoringCriteria
      }

      await api.put(`/sports/standards/items/${editingItem.id}`, updatedItem)
      message.success('保存成功')
      setIsModalVisible(false)
      fetchTestItems()
    } catch (error) {
      if (error.name === 'SyntaxError') {
        message.error('评分标准JSON格式错误')
      } else {
        message.error('保存失败')
      }
      console.error(error)
    } finally {
      setLoading(false)
    }
  }

  // 渲染评分标准值
  const renderCriteriaValue = (criteria, unit) => {
    // 身高体重独立项目处理
    
    // 数值范围处理（同时有最小值和最大值）
    if (criteria.min_value !== undefined && criteria.max_value !== undefined) {
      return `${criteria.min_value} - ${criteria.max_value} ${unit}`
    }
    if (criteria.min !== undefined && criteria.max !== undefined) {
      return `${criteria.min} - ${criteria.max} ${unit}`
    }
    
    // 单一数值处理
    if (criteria.min_value !== undefined) {
      return `≥ ${criteria.min_value} ${unit}`
    }
    if (criteria.min !== undefined) {
      return `≥ ${criteria.min} ${unit}`
    }
    if (criteria.max_value !== undefined) {
      return `≤ ${criteria.max_value} ${unit}`
    }
    if (criteria.max !== undefined) {
      return `≤ ${criteria.max} ${unit}`
    }
    if (criteria.exact_value !== undefined) {
      return `${criteria.exact_value} ${unit}`
    }
    
    // BMI特殊处理
    if (criteria.min_bmi !== undefined && criteria.max_bmi !== undefined) {
      return `${criteria.min_bmi} - ${criteria.max_bmi}`
    }
    if (criteria.min_bmi !== undefined) {
      return `≥ ${criteria.min_bmi}`
    }
    if (criteria.max_bmi !== undefined) {
      return `≤ ${criteria.max_bmi}`
    }
    
    // 时间、距离、次数处理
    if (criteria.max_time !== undefined) {
      return `≤ ${criteria.max_time} ${unit}`
    }
    if (criteria.min_distance !== undefined) {
      return `≥ ${criteria.min_distance} ${unit}`
    }
    if (criteria.min_count !== undefined) {
      return `≥ ${criteria.min_count} ${unit}`
    }
    
    // 其他常见字段名支持
    if (criteria.min_score !== undefined) {
      return `≥ ${criteria.min_score} 分`
    }
    if (criteria.max_score !== undefined) {
      return `≤ ${criteria.max_score} 分`
    }
    if (criteria.score !== undefined) {
      return `${criteria.score} 分`
    }
    
    return '-'  
  }

  // 表格列配置
  const columns = [
    {
      title: '排序',
      dataIndex: 'sort_order',
      key: 'sort_order',
      width: 60,
      align: 'center',
      render: (text) => <Tag color="blue">{text}</Tag>
    },
    {
      title: '项目名称',
      dataIndex: 'item_name',
      key: 'item_name',
      width: 120,
      render: (text, record) => (
        <Space>
          <Text strong>{text}</Text>
          {record.item_type === 'required' && (
            <Tag color="red" icon={<CheckCircleOutlined />} style={{ marginLeft: 4 }}>
              必测
            </Tag>
          )}
        </Space>
      )
    },
    {
      title: '项目编码',
      dataIndex: 'item_code',
      key: 'item_code',
      width: 100,
      render: (text) => <Text code style={{ fontSize: '12px' }}>{text}</Text>
    },
    {
      title: '单位',
      dataIndex: 'unit',
      key: 'unit',
      width: 60,
      align: 'center',
      render: (text) => <Tag color="cyan" style={{ fontSize: '12px' }}>{text}</Tag>
    },
    {
      title: '取值范围',
      key: 'range',
      width: 100,
      align: 'center',
      render: (_, record) => {
        // 检查是否有取值范围相关字段
        const { min_value, max_value, min, max } = record
        
        let rangeText = '-' 
        
        // 处理不同的取值范围字段，确保排除null值
        if (min_value != null && max_value != null) {
          rangeText = `${min_value} - ${max_value} ${record.unit}`
        } else if (min != null && max != null) {
          rangeText = `${min} - ${max} ${record.unit}`
        } else if (min_value != null) {
          rangeText = `≥ ${min_value} ${record.unit}`
        } else if (max_value != null) {
          rangeText = `≤ ${max_value} ${record.unit}`
        } else if (min != null) {
          rangeText = `≥ ${min} ${record.unit}`
        } else if (max != null) {
          rangeText = `≤ ${max} ${record.unit}`
        }
        
        return <Text type="secondary" style={{ fontSize: '12px' }}>{rangeText}</Text>
      }
    },
    {
      title: '权重',
      dataIndex: 'weight',
      key: 'weight',
      width: 80,
      align: 'center',
      render: (text) => <Text strong style={{ color: '#1890ff', fontSize: '13px' }}>{text}%</Text>
    },
    {
      title: '评分标准',
      key: 'scoring',
      width: 180,
      render: (_, record) => {
        const criteria = record.scoring_criteria || {}
        
        // 处理不同的数据结构
        let displayCriteria = []
        
        // 检查是否有excellent、good、pass字段
        if (criteria.excellent || criteria.good || criteria.pass) {
          if (criteria.excellent) {
            displayCriteria.push({
              level: 'excellent',
              label: '优秀',
              data: criteria.excellent,
              color: 'gold'
            })
          }
          if (criteria.good) {
            displayCriteria.push({
              level: 'good',
              label: '良好',
              data: criteria.good,
              color: 'green'
            })
          }
          if (criteria.pass) {
            displayCriteria.push({
              level: 'pass',
              label: '及格',
              data: criteria.pass,
              color: 'blue'
            })
          }
        } 
        // 检查是否是数组格式
        else if (Array.isArray(criteria)) {
          displayCriteria = criteria.map((item, index) => ({
            level: `level_${index}`,
            label: item.level || `等级${index + 1}`,
            data: item,
            color: ['gold', 'green', 'blue', 'orange', 'red'][index % 5]
          }))
        } 
        // 检查是否是其他键值对格式
        else if (typeof criteria === 'object') {
          // 获取所有键
          const keys = Object.keys(criteria)
          displayCriteria = keys.map(key => {
            // 根据键名映射等级名称和颜色
            let label = key
            let color = 'blue'
            
            if (key.includes('excellent') || key.includes('优秀')) {
              label = '优秀'
              color = 'gold'
            } else if (key.includes('good') || key.includes('良好')) {
              label = '良好'
              color = 'green'
            } else if (key.includes('pass') || key.includes('及格')) {
              label = '及格'
              color = 'blue'
            } else if (key.includes('fail') || key.includes('不及格')) {
              label = '不及格'
              color = 'red'
            }
            
            return {
              level: key,
              label: label,
              data: criteria[key],
              color: color
            }
          })
        }
        
        return (
          <Space orientation="vertical" size="small" style={{ width: '100%' }}>
            {displayCriteria.length > 0 ? (
              displayCriteria.map(item => (
                <div key={item.level} style={{ fontSize: '11px', lineHeight: '1.4' }}>
                  <Tag color={item.color} style={{ marginRight: 4 }}>{item.label}</Tag>
                  {renderCriteriaValue(item.data, record.unit)}
                </div>
              ))
            ) : (
              <Text type="secondary" style={{ fontSize: '11px' }}>-</Text>
            )}
          </Space>
        )
      }
    },
    {
      title: '测试方法',
      dataIndex: 'test_method',
      key: 'test_method',
      width: 150,
      ellipsis: {
        showTitle: false,
      },
      render: (text) => (
        <Tooltip placement="topLeft" title={text}>
          <Text style={{ fontSize: '12px' }}>{text}</Text>
        </Tooltip>
      )
    },
    {
      title: '操作',
      key: 'action',
      width: 80,
      align: 'center',
      render: (_, record) => (
        <Button 
          type="link" 
          icon={<EditOutlined />} 
          onClick={() => showEditModal(record)}
          size="small"
        >
          编辑
        </Button>
      )
    }
  ]

  // 渲染年级组卡片
  const renderGradeGroupCard = (group) => {
    const gradeStats = group.grades.map(grade => statistics[grade] || { total: 0, male: 0, female: 0 })
    const totalItems = gradeStats.reduce((sum, stat) => sum + stat.total, 0)
    
    return (
      <Card
        key={group.key}
        hoverable
        style={{ 
          marginBottom: 12,
          height: 'auto',
          minHeight: 100,
          boxSizing: 'border-box'
        }}
        bodyStyle={{ 
          padding: '12px',
          boxSizing: 'border-box'
        }}
      >
        <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
          <div style={{ 
            fontSize: '28px', 
            flexShrink: 0,
            width: '40px',
            height: '40px',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            background: `${group.color}15`,
            borderRadius: '6px'
          }}>
            {group.icon}
          </div>
          <div style={{ flex: 1, minWidth: 0 }}>
            <div style={{ 
              color: group.color, 
              fontSize: '14px', 
              fontWeight: 600,
              marginBottom: '4px',
              whiteSpace: 'nowrap',
              overflow: 'hidden',
              textOverflow: 'ellipsis'
            }}>
              {group.label}
            </div>
            <div style={{ 
              fontSize: '12px', 
              color: '#8c8c8c',
              whiteSpace: 'nowrap',
              overflow: 'hidden',
              textOverflow: 'ellipsis'
            }}>
              {group.grades.join('、')}
            </div>
          </div>
          <div style={{ flexShrink: 0, textAlign: 'center' }}>
            <div style={{ 
              color: group.color, 
              fontSize: '20px', 
              fontWeight: 600,
              lineHeight: 1
            }}>
              {totalItems}
            </div>
            <div style={{ fontSize: '11px', color: '#8c8c8c' }}>
              项目
            </div>
          </div>
        </div>
      </Card>
    )
  }

  return (
    <div style={{ 
      padding: '12px', 
      background: '#f0f2f5', 
      height: '100vh',
      display: 'flex',
      flexDirection: 'column',
      margin: 0,
      boxSizing: 'border-box',
      overflow: 'hidden'
    }}>
      {/* 页面头部 */}
      <Card 
        bordered={false}
        style={{ 
          marginBottom: 12,
          flexShrink: 0
        }}
        bodyStyle={{ padding: '12px', boxSizing: 'border-box' }}
      >
        <Row justify="space-between" align="middle" style={{ margin: 0 }}>
          <Col>
            <Space align="center">
              <ExperimentOutlined style={{ fontSize: '20px', color: '#1890ff' }} />
              <div>
                <Title level={4} style={{ margin: 0, fontSize: '16px' }}>
                  国家体质健康标准测试项目配置
                </Title>
                <Text type="secondary" style={{ fontSize: '12px' }}>
                  根据《国家学生体质健康标准（2014年修订）》
                </Text>
              </div>
            </Space>
          </Col>
          <Col>
            <Space>
              <Statistic 
                title="总项目数" 
                value={testItems.length} 
                suffix="项"
                valueStyle={{ color: '#3f8600', fontSize: '16px' }}
                titleStyle={{ fontSize: '11px' }}
              />
            </Space>
          </Col>
        </Row>
      </Card>

      {/* 主内容区域 - 混合布局 */}
      <Row gutter={12} style={{ 
        flex: 1, 
        overflow: 'hidden',
        margin: 0
      }}>
        {/* 左侧年级分组概览 - 响应式设计 */}
        <Col xs={24} md={7} style={{ 
          overflow: 'hidden',
          display: 'flex',
          flexDirection: 'column'
        }}>
          <Card 
            title={
              <Space>
                <TrophyOutlined />
                <span>年级分组概览</span>
              </Space>
            }
            bordered={false}
            style={{ 
              height: '100%',
              display: 'flex',
              flexDirection: 'column',
              overflow: 'hidden'
            }}
            bodyStyle={{ 
              padding: '8px',
              boxSizing: 'border-box',
              overflowY: 'auto',
              flex: 1
            }}
          >
            {GRADE_GROUPS.map(group => renderGradeGroupCard(group))}
          </Card>
        </Col>

        {/* 右侧详细配置 - 响应式设计 */}
        <Col xs={24} md={17} style={{ 
          height: '100%',
          overflow: 'hidden'
        }}>
          <Card 
            title={
              <Space>
                <InfoCircleOutlined />
                <span>测试项目详细配置</span>
              </Space>
            }
            bordered={false}
            style={{ 
              height: '100%',
              overflow: 'hidden'
            }}
            bodyStyle={{ 
              padding: '12px', 
              boxSizing: 'border-box',
              height: '100%',
              overflow: 'hidden'
            }}
          >
            <div style={{ 
              height: '100%',
              display: 'flex',
              flexDirection: 'column'
            }}>
              <Tabs 
                defaultActiveKey="1" 
                size="small"
                style={{ height: '100%' }}
                tabBarStyle={{ marginBottom: 8 }}
              >
                <Tabs.TabPane tab="项目列表" key="1">
                  <div style={{ 
                    height: '100%',
                    display: 'flex',
                    flexDirection: 'column'
                  }}>
                    <Alert
                      message="提示"
                      description="选择年级和性别查看对应的测试项目配置，点击编辑按钮可修改项目参数和评分标准。"
                      type="info"
                      showIcon
                      style={{ marginBottom: 12, padding: '8px 12px', fontSize: '12px' }}
                    />

                    <Row gutter={12} style={{ marginBottom: 12 }}>
                      <Col span={12}>
                        <Select
                          value={selectedGrade}
                          onChange={setSelectedGrade}
                          style={{ width: '100%' }}
                          size="middle"
                          placeholder="选择年级"
                        >
                          {GRADE_GROUPS.map(group => (
                            <Select.OptGroup key={group.key} label={`${group.icon} ${group.label}`}>
                              {group.grades.map(grade => (
                                <Select.Option key={grade} value={grade}>
                                  {grade}
                                  {statistics[grade] && (
                                    <Text type="secondary" style={{ marginLeft: 8, fontSize: '12px' }}>
                                      ({statistics[grade].male + statistics[grade].female}项)
                                    </Text>
                                  )}
                                </Select.Option>
                              ))}
                            </Select.OptGroup>
                          ))}
                        </Select>
                      </Col>
                      <Col span={12}>
                        <Select
                          value={selectedGender}
                          onChange={setSelectedGender}
                          style={{ width: '100%' }}
                          size="middle"
                          placeholder="选择性别"
                        >
                          <Select.Option value="男">
                            👦 男生
                            {statistics[selectedGrade] && (
                              <Text type="secondary" style={{ marginLeft: 8, fontSize: '12px' }}>
                                ({statistics[selectedGrade].male}项)
                              </Text>
                            )}
                          </Select.Option>
                          <Select.Option value="女">
                            👧 女生
                            {statistics[selectedGrade] && (
                              <Text type="secondary" style={{ marginLeft: 8, fontSize: '12px' }}>
                                ({statistics[selectedGrade].female}项)
                              </Text>
                            )}
                          </Select.Option>
                        </Select>
                      </Col>
                    </Row>

                    <Divider style={{ margin: '8px 0' }} />

                    <div style={{ 
                      flex: 1, 
                      overflow: 'auto',
                      minHeight: 0
                    }}>
                      <Table
                        columns={columns}
                        dataSource={getCurrentItems()}
                        rowKey="id"
                        loading={loading}
                        pagination={false}
                        scroll={{ x: 1000, y: 'calc(100vh - 320px)' }}
                        size="small"
                        bordered
                      />
                    </div>
                  </div>
                </Tabs.TabPane>
                <Tabs.TabPane tab="统计分析" key="2">
                  <div style={{ textAlign: 'center', padding: '40px' }}>
                    <Text type="secondary">统计分析功能开发中...</Text>
                  </div>
                </Tabs.TabPane>
                <Tabs.TabPane tab="配置设置" key="3">
                  <div style={{ textAlign: 'center', padding: '40px' }}>
                    <Text type="secondary">配置设置功能开发中...</Text>
                  </div>
                </Tabs.TabPane>
              </Tabs>
            </div>
          </Card>
        </Col>
      </Row>

      {/* 编辑弹窗 */}
      <Modal
        title="编辑测试项目"
        open={isModalVisible}
        onCancel={() => setIsModalVisible(false)}
        footer={null}
        width={800}
      >
        <Form
          form={form}
          layout="vertical"
          initialValues={{}}
        >
          <Form.Item
            name="item_name"
            label="项目名称"
            rules={[{ required: true, message: '请输入项目名称' }]}
          >
            <Input />
          </Form.Item>
          
          <Form.Item
            name="item_code"
            label="项目编码"
            rules={[{ required: true, message: '请输入项目编码' }]}
          >
            <Input disabled />
          </Form.Item>
          
          <Form.Item
            name="item_type"
            label="项目类型"
            rules={[{ required: true, message: '请选择项目类型' }]}
          >
            <Select>
              <Select.Option value="required">必测</Select.Option>
              <Select.Option value="optional">选测</Select.Option>
            </Select>
          </Form.Item>
          
          <Form.Item
            name="unit"
            label="单位"
            rules={[{ required: true, message: '请输入单位' }]}
          >
            <Input />
          </Form.Item>
          
          <Form.Item
            name="weight"
            label="权重 (%)"
            rules={[{ required: true, message: '请输入权重' }]}
          >
            <InputNumber min={0} max={100} style={{ width: '100%' }} />
          </Form.Item>
          
          <div style={{ display: 'flex', gap: '16px', marginBottom: '16px' }}>
            <Form.Item
              name="min_value"
              label="最小值"
              style={{ flex: 1 }}
            >
              <InputNumber style={{ width: '100%' }} placeholder="输入最小值" />
            </Form.Item>
            
            <Form.Item
              name="max_value"
              label="最大值"
              style={{ flex: 1 }}
            >
              <InputNumber style={{ width: '100%' }} placeholder="输入最大值" />
            </Form.Item>
          </div>
          
          <Form.Item
            name="test_method"
            label="测试方法"
          >
            <Input.TextArea rows={4} />
          </Form.Item>
          
          <Form.Item
            name="scoring_criteria"
            label="评分标准 (JSON格式)"
            rules={[{ required: true, message: '请输入评分标准' }]}
          >
            <Input.TextArea rows={10} />
          </Form.Item>
          
          <Form.Item>
            <Space style={{ display: 'flex', justifyContent: 'flex-end' }}>
              <Button onClick={() => setIsModalVisible(false)}>
                取消
              </Button>
              <Button type="primary" onClick={handleSave} loading={loading}>
                保存
              </Button>
            </Space>
          </Form.Item>
        </Form>
      </Modal>
    </div>
  )
}

export default TestItemConfig
