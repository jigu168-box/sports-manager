/**
 * 编辑标准对话框
 * 用于编辑单个评分标准
 */

import { Modal, Descriptions, Tabs, Alert, Space, message } from 'antd'
import { useState, useEffect } from 'react'
import ScoringTableEditor from './ScoringTableEditor'
import { validateScoringTable } from '../utils/dataValidator'
import { updateStandard } from '../services/nationalStandardsService'

const { TabPane } = Tabs

const EditStandardModal = ({ visible, standard, onClose, onSuccess }) => {
  const [scoringTable, setScoringTable] = useState(null)
  const [validation, setValidation] = useState({ valid: true, errors: [], warnings: [] })
  const [saving, setSaving] = useState(false)

  // 初始化数据
  useEffect(() => {
    if (standard && visible) {
      setScoringTable(standard.scoring_table || {})
    }
  }, [standard, visible])

  // 验证数据
  useEffect(() => {
    if (scoringTable) {
      const result = validateScoringTable(scoringTable)
      setValidation(result)
    }
  }, [scoringTable])

  // 保存
  const handleSave = async () => {
    // 最终验证
    const result = validateScoringTable(scoringTable)
    if (!result.valid) {
      message.error('数据验证失败，请检查错误信息')
      return
    }

    setSaving(true)
    try {
      await updateStandard(standard.id, {
        scoring_table: scoringTable
      })
      
      message.success('保存成功')
      onSuccess?.()
      onClose()
    } catch (error) {
      message.error('保存失败: ' + (error.message || '未知错误'))
    } finally {
      setSaving(false)
    }
  }

  // 取消
  const handleCancel = () => {
    Modal.confirm({
      title: '确定要放弃修改吗？',
      content: '未保存的修改将会丢失',
      okText: '确定',
      cancelText: '取消',
      onOk: () => {
        onClose()
      }
    })
  }

  if (!standard) return null

  return (
    <Modal
      title="编辑评分标准"
      open={visible}
      onCancel={handleCancel}
      onOk={handleSave}
      okText="保存"
      cancelText="取消"
      width={900}
      confirmLoading={saving}
      okButtonProps={{ disabled: !validation.valid }}
    >
      <Space direction="vertical" style={{ width: '100%' }} size="large">
        {/* 基本信息 */}
        <Descriptions bordered size="small" column={2}>
          <Descriptions.Item label="项目代码">{standard.item_code}</Descriptions.Item>
          <Descriptions.Item label="项目名称">{standard.item_name}</Descriptions.Item>
          <Descriptions.Item label="年级">{standard.grade}</Descriptions.Item>
          <Descriptions.Item label="性别">{standard.gender}</Descriptions.Item>
          <Descriptions.Item label="版本">{standard.version_name}</Descriptions.Item>
          <Descriptions.Item label="版本代码">{standard.version_code}</Descriptions.Item>
        </Descriptions>

        {/* 验证结果 */}
        {validation.errors.length > 0 && (
          <Alert
            message="数据验证错误"
            description={
              <ul style={{ margin: 0, paddingLeft: 20 }}>
                {validation.errors.map((error, index) => (
                  <li key={index}>{error}</li>
                ))}
              </ul>
            }
            type="error"
            showIcon
          />
        )}

        {validation.warnings.length > 0 && (
          <Alert
            message="数据验证警告"
            description={
              <ul style={{ margin: 0, paddingLeft: 20 }}>
                {validation.warnings.map((warning, index) => (
                  <li key={index}>{warning}</li>
                ))}
              </ul>
            }
            type="warning"
            showIcon
          />
        )}

        {/* 编辑器和预览 */}
        <Tabs defaultActiveKey="editor">
          <TabPane tab="编辑器" key="editor">
            <ScoringTableEditor
              value={scoringTable}
              onChange={setScoringTable}
            />
          </TabPane>
          
          <TabPane tab="JSON预览" key="json">
            <pre style={{
              background: '#f5f5f5',
              padding: '16px',
              borderRadius: '4px',
              maxHeight: '500px',
              overflow: 'auto'
            }}>
              {JSON.stringify(scoringTable, null, 2)}
            </pre>
          </TabPane>
        </Tabs>
      </Space>
    </Modal>
  )
}

export default EditStandardModal
