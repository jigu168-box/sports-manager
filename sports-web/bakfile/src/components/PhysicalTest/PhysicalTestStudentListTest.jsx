import React, { useEffect } from 'react'
import { useSelector, useDispatch } from 'react-redux'
import { fetchStudents } from '../../store/dataSlice'
import { Card, Table, message, Spin } from 'antd'

const PhysicalTestStudentListTest = () => {
  const dispatch = useDispatch()
  const { students } = useSelector(state => state.data)

  useEffect(() => {
    console.log('测试组件：开始加载学生数据')
    dispatch(fetchStudents())
      .unwrap()
      .then((data) => {
        console.log('测试组件：学生数据加载成功', data)
        message.success(`成功加载 ${data.total || 0} 个学生`)
      })
      .catch((error) => {
        console.error('测试组件：学生数据加载失败', error)
        message.error('加载学生数据失败: ' + error)
      })
  }, [dispatch])

  const columns = [
    {
      title: 'ID',
      dataIndex: 'id',
      key: 'id',
      width: 80,
    },
    {
      title: '学号',
      dataIndex: 'student_no',
      key: 'student_no',
      width: 150,
    },
    {
      title: '姓名',
      dataIndex: 'real_name',
      key: 'real_name',
      width: 100,
    },
    {
      title: '性别',
      dataIndex: 'gender',
      key: 'gender',
      width: 60,
      render: (gender) => gender === 'male' ? '男' : '女'
    },
    {
      title: '年级',
      dataIndex: 'grade',
      key: 'grade',
      width: 80
    },
    {
      title: '班级',
      dataIndex: 'class_name',
      key: 'class_name',
      width: 120
    }
  ]

  if (students.loading) {
    return (
      <Card title="学生数据测试">
        <div style={{ textAlign: 'center', padding: '50px' }}>
          <Spin size="large" />
          <div style={{ marginTop: 16 }}>正在加载学生数据...</div>
        </div>
      </Card>
    )
  }

  if (students.error) {
    return (
      <Card title="学生数据测试">
        <div style={{ textAlign: 'center', padding: '50px', color: 'red' }}>
          <div>加载失败: {students.error}</div>
        </div>
      </Card>
    )
  }

  return (
    <Card title={`学生数据测试 (共 ${students.total || 0} 个学生)`}>
      <Table
        columns={columns}
        dataSource={students.items || []}
        rowKey="id"
        pagination={{
          current: students.page || 1,
          pageSize: 10,
          total: students.total || 0,
          showTotal: (total) => `共 ${total} 条记录`,
        }}
      />
    </Card>
  )
}

export default PhysicalTestStudentListTest
