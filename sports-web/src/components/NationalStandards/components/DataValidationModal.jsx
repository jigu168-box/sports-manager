/**
 * 数据验证工具组件
 * 用于验证所有评分标准的完整性和正确性
 */

import { Modal, Tabs, Table, Alert, Space, Button, Tag, Collapse, message } from 'antd'
import { CheckCircleOutlined, WarningOutlined, CloseCircleOutlined, ReloadOutlined } from '@ant-design/icons'
import { useState, useEffect } from 'react'
import { validateScoringTable, checkCompleteness } from '../utils/dataValidator'

const { TabPane } = Tabs
const { Panel } = Collapse

const DataValidationModal = ({ visible, onClose, standards }) => {
  const [validating, setValidating] = useState(false)
  const [validationReport, setValidationReport] = useState(null)

  // 执行验证
  const performValidation = () => {
    setValidating(true)

    try {
      const report = {
        total: standards.length,
        valid: 0,
        hasErrors: 0,
        hasWarnings: 0,
        byGrade: {},
        items: []
      }

      // 按年级分组
      const gradeGroups = {}
      standards.forEach(item => {
        if (!gradeGroups[item.grade]) {
          gradeGroups[item.grade] = []
        }
        gradeGroups[item.grade].push(item)
      })

      // 验证每个项目
      standards.forEach(item => {
        const validation = validateScoringTable(item.scoring_table)
        const completeness = checkCompleteness(item.scoring_table)

        const result = {
          ...item,
          validation,
          completeness,
          status: validation.valid ? 'valid' : 'error'
        }

        if (validation.valid) {
          report.valid++
        } else {
          report.hasErrors++
        }

        if (validation.warnings.length > 0) {
          report.hasWarnings++
        }

        report.items.push(result)

        // 按年级统计
        if (!report.byGrade[item.grade]) {
          report.byGrade[item.grade] = {
            total: 0,
            valid: 0,
            hasErrors: 0,
            hasWarnings: 0
          }
        }
        report.byGrade[item.grade].total++
        if (validation.valid) {
          report.byGrade[item.grade].valid++
        } else {
          report.byGrade[item.grade].hasErrors++
        }
        if (validation.warnings.length > 0) {
          report.byGrade[item.grade].hasWarnings++
        }
      })

      setValidationReport(report)
      message.success('验证完成')
    } catch (error) {
      console.error('验证失败:', error)
      message.error('验证失败: ' + error.message)
    } finally {
      setValidating(false)
    }
  }

  // 打开时自动验证
  useEffect(() => {
    if (visible && standards && standards.length > 0) {
      performValidation()
    }
  }, [visible, standards])

  // 概览统计
  const renderSummary = () => {
    if (!validationReport) return null

    const { total, valid, hasErrors, hasWarnings } = validationReport

    return (
      <Space direction="vertical" style={{ width: '100%' }} size="large">
        <div style={{ display: 'flex', gap: '16px' }}>
          <div style={{ flex: 1, padding: '16px', background: '#f0f2f5', borderRadius: '8px' }}>
            <div style={{ fontSize: '24px', fontWeight: 'bold', color: '#1890ff' }}>{total}</div>
            <div>总项目数</div>
          </div>
          <div style={{ flex: 1, padding: '16px', background: '#f6ffed', borderRadius: '8px' }}>
            <div style={{ fontSize: '24px', fontWeight: 'bold', color: '#52c41a' }}>{valid}</div>
            <div>有效项目</div>
          </div>
          <div style={{ flex: 1, padding: '16px', background: '#fff1f0', borderRadius: '8px' }}>
            <div style={{ fontSize: '24px', fontWeight: 'bold', color: '#ff4d4f' }}>{hasErrors}</div>
            <div>错误项目</div>
          </div>
          <div style={{ flex: 1, padding: '16px', background: '#fffbe6', borderRadius: '8px' }}>
            <div style={{ fontSize: '24px', fontWeight: 'bold', color: '#faad14' }}>{hasWarnings}</div>
            <div>警告项目</div>
          </div>
        </div>

        {hasErrors === 0 && hasWarnings === 0 ? (
          <Alert
            message="验证通过"
            description="所有评分标准数据完整且格式正确"
            type="success"
            showIcon
            icon={<CheckCircleOutlined />}
          />
        ) : (
          <Alert
            message={hasErrors > 0 ? '发现错误' : '发现警告'}
            description={
              hasErrors > 0
                ? `有 ${hasErrors} 个项目存在错误，需要修复`
                : `有 ${hasWarnings} 个项目存在警告，建议检查`
            }
            type={hasErrors > 0 ? 'error' : 'warning'}
            showIcon
            icon={hasErrors > 0 ? <CloseCircleOutlined /> : <WarningOutlined />}
          />
        )}
      </Space>
    )
  }

  // 按年级统计
  const renderByGrade = () => {
    if (!validationReport) return null

    const data = Object.entries(validationReport.byGrade).map(([grade, stats]) => ({
      grade,
      ...stats
    }))

    const columns = [
      {
        title: '年级',
        dataIndex: 'grade',
        width: 150
      },
      {
        title: '总数',
        dataIndex: 'total',
        width: 80,
        align: 'center'
      },
      {
        title: '有效',
        dataIndex: 'valid',
        width: 80,
        align: 'center',
        render: (val) => <span style={{ color: '#52c41a' }}>{val}</span>
      },
      {
        title: '错误',
        dataIndex: 'hasErrors',
        width: 80,
        align: 'center',
        render: (val) => val > 0 ? <span style={{ color: '#ff4d4f' }}>{val}</span> : val
      },
      {
        title: '警告',
        dataIndex: 'hasWarnings',
        width: 80,
        align: 'center',
        render: (val) => val > 0 ? <span style={{ color: '#faad14' }}>{val}</span> : val
      },
      {
        title: '完成率',
        key: 'rate',
        width: 100,
        align: 'center',
        render: (_, record) => {
          const rate = ((record.valid / record.total) * 100).toFixed(1)
          return `${rate}%`
        }
      }
    ]

    return <Table columns={columns} dataSource={data} rowKey="grade" pagination={false} />
  }

  // 错误项目列表
  const renderErrorItems = () => {
    if (!validationReport) return null

    const errorItems = validationReport.items.filter(item => !item.validation.valid)

    if (errorItems.length === 0) {
      return <Alert message="没有错误项目" type="success" showIcon />
    }

    return (
      <Collapse>
        {errorItems.map((item, index) => (
          <Panel
            header={
              <Space>
                <Tag color="red">错误</Tag>
                <span>{item.item_name}</span>
                <span style={{ color: '#999' }}>({item.grade} - {item.gender})</span>
              </Space>
            }
            key={index}
          >
            <Space direction="vertical" style={{ width: '100%' }}>
              <div>
                <strong>项目代码：</strong>{item.item_code}
              </div>
              <div>
                <strong>错误信息：</strong>
                <ul style={{ margin: '8px 0', paddingLeft: '20px', color: '#ff4d4f' }}>
                  {item.validation.errors.map((error, i) => (
                    <li key={i}>{error}</li>
                  ))}
                </ul>
              </div>
              {item.validation.warnings.length > 0 && (
                <div>
                  <strong>警告信息：</strong>
                  <ul style={{ margin: '8px 0', paddingLeft: '20px', color: '#faad14' }}>
                    {item.validation.warnings.map((warning, i) => (
                      <li key={i}>{warning}</li>
                    ))}
                  </ul>
                </div>
              )}
              <div>
                <strong>修复建议：</strong>
                <div style={{ marginTop: '8px', padding: '8px', background: '#f5f5f5', borderRadius: '4px' }}>
                  请点击列表中的"编辑"按钮修改该项目的评分标准
                </div>
              </div>
            </Space>
          </Panel>
        ))}
      </Collapse>
    )
  }

  // 警告项目列表
  const renderWarningItems = () => {
    if (!validationReport) return null

    const warningItems = validationReport.items.filter(
      item => item.validation.valid && item.validation.warnings.length > 0
    )

    if (warningItems.length === 0) {
      return <Alert message="没有警告项目" type="success" showIcon />
    }

    return (
      <Collapse>
        {warningItems.map((item, index) => (
          <Panel
            header={
              <Space>
                <Tag color="orange">警告</Tag>
                <span>{item.item_name}</span>
                <span style={{ color: '#999' }}>({item.grade} - {item.gender})</span>
              </Space>
            }
            key={index}
          >
            <Space direction="vertical" style={{ width: '100%' }}>
              <div>
                <strong>项目代码：</strong>{item.item_code}
              </div>
              <div>
                <strong>警告信息：</strong>
                <ul style={{ margin: '8px 0', paddingLeft: '20px', color: '#faad14' }}>
                  {item.validation.warnings.map((warning, i) => (
                    <li key={i}>{warning}</li>
                  ))}
                </ul>
              </div>
              {!item.completeness.complete && (
                <div>
                  <strong>缺失的分数档次：</strong>
                  <div style={{ marginTop: '8px' }}>
                    {item.completeness.missing.map(score => (
                      <Tag key={score}>{score}分</Tag>
                    ))}
                  </div>
                </div>
              )}
            </Space>
          </Panel>
        ))}
      </Collapse>
    )
  }

  return (
    <Modal
      title="数据验证工具"
      open={visible}
      onCancel={onClose}
      footer={[
        <Button key="refresh" icon={<ReloadOutlined />} onClick={performValidation} loading={validating}>
          重新验证
        </Button>,
        <Button key="close" type="primary" onClick={onClose}>
          关闭
        </Button>
      ]}
      width={1000}
    >
      {validating ? (
        <div style={{ textAlign: 'center', padding: '40px' }}>
          <ReloadOutlined spin style={{ fontSize: '48px', color: '#1890ff' }} />
          <div style={{ marginTop: '16px' }}>正在验证数据...</div>
        </div>
      ) : (
        <Tabs defaultActiveKey="summary">
          <TabPane tab="概览" key="summary">
            {renderSummary()}
          </TabPane>
          <TabPane tab="按年级统计" key="byGrade">
            {renderByGrade()}
          </TabPane>
          <TabPane tab={`错误项目 (${validationReport?.hasErrors || 0})`} key="errors">
            {renderErrorItems()}
          </TabPane>
          <TabPane tab={`警告项目 (${validationReport?.hasWarnings || 0})`} key="warnings">
            {renderWarningItems()}
          </TabPane>
        </Tabs>
      )}
    </Modal>
  )
}

export default DataValidationModal
