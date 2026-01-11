import { Button, Space } from 'antd'
import { UploadOutlined, DownloadOutlined } from '@ant-design/icons'

const SimpleImportExport = ({ onImportComplete }) => {
  const handleImport = () => {
    // 简单的导入功能
    console.log('导入功能暂未实现')
  }

  const handleExport = () => {
    // 简单的导出功能
    if (onImportComplete) {
      onImportComplete(null, 'export-students')
    }
  }

  return (
    <Space>
      <Button icon={<UploadOutlined />} onClick={handleImport}>
        导入学生
      </Button>
      <Button icon={<DownloadOutlined />} onClick={handleExport}>
        导出学生
      </Button>
    </Space>
  )
}

export default SimpleImportExport