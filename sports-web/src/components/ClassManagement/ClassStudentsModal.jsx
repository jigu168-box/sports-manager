import { useState, useEffect } from 'react'
import { Modal, Table, Tag, Space, Button, Input, Select, message, Descriptions, Card, Statistic, Row, Col } from 'antd'
import { SearchOutlined, UserOutlined, ReloadOutlined, ExportOutlined } from '@ant-design/icons'
import { useDispatch } from 'react-redux'
import * as XLSX from 'xlsx'

const { Option } = Select

const ClassStudentsModal = ({ visible, onClose, classInfo }) => {
  const [students, setStudents] = useState([])
  const [loading, setLoading] = useState(false)
  const [searchText, setSearchText] = useState('')
  const [genderFilter, setGenderFilter] = useState('')
  const [filteredStudents, setFilteredStudents] = useState([])
  const dispatch = useDispatch()

  // 辅助函数：解析班级编码为友好格式
  const parseClassCode = (classCode) => {
    if (!classCode) {
      return '未知班级'
    }
    
    // 如果已经是文字格式，直接返回
    if (!/^\d{5}$/.test(classCode)) {
      return classCode
    }
    
    const gradeCode = classCode.substring(0, 2)
    const schoolCode = classCode.substring(2, 4)
    const classNumber = classCode.substring(4, 5)
    
    // 校区映射
    const schoolMap = {
      '01': '主校区',
      '02': '分校区',
      '03': '新校区'
    }
    
    const schoolName = schoolMap[schoolCode] || `校区${schoolCode}`
    return `${schoolName}${classNumber}班`
  }

  // 获取班级学生数据
  const fetchClassStudents = async () => {
    if (!classInfo?.id) return
    
    setLoading(true)
    try {
      const response = await fetch(`/api/academic/classes/${classInfo.id}/students`, {
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('access_token')}`
        }
      })
      
      if (response.ok) {
        const data = await response.json()
        console.log('班级学生数据:', data) // 调试日志
        setStudents(data.students || [])
        setFilteredStudents(data.students || [])
      } else {
        const errorText = await response.text()
        console.error('API错误:', response.status, errorText)
        message.error(`获取班级学生信息失败: ${response.status}`)
      }
    } catch (error) {
      console.error('网络错误:', error)
      message.error('网络错误，请稍后重试')
    } finally {
      setLoading(false)
    }
  }

  // 初始化加载数据
  useEffect(() => {
    if (visible && classInfo?.id) {
      fetchClassStudents()
    }
  }, [visible, classInfo?.id])

  // 搜索和筛选
  useEffect(() => {
    let filtered = students

    // 按姓名搜索
    if (searchText) {
      filtered = filtered.filter(student => 
        student.name?.toLowerCase().includes(searchText.toLowerCase()) ||
        student.student_no?.toLowerCase().includes(searchText.toLowerCase())
      )
    }

    // 按性别筛选
    if (genderFilter) {
      filtered = filtered.filter(student => student.gender === genderFilter)
    }

    setFilteredStudents(filtered)
  }, [students, searchText, genderFilter])

  // 导出班级学生名单
  const handleExportStudents = () => {
    if (filteredStudents.length === 0) {
      message.warning('没有学生数据可导出')
      return
    }

    try {
      const exportData = filteredStudents.map((student, index) => ({
        '序号': index + 1,
        '姓名': student.name || '',
        '学籍号': student.student_no || '',
        '性别': student.gender === 'male' ? '男' : student.gender === 'female' ? '女' : student.gender || '',
        '班级': parseClassCode(classInfo?.className) || '',
        '年级': classInfo?.grade || ''
      }))

      const worksheet = XLSX.utils.json_to_sheet(exportData)
      const workbook = XLSX.utils.book_new()
      XLSX.utils.book_append_sheet(workbook, worksheet, '学生名单')
      
      const fileName = `${classInfo?.grade || ''}${parseClassCode(classInfo?.className) || '班级'}_学生名单.xlsx`
      XLSX.writeFile(workbook, fileName)
      
      message.success('学生名单导出成功')
    } catch (error) {
      message.error('导出失败：' + error.message)
    }
  }

  // 表格列配置
  const columns = [
    {
      title: '序号',
      key: 'index',
      width: 60,
      render: (_, __, index) => index + 1
    },
    {
      title: '姓名',
      dataIndex: 'name',
      key: 'name',
      width: 100,
      render: (text) => <span style={{ fontWeight: 500 }}>{text}</span>
    },
    {
      title: '学籍号',
      dataIndex: 'student_no',
      key: 'student_no',
      width: 180,
      render: (text) => <span style={{ fontFamily: 'monospace', fontSize: '12px' }}>{text}</span>
    },
    {
      title: '性别',
      dataIndex: 'gender',
      key: 'gender',
      width: 80,
      render: (gender) => {
        const genderText = gender === 'male' ? '男' : gender === 'female' ? '女' : gender
        const color = gender === 'male' ? 'blue' : gender === 'female' ? 'pink' : 'default'
        return <Tag color={color}>{genderText}</Tag>
      }
    }
  ]

  // 统计信息
  const maleCount = (students.items || []).filter(s => s.gender === 'male').length
  const femaleCount = (students.items || []).filter(s => s.gender === 'female').length
  const totalCount = students.items?.length || 0

  return (
    <Modal
      title={
        <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
          <UserOutlined />
          <span>{classInfo?.grade} {parseClassCode(classInfo?.className)} - 学生名单</span>
        </div>
      }
      open={visible}
      onCancel={onClose}
      width={800}
      footer={[
        <Button key="export" icon={<ExportOutlined />} onClick={handleExportStudents}>
          导出名单
        </Button>,
        <Button key="close" onClick={onClose}>
          关闭
        </Button>
      ]}
    >
      {/* 班级统计信息 */}
      <Card style={{ marginBottom: 16 }}>
        <Row gutter={16}>
          <Col span={8}>
            <Statistic 
              title="总人数" 
              value={totalCount} 
              prefix={<UserOutlined />}
              styles={{ content: { color: "#1890ff" } }}
            />
          </Col>
          <Col span={8}>
            <Statistic 
              title="男生" 
              value={maleCount} 
              styles={{ content: { color: "#52c41a" } }}
            />
          </Col>
          <Col span={8}>
            <Statistic 
              title="女生" 
              value={femaleCount} 
              styles={{ content: { color: "#eb2f96" } }}
            />
          </Col>
        </Row>
      </Card>

      {/* 搜索和筛选 */}
      <div style={{ marginBottom: 16, display: 'flex', gap: 12, alignItems: 'center' }}>
        <Input
          placeholder="搜索学生姓名或学籍号"
          prefix={<SearchOutlined />}
          value={searchText}
          onChange={(e) => setSearchText(e.target.value)}
          style={{ width: 200 }}
          allowClear
        />
        <Select
          placeholder="筛选性别"
          value={genderFilter}
          onChange={setGenderFilter}
          style={{ width: 120 }}
          allowClear
        >
          <Option value="male">男生</Option>
          <Option value="female">女生</Option>
        </Select>
        <Button 
          icon={<ReloadOutlined />} 
          onClick={fetchClassStudents}
          loading={loading}
        >
          刷新
        </Button>
        <div style={{ marginLeft: 'auto', color: '#8c8c8c' }}>
          显示 {filteredStudents.length} / {totalCount} 名学生
        </div>
      </div>

      {/* 学生列表 */}
      <Table
        columns={columns}
        dataSource={filteredStudents}
        rowKey="id"
        loading={loading}
        pagination={{
          pageSize: 10,
          showSizeChanger: true,
          showQuickJumper: true,
          showTotal: (total) => `共 ${total} 名学生`
        }}
        scroll={{ y: 400 }}
        size="small"
      />
    </Modal>
  )
}

export default ClassStudentsModal