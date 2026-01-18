/**
 * 标准列表组件
 * 显示评分标准列表，支持展开/收起
 */

import { Table, Button, Tag, Space } from 'antd'
import { EditOutlined, DownOutlined, RightOutlined } from '@ant-design/icons'
import { useState } from 'react'
import StandardItem from './StandardItem'
import EditStandardModal from './EditStandardModal'

const StandardsList = ({ standards, onRefresh }) => {
  const [expandedRowKeys, setExpandedRowKeys] = useState([])
  const [editingStandard, setEditingStandard] = useState(null)
  const [modalVisible, setModalVisible] = useState(false)

  // 处理展开/收起
  const handleExpand = (expanded, record) => {
    if (expanded) {
      setExpandedRowKeys([...expandedRowKeys, record.id])
    } else {
      setExpandedRowKeys(expandedRowKeys.filter(key => key !== record.id))
    }
  }

  // 编辑按钮点击
  const handleEdit = (record) => {
    setEditingStandard(record)
    setModalVisible(true)
  }

  // 关闭编辑对话框
  const handleCloseModal = () => {
    setModalVisible(false)
    setEditingStandard(null)
  }

  // 保存成功
  const handleSaveSuccess = () => {
    onRefresh?.()
  }

  const columns = [
    {
      title: '项目代码',
      dataIndex: 'item_code',
      width: 120,
      render: (text) => <Tag color="blue">{text}</Tag>
    },
    {
      title: '项目名称',
      dataIndex: 'item_name',
      width: 150,
      render: (text) => <strong>{text}</strong>
    },
    {
      title: '年级',
      dataIndex: 'grade',
      width: 120
    },
    {
      title: '性别',
      dataIndex: 'gender',
      width: 80,
      align: 'center',
      render: (text) => (
        <Tag color={text === '男' ? 'blue' : 'pink'}>{text}</Tag>
      )
    },
    {
      title: '评分档次',
      key: 'scoring_count',
      width: 100,
      align: 'center',
      render: (_, record) => {
        const count = record.scoring_table ? Object.keys(record.scoring_table).length : 0
        return `${count} 个档次`
      }
    },
    {
      title: '更新时间',
      dataIndex: 'updated_at',
      width: 180,
      render: (text) => text ? new Date(text).toLocaleString('zh-CN') : '-'
    },
    {
      title: '操作',
      key: 'action',
      width: 100,
      align: 'center',
      render: (_, record) => (
        <Button
          type="link"
          icon={<EditOutlined />}
          onClick={() => handleEdit(record)}
        >
          编辑
        </Button>
      )
    }
  ]

  // 展开行渲染
  const expandedRowRender = (record) => {
    return <StandardItem standard={record} />
  }

  return (
    <>
      <Table
        columns={columns}
        dataSource={standards}
        rowKey="id"
        pagination={{
          pageSize: 10,
          showSizeChanger: true,
          showQuickJumper: true,
          showTotal: (total) => `共 ${total} 条`,
          pageSizeOptions: ['10', '20', '50', '100']
        }}
        bordered
        size="middle"
        scroll={{ 
          y: 'calc(100vh - 480px)',  // 动态计算高度，留出顶部和底部空间
          x: 'max-content'            // 水平滚动
        }}
        expandable={{
          expandedRowRender,
          expandedRowKeys,
          onExpand: handleExpand,
          expandIcon: ({ expanded, onExpand, record }) => (
            expanded ? (
              <DownOutlined onClick={e => onExpand(record, e)} style={{ cursor: 'pointer' }} />
            ) : (
              <RightOutlined onClick={e => onExpand(record, e)} style={{ cursor: 'pointer' }} />
            )
          )
        }}
      />

      {/* 编辑对话框 */}
      <EditStandardModal
        visible={modalVisible}
        standard={editingStandard}
        onClose={handleCloseModal}
        onSuccess={handleSaveSuccess}
      />
    </>
  )
}

export default StandardsList
