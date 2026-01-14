import React, { useEffect } from 'react'
import { Table, Typography, Spin } from 'antd'
import { useSelector, useDispatch } from 'react-redux'
import { fetchStatisticsTable } from '../../store/physicalTestSlice'

const { Title } = Typography

const StatisticsTable = () => {
  const dispatch = useDispatch()
  const { statistics } = useSelector(state => state.physicalTest)
  const { table: statisticsTable = [], loading: tableLoading, error } = statistics
  
  useEffect(() => {
    dispatch(fetchStatisticsTable())
  }, [dispatch])
  
  // 表格列配置
  const columns = [
    {
      title: '年级',
      dataIndex: 'grade',
      key: 'grade',
      width: 100,
      sorter: (a, b) => a.grade.localeCompare(b.grade),
    },
    {
      title: '总人数',
      dataIndex: 'totalStudents',
      key: 'totalStudents',
      width: 100,
      sorter: (a, b) => a.totalStudents - b.totalStudents,
    },
    {
      title: '参加测试人数',
      dataIndex: 'testedStudents',
      key: 'testedStudents',
      width: 120,
      sorter: (a, b) => a.testedStudents - b.testedStudents,
    },
    {
      title: '免测人数',
      dataIndex: 'exemptStudents',
      key: 'exemptStudents',
      width: 100,
      sorter: (a, b) => a.exemptStudents - b.exemptStudents,
    },
    {
      title: '平均分',
      dataIndex: 'averageScore',
      key: 'averageScore',
      width: 100,
      sorter: (a, b) => a.averageScore - b.averageScore,
    },
    {
      title: '优秀率',
      dataIndex: 'excellentRate',
      key: 'excellentRate',
      width: 100,
      sorter: (a, b) => parseFloat(a.excellentRate) - parseFloat(b.excellentRate),
    },
    {
      title: '良好率',
      dataIndex: 'goodRate',
      key: 'goodRate',
      width: 100,
      sorter: (a, b) => parseFloat(a.goodRate) - parseFloat(b.goodRate),
    },
    {
      title: '及格率',
      dataIndex: 'passRate',
      key: 'passRate',
      width: 100,
      sorter: (a, b) => parseFloat(a.passRate) - parseFloat(b.passRate),
    },
    {
      title: '不及格率',
      dataIndex: 'failRate',
      key: 'failRate',
      width: 100,
      sorter: (a, b) => parseFloat(a.failRate) - parseFloat(b.failRate),
    }
  ]
  
  // 分页配置
  const paginationConfig = {
    current: 1,
    pageSize: 10,
    total: (statisticsTable || []).length,
    showSizeChanger: true,
    pageSizeOptions: ['5', '10', '20', '50'],
    showTotal: (total, range) => `显示 ${range[0]}-${range[1]} 条，共 ${total} 条`
  }
  
  if (error) {
    return (
      <div style={{ textAlign: 'center', padding: '50px', color: '#ff4d4f' }}>
        加载统计表格数据失败: {error}
      </div>
    )
  }
  
  return (
    <div>
      <Title level={4}>详细统计数据</Title>
      <Table
        columns={columns}
        dataSource={statisticsTable || []}
        pagination={paginationConfig}
        loading={tableLoading}
        bordered
        scroll={{ x: 1200 }}
      />
    </div>
  )
}

export default StatisticsTable