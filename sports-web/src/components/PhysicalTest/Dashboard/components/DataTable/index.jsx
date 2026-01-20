/**
 * 详细数据表格
 * 展示各年级的详细统计数据
 */
import React, { useEffect, useState } from 'react'
import { Card, Table, Tag, Skeleton } from 'antd'
import { TrophyOutlined } from '@ant-design/icons'
import styles from './styles.module.css'

const DataTable = ({ filters, academicYear }) => {
  const [data, setData] = useState([])
  const [loading, setLoading] = useState(false)

  useEffect(() => {
    loadTableData()
  }, [filters, academicYear])

  const loadTableData = async () => {
    setLoading(true)
    try {
      const token = localStorage.getItem('access_token')
      const params = new URLSearchParams()
      if (academicYear) params.append('academic_year', academicYear)

      const response = await fetch(`/api/sports/tests/statistics/table?${params.toString()}`, {
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        }
      })

      if (response.ok) {
        const result = await response.json()
        setData(result.items || [])
      }
    } catch (error) {
      console.error('加载表格数据失败:', error)
    } finally {
      setLoading(false)
    }
  }

  const rainbowColors = [
    'linear-gradient(90deg, #8B5CF6, #6366F1)',
    'linear-gradient(90deg, #3B82F6, #06B6D4)',
    'linear-gradient(90deg, #06B6D4, #14B8A6)',
    'linear-gradient(90deg, #10B981, #84CC16)',
    'linear-gradient(90deg, #F59E0B, #F97316)',
    'linear-gradient(90deg, #EF4444, #EC4899)',
    'linear-gradient(90deg, #EC4899, #A855F7)',
    'linear-gradient(90deg, #8B5CF6, #7C3AED)',
    'linear-gradient(90deg, #F43F5E, #FB7185)',
    'linear-gradient(90deg, #6366F1, #8B5CF6)'
  ]

  const createHeaderTitle = (text, colorIndex) => (
    <div style={{
      position: 'relative',
      width: '100%',
      height: '100%',
      display: 'flex',
      alignItems: 'center',
      justifyContent: 'center',
      padding: '8px 4px'
    }}>
      <span style={{ position: 'relative', zIndex: 1 }}>{text}</span>
      <div style={{
        position: 'absolute',
        top: '2px', // 稍微下移一点点，让圆角更明显
        left: '4px',
        right: '4px', // 左右缩进一点，配合全圆角实现“渐细/胶囊”感
        height: '4px',
        background: rainbowColors[colorIndex],
        borderRadius: '50px', // 极大的圆角实现胶囊形状
        boxShadow: `0 2px 8px ${rainbowColors[colorIndex].split(',')[1].replace(')', ', 0.4)')}`, // 增加霓虹发光感
        transition: 'all 0.3s ease'
      }} />
    </div>
  )

  const columns = [
    {
      title: createHeaderTitle('年级', 0),
      dataIndex: 'grade',
      key: 'grade',
      width: '10%',
      render: (text) => <strong>{text}</strong>
    },
    {
      title: createHeaderTitle('学生总数', 1),
      dataIndex: 'totalStudents',
      key: 'totalStudents',
      width: '10%',
      sorter: (a, b) => a.totalStudents - b.totalStudents,
      render: (value) => <span className={styles.numberCell}>{value}</span>
    },
    {
      title: createHeaderTitle('已测试', 2),
      dataIndex: 'testedStudents',
      key: 'testedStudents',
      width: '10%',
      sorter: (a, b) => a.testedStudents - b.testedStudents,
      render: (value) => <span className={styles.numberCell}>{value}</span>
    },
    {
      title: createHeaderTitle('免测', 3),
      dataIndex: 'exemptStudents',
      key: 'exemptStudents',
      width: '10%',
      sorter: (a, b) => a.exemptStudents - b.exemptStudents,
      render: (value) => <span className={styles.numberCell}>{value}</span>
    },
    {
      title: createHeaderTitle('平均分', 4),
      dataIndex: 'averageScore',
      key: 'averageScore',
      width: '10%',
      sorter: (a, b) => a.averageScore - b.averageScore,
      render: (value) => {
        let color = '#000'
        if (value >= 90) color = '#52c41a'
        else if (value >= 80) color = '#1890ff'
        else if (value >= 60) color = '#faad14'
        else color = '#ff4d4f'

        return (
          <span style={{ color, fontWeight: 'bold' }}>
            {typeof value === 'number' ? value.toFixed(1) : value}
          </span>
        )
      }
    },
    {
      title: createHeaderTitle('优秀率', 5),
      dataIndex: 'excellentRate',
      key: 'excellentRate',
      width: '10%',
      sorter: (a, b) => parseFloat(a.excellentRate) - parseFloat(b.excellentRate),
      render: (value) => (
        <Tag color="success" className={styles.rateTag}>{value}</Tag>
      )
    },
    {
      title: createHeaderTitle('良好率', 6),
      dataIndex: 'goodRate',
      key: 'goodRate',
      width: '10%',
      sorter: (a, b) => parseFloat(a.goodRate) - parseFloat(b.goodRate),
      render: (value) => (
        <Tag color="processing" className={styles.rateTag}>{value}</Tag>
      )
    },
    {
      title: createHeaderTitle('及格率', 7),
      dataIndex: 'passRate',
      key: 'passRate',
      width: '10%',
      sorter: (a, b) => parseFloat(a.passRate) - parseFloat(b.passRate),
      render: (value) => (
        <Tag color="warning" className={styles.rateTag}>{value}</Tag>
      )
    },
    {
      title: createHeaderTitle('不及格率', 8),
      dataIndex: 'failRate',
      key: 'failRate',
      width: '10%',
      sorter: (a, b) => parseFloat(a.failRate) - parseFloat(b.failRate),
      render: (value) => (
        <Tag color="error" className={styles.rateTag}>{value}</Tag>
      )
    },
    {
      title: createHeaderTitle('排名', 9),
      key: 'rank',
      width: '10%',
      render: (_, record) => {
        const icons = ['🥇', '🥈', '🥉']
        const rank = record.rank || 0
        return (
          <span className={styles.rankCell}>
            {rank > 0 && rank <= 3 ? icons[rank - 1] : rank}
          </span>
        )
      }
    }
  ]

  return (
    <div className={styles.tableSection}>
      <Card
        title={
          <span>
            <TrophyOutlined style={{ marginRight: 8 }} />
            年级详细数据
          </span>
        }
        className={styles.tableCard}
        bordered={false}
      >
        {loading && data.length === 0 ? (
          <Skeleton active paragraph={{ rows: 10 }} />
        ) : (
          <Table
            columns={columns}
            dataSource={data}
            loading={loading && data.length > 0}
            rowKey="key"
            pagination={false}
            scroll={{ x: '100%' }}
            className={styles.dataTable}
            size="small"
            locale={{
              triggerDesc: '点击降序',
              triggerAsc: '点击升序',
              cancelSort: '取消排序',
            }}
          />
        )}
      </Card>
    </div>
  )
}

export default DataTable
