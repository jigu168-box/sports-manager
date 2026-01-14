import { useState } from 'react'
import { Button, Modal, Card, Typography, message, Space, Radio } from 'antd'
import { DownloadOutlined, FileExcelOutlined } from '@ant-design/icons'
import * as XLSX from 'xlsx'

const { Title, Text } = Typography

const ClassExport = ({ classes }) => {
  const [isModalVisible, setIsModalVisible] = useState(false)
  const [exportType, setExportType] = useState('all')
  const [exporting, setExporting] = useState(false)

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

  // 显示导出弹窗
  const showModal = () => {
    setIsModalVisible(true)
  }

  // 关闭弹窗
  const handleCancel = () => {
    setIsModalVisible(false)
    setExportType('all')
  }

  // 执行导出
  const handleExport = async () => {
    if (!classes || (classes.items?.length || 0) === 0) {
      message.warning('没有班级数据可导出')
      return
    }

    setExporting(true)
    
    try {
      let exportData = []
      let filename = '班级数据'

      if (exportType === 'all') {
        // 导出所有班级
        exportData = (classes.items || []).map((classItem, index) => ({
          '序号': index + 1,
          '年级': classItem.grade || '',
          '班级名称': parseClassCode(classItem.className) || '',
          '班级编码': classItem.className || '',
          '班主任': classItem.coach || '',
          '体育老师': classItem.physicalTeacher || '',
          '最大学生数': classItem.maxStudentCount || 60,
          '当前学生数': classItem.currentStudentCount || 0,
          '状态': classItem.status === 'active' ? '正常' : '停用',
          '创建时间': classItem.createdAt || ''
        }))
        filename = '全部班级数据'
      } else if (exportType === 'active') {
        // 只导出正常状态的班级
        const activeClasses = (classes.items || []).filter(cls => cls.status === 'active')
        exportData = activeClasses.map((classItem, index) => ({
          '序号': index + 1,
          '年级': classItem.grade || '',
          '班级名称': parseClassCode(classItem.className) || '',
          '班级编码': classItem.className || '',
          '班主任': classItem.coach || '',
          '体育老师': classItem.physicalTeacher || '',
          '最大学生数': classItem.maxStudentCount || 60,
          '当前学生数': classItem.currentStudentCount || 0,
          '创建时间': classItem.createdAt || ''
        }))
        filename = '正常班级数据'
      } else if (exportType === 'template') {
        // 导出模板
        exportData = [
          {
            '年级': '一年级',
            '班级名称': '主校区1班',
            '班级编码': '11011',
            '班主任': '张老师',
            '体育老师': '李老师',
            '最大学生数': 60,
            '状态': '正常'
          },
          {
            '年级': '二年级',
            '班级名称': '分校区1班',
            '班级编码': '12021',
            '班主任': '王老师',
            '体育老师': '赵老师',
            '最大学生数': 50,
            '状态': '正常'
          }
        ]
        filename = '班级数据导入模板'
      }

      // 创建Excel文件
      const worksheet = XLSX.utils.json_to_sheet(exportData)
      const workbook = XLSX.utils.book_new()
      XLSX.utils.book_append_sheet(workbook, worksheet, '班级数据')
      
      // 下载文件
      XLSX.writeFile(workbook, `${filename}.xlsx`)
      
      message.success('班级数据导出成功')
      setIsModalVisible(false)
      
    } catch (error) {
      message.error('导出失败：' + error.message)
    } finally {
      setExporting(false)
    }
  }

  return (
    <>
      <Button 
        icon={<DownloadOutlined />} 
        onClick={showModal}
      >
        导出数据
      </Button>

      <Modal
        title={
          <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
            <FileExcelOutlined />
            <span>导出班级数据</span>
          </div>
        }
        open={isModalVisible}
        onCancel={handleCancel}
        footer={[
          <Button key="cancel" onClick={handleCancel}>
            取消
          </Button>,
          <Button 
            key="export" 
            type="primary" 
            icon={<DownloadOutlined />}
            loading={exporting}
            onClick={handleExport}
          >
            {exporting ? '导出中...' : '开始导出'}
          </Button>
        ]}
        width={500}
      >
        <Card variant="borderless">
          <Title level={5}>选择导出类型</Title>
          <Text type="secondary">请选择要导出的班级数据类型</Text>
          
          <div style={{ marginTop: 20 }}>
            <Radio.Group 
              value={exportType} 
              onChange={(e) => setExportType(e.target.value)}
            >
              <Space direction="vertical">
                <Radio value="all">
                  <div>
                    <div style={{ fontWeight: 500 }}>导出全部班级</div>
                    <div style={{ fontSize: '12px', color: '#8c8c8c' }}>
                      包含所有班级的完整信息（共 {classes?.length || 0} 个班级）
                    </div>
                  </div>
                </Radio>
                <Radio value="active">
                  <div>
                    <div style={{ fontWeight: 500 }}>仅导出正常班级</div>
                    <div style={{ fontSize: '12px', color: '#8c8c8c' }}>
                      只导出状态为"正常"的班级数据
                    </div>
                  </div>
                </Radio>
                <Radio value="template">
                  <div>
                    <div style={{ fontWeight: 500 }}>下载导入模板</div>
                    <div style={{ fontSize: '12px', color: '#8c8c8c' }}>
                      下载班级数据的标准模板文件
                    </div>
                  </div>
                </Radio>
              </Space>
            </Radio.Group>
          </div>

          <div style={{ 
            marginTop: 20, 
            padding: 12, 
            backgroundColor: '#f0f9ff', 
            borderRadius: 4,
            border: '1px solid #bae7ff'
          }}>
            <Text style={{ fontSize: '12px', color: '#1890ff' }}>
              💡 提示：导出的Excel文件包含班级的详细信息，可用于数据备份或进一步分析。
            </Text>
          </div>
        </Card>
      </Modal>
    </>
  )
}

export default ClassExport