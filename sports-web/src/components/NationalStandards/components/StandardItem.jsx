/**
 * 单个标准项组件
 * 展示评分表的详细内容
 */

import { Descriptions, Tag, Progress } from 'antd'
import { TrophyOutlined, CheckCircleOutlined, WarningOutlined } from '@ant-design/icons'

const StandardItem = ({ standard }) => {
  // 格式化评分表为可读格式
  const formatScoringTable = (scoringTable) => {
    if (!scoringTable) return []
    
    return Object.entries(scoringTable)
      .map(([score, condition]) => ({
        score: Number(score),
        condition
      }))
      .sort((a, b) => b.score - a.score) // 按分数降序排列
  }

  const scoringEntries = formatScoringTable(standard.scoring_table)

  // 获取分数对应的颜色和图标
  const getScoreStyle = (score) => {
    if (score >= 90) return { color: 'success', icon: <TrophyOutlined /> }
    if (score >= 80) return { color: 'processing', icon: <CheckCircleOutlined /> }
    if (score >= 60) return { color: 'warning', icon: <WarningOutlined /> }
    return { color: 'error', icon: null }
  }

  return (
    <div style={{ 
      padding: '16px', 
      background: '#fafafa', 
      borderRadius: '4px',
      maxHeight: '600px',
      overflowY: 'auto'
    }}>
      <Descriptions title="评分标准详情" bordered size="small" column={2}>
        <Descriptions.Item label="项目代码" span={1}>
          <Tag color="blue">{standard.item_code}</Tag>
        </Descriptions.Item>
        <Descriptions.Item label="项目名称" span={1}>
          <strong>{standard.item_name}</strong>
        </Descriptions.Item>
        <Descriptions.Item label="年级" span={1}>
          {standard.grade}
        </Descriptions.Item>
        <Descriptions.Item label="性别" span={1}>
          <Tag color={standard.gender === '男' ? 'blue' : 'pink'}>
            {standard.gender}
          </Tag>
        </Descriptions.Item>
        
        <Descriptions.Item label="评分档次" span={2}>
          <div style={{ 
            display: 'grid', 
            gridTemplateColumns: 'repeat(auto-fill, minmax(180px, 1fr))',  // 减小最小宽度，显示更多列
            gap: '8px',  // 减小间距
            marginTop: '8px',
            maxHeight: '400px',
            overflowY: 'auto',
            padding: '4px'
          }}>
            {scoringEntries.map(entry => {
              const style = getScoreStyle(entry.score)
              return (
                <div 
                  key={entry.score} 
                  style={{ 
                    display: 'flex', 
                    alignItems: 'center', 
                    gap: '8px',  // 减小间距
                    padding: '6px 10px',  // 减小内边距
                    background: '#fff',
                    borderRadius: '4px',
                    border: '1px solid #f0f0f0'
                  }}
                >
                  <div style={{ minWidth: '60px' }}>  {/* 减小进度圈容器宽度 */}
                    <Progress
                      type="circle"
                      percent={entry.score}
                      width={45}  // 减小进度圈尺寸
                      format={() => `${entry.score}分`}
                      status={style.color}
                      strokeWidth={8}  // 调整线条粗细
                    />
                  </div>
                  <div style={{ flex: 1, minWidth: 0 }}>  {/* 添加minWidth: 0 防止文字溢出 */}
                    <div style={{ fontSize: '11px', color: '#999', marginBottom: '2px' }}>
                      {entry.score >= 90 ? '优秀' : 
                       entry.score >= 80 ? '良好' : 
                       entry.score >= 60 ? '及格' : '不及格'}
                    </div>
                    <div style={{ 
                      fontSize: '13px', 
                      color: '#333',
                      wordBreak: 'break-all',  // 允许长文本换行
                      lineHeight: '1.4'
                    }}>
                      {entry.condition}
                    </div>
                  </div>
                </div>
              )
            })}
          </div>
        </Descriptions.Item>
        
        {standard.created_at && (
          <Descriptions.Item label="创建时间" span={1}>
            {new Date(standard.created_at).toLocaleString('zh-CN')}
          </Descriptions.Item>
        )}
        
        {standard.updated_at && (
          <Descriptions.Item label="更新时间" span={1}>
            {new Date(standard.updated_at).toLocaleString('zh-CN')}
          </Descriptions.Item>
        )}
      </Descriptions>
    </div>
  )
}

export default StandardItem
