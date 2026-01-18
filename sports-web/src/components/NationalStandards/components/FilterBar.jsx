/**
 * 筛选栏组件
 * 提供版本、年级、性别筛选功能
 */

import { Select, Space, Typography, Button } from 'antd'
import { DownloadOutlined, UploadOutlined, CheckCircleOutlined, ReloadOutlined } from '@ant-design/icons'

const { Text } = Typography
const { Option } = Select

// 年级选项
// 注意：大学阶段按照国家标准分为"大学一二年级"和"大学三四年级"两组
const GRADE_OPTIONS = [
  '小学一年级', '小学二年级', '小学三年级', '小学四年级', '小学五年级', '小学六年级',
  '初中一年级', '初中二年级', '初中三年级',
  '高中一年级', '高中二年级', '高中三年级',
  '大学一二年级', '大学三四年级'
]

const FilterBar = ({ 
  filters, 
  onFiltersChange, 
  activeVersion,
  onExport,
  onImport,
  onValidate,
  onRefresh
}) => {
  const handleGradeChange = (grade) => {
    onFiltersChange({ ...filters, grade })
  }

  const handleGenderChange = (gender) => {
    onFiltersChange({ ...filters, gender })
  }

  return (
    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '16px' }}>
      {/* 左侧筛选器 */}
      <Space size="large" wrap>
        <Space>
          <Text strong>版本：</Text>
          <Text>{activeVersion?.version_name || '加载中...'}</Text>
        </Space>

        <Space>
          <Text strong>年级：</Text>
          <Select
            value={filters.grade}
            onChange={handleGradeChange}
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
            value={filters.gender}
            onChange={handleGenderChange}
            style={{ width: 100 }}
          >
            <Option value="男">男生</Option>
            <Option value="女">女生</Option>
          </Select>
        </Space>

        <Text type="secondary">
          当前显示：{filters.grade} {filters.gender}生
        </Text>
      </Space>

      {/* 右侧操作按钮 */}
      <Space>
        <Button icon={<ReloadOutlined />} onClick={onRefresh}>
          刷新
        </Button>
        <Button icon={<CheckCircleOutlined />} onClick={onValidate}>
          数据验证
        </Button>
        <Button icon={<UploadOutlined />} onClick={onImport}>
          导入
        </Button>
        <Button icon={<DownloadOutlined />} onClick={onExport}>
          导出
        </Button>
      </Space>
    </div>
  )
}

export default FilterBar
