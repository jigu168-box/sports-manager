/**
 * 评分表编辑器组件
 * 用于编辑评分表的分数档次和条件
 */

import { Table, Input, Button, Space, Popconfirm, Tag, Tooltip } from 'antd'
import { PlusOutlined, DeleteOutlined, InfoCircleOutlined } from '@ant-design/icons'
import { useState, useEffect } from 'react'
import { validateEntry, suggestNextScore } from '../utils/dataValidator'
import { formatScoringTable, entriesToObject } from '../utils/scoringTableParser'

const ScoringTableEditor = ({ value, onChange }) => {
  const [entries, setEntries] = useState([])
  const [errors, setErrors] = useState({})

  // 初始化数据
  useEffect(() => {
    if (value) {
      const formatted = formatScoringTable(value)
      setEntries(formatted)
    }
  }, [value])

  // 更新父组件
  const notifyChange = (newEntries) => {
    const obj = entriesToObject(newEntries)
    onChange?.(obj)
  }

  // 修改分数
  const handleScoreChange = (index, newScore) => {
    const newEntries = [...entries]
    newEntries[index] = {
      ...newEntries[index],
      score: Number(newScore)
    }
    
    // 重新排序
    newEntries.sort((a, b) => b.score - a.score)
    
    setEntries(newEntries)
    notifyChange(newEntries)
    
    // 验证
    validateEntryAt(index, newEntries)
  }

  // 修改条件
  const handleConditionChange = (index, newCondition) => {
    const newEntries = [...entries]
    newEntries[index] = {
      ...newEntries[index],
      condition: newCondition
    }
    
    setEntries(newEntries)
    notifyChange(newEntries)
    
    // 验证
    validateEntryAt(index, newEntries)
  }

  // 验证单个条目
  const validateEntryAt = (index, entriesList = entries) => {
    const entry = entriesList[index]
    const result = validateEntry(entry.score, entry.condition)
    
    setErrors(prev => ({
      ...prev,
      [index]: result.valid ? null : result.error
    }))
  }

  // 添加新档次
  const handleAdd = () => {
    const currentObj = entriesToObject(entries)
    const suggestedScore = suggestNextScore(currentObj)
    
    const newEntry = {
      score: suggestedScore,
      condition: '',
      parsed: []
    }
    
    const newEntries = [...entries, newEntry]
    newEntries.sort((a, b) => b.score - a.score)
    
    setEntries(newEntries)
    notifyChange(newEntries)
  }

  // 删除档次
  const handleDelete = (index) => {
    const newEntries = entries.filter((_, i) => i !== index)
    setEntries(newEntries)
    notifyChange(newEntries)
    
    // 清除该条目的错误
    setErrors(prev => {
      const newErrors = { ...prev }
      delete newErrors[index]
      return newErrors
    })
  }

  const columns = [
    {
      title: '分数',
      dataIndex: 'score',
      width: 100,
      render: (score, record, index) => (
        <Input
          type="number"
          value={score}
          onChange={(e) => handleScoreChange(index, e.target.value)}
          min={0}
          max={100}
          style={{ width: '80px' }}
        />
      )
    },
    {
      title: () => (
        <Space>
          条件
          <Tooltip title={
            <div>
              <div>支持格式：</div>
              <div>• 数值范围：13.5~18.1</div>
              <div>• 小于等于：≤13.4</div>
              <div>• 大于等于：≥20.4</div>
              <div>• 时间格式：3'40'' 或 3'40"</div>
              <div>• 时间范围：3'40''~4'20''</div>
              <div>• 多条件：≤13.4;18.2~20.3</div>
            </div>
          }>
            <InfoCircleOutlined style={{ color: '#1890ff' }} />
          </Tooltip>
        </Space>
      ),
      dataIndex: 'condition',
      render: (condition, record, index) => (
        <Space direction="vertical" style={{ width: '100%' }}>
          <Input
            value={condition}
            onChange={(e) => handleConditionChange(index, e.target.value)}
            placeholder="例如: 13.5~18.1 或 ≤13.4 或 3'40''"
            status={errors[index] ? 'error' : ''}
          />
          {errors[index] && (
            <Tag color="error">{errors[index]}</Tag>
          )}
        </Space>
      )
    },
    {
      title: '操作',
      width: 80,
      align: 'center',
      render: (_, record, index) => (
        <Popconfirm
          title="确定删除这个分数档次吗？"
          onConfirm={() => handleDelete(index)}
          okText="确定"
          cancelText="取消"
        >
          <Button
            type="text"
            danger
            icon={<DeleteOutlined />}
            size="small"
          />
        </Popconfirm>
      )
    }
  ]

  return (
    <Space direction="vertical" style={{ width: '100%' }}>
      <Button
        type="dashed"
        icon={<PlusOutlined />}
        onClick={handleAdd}
        block
      >
        添加分数档次
      </Button>
      
      <Table
        columns={columns}
        dataSource={entries}
        rowKey={(record, index) => index}
        pagination={false}
        size="small"
        bordered
        scroll={{ y: 400 }}
      />
      
      <div style={{ color: '#666', fontSize: '12px' }}>
        <div>提示：</div>
        <div>• 分数会自动按降序排列</div>
        <div>• 条件格式示例：</div>
        <div style={{ marginLeft: '16px' }}>
          - 数值范围：13.5~18.1<br/>
          - 小于等于：≤13.4<br/>
          - 大于等于：≥20.4<br/>
          - 时间格式：3'40'' 或 3'40"（跑步等时间类项目）<br/>
          - 时间范围：3'40''~4'20''
        </div>
        <div>• 多条件用分号分隔：≤13.4;18.2~20.3</div>
      </div>
    </Space>
  )
}

export default ScoringTableEditor
