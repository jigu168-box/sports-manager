import React, { useState } from 'react'
import { Button, Card, Space, Typography, message, Row, Col } from 'antd'

const { Title, Text } = Typography

/**
 * 简化的配置测试组件
 * 用于测试小学模板功能
 */
const SimpleConfigTest = () => {
  const [config, setConfig] = useState({})

  const elementaryTemplate = {
    basic: { 
      schedulingMode: 'auto',
      competitionDays: 1, 
      dailyStartTime: '09:00', 
      dailyEndTime: '16:00',
      breakDuration: 30,
      bufferTime: 15
    },
    venues: { 
      trackLanes: 6, 
      fieldStations: 4,
      simultaneousEvents: 2,
      venueChangeTime: 20
    },
    grouping: {
      trackEvents: { 
        groupingMethod: 'by_class',
        maxAthletesPerGroup: 6, 
        minAthletesPerGroup: 4,
        preliminaryRounds: false,
        finalRounds: true
      },
      fieldEvents: { 
        groupingMethod: 'by_class',
        maxAthletesPerGroup: 8, 
        minAthletesPerGroup: 6,
        attemptsPerRound: 2,
        finalAttempts: 2
      }
    },
    timing: {
      eventDuration: {
        sprint: 25,
        middle_distance: 35,
        field: 60,
        relay: 40,
        team: 50
      },
      athleteRest: {
        minimumRest: 45,
        maxEventsPerDay: 2,
        restBetweenSimilarEvents: 90,
        warmupTime: 15
      }
    }
  }

  const loadElementaryTemplate = () => {
    try {
      setConfig(elementaryTemplate)
      message.success('小学模板加载成功！')
      console.log('小学模板配置:', elementaryTemplate)
    } catch (error) {
      console.error('加载模板时出错:', error)
      message.error('加载模板失败: ' + error.message)
    }
  }

  const clearConfig = () => {
    setConfig({})
    message.info('配置已清空')
  }

  return (
    <div style={{ padding: '24px', maxWidth: '1200px', margin: '0 auto' }}>
      <Title level={2}>小学模板测试</Title>
      
      <Space direction="vertical" size="large" style={{ width: '100%' }}>
        {/* 控制按钮 */}
        <Card>
          <Space>
            <Button type="primary" onClick={loadElementaryTemplate}>
              加载小学模板
            </Button>
            <Button onClick={clearConfig}>
              清空配置
            </Button>
          </Space>
        </Card>

        {/* 配置显示 */}
        <Card title="当前配置">
          <Row gutter={[16, 16]}>
            <Col span={12}>
              <Text strong>基础设置:</Text>
              <ul>
                <li>编排模式: {config.basic?.schedulingMode || '未设置'}</li>
                <li>比赛天数: {config.basic?.competitionDays || '未设置'}</li>
                <li>开始时间: {config.basic?.dailyStartTime || '未设置'}</li>
                <li>结束时间: {config.basic?.dailyEndTime || '未设置'}</li>
              </ul>
            </Col>
            <Col span={12}>
              <Text strong>场地配置:</Text>
              <ul>
                <li>跑道数量: {config.venues?.trackLanes || '未设置'}</li>
                <li>田赛工位: {config.venues?.fieldStations || '未设置'}</li>
                <li>同时项目数: {config.venues?.simultaneousEvents || '未设置'}</li>
              </ul>
            </Col>
            <Col span={12}>
              <Text strong>径赛分组:</Text>
              <ul>
                <li>分组方式: {config.grouping?.trackEvents?.groupingMethod || '未设置'}</li>
                <li>每组最多: {config.grouping?.trackEvents?.maxAthletesPerGroup || '未设置'}人</li>
                <li>设置预赛: {config.grouping?.trackEvents?.preliminaryRounds ? '是' : '否'}</li>
              </ul>
            </Col>
            <Col span={12}>
              <Text strong>田赛分组:</Text>
              <ul>
                <li>分组方式: {config.grouping?.fieldEvents?.groupingMethod || '未设置'}</li>
                <li>每组最多: {config.grouping?.fieldEvents?.maxAthletesPerGroup || '未设置'}人</li>
                <li>试跳次数: {config.grouping?.fieldEvents?.attemptsPerRound || '未设置'}次</li>
              </ul>
            </Col>
            <Col span={12}>
              <Text strong>项目时长:</Text>
              <ul>
                <li>短跑: {config.timing?.eventDuration?.sprint || '未设置'}分钟</li>
                <li>中长跑: {config.timing?.eventDuration?.middle_distance || '未设置'}分钟</li>
                <li>田赛: {config.timing?.eventDuration?.field || '未设置'}分钟</li>
              </ul>
            </Col>
            <Col span={12}>
              <Text strong>休息规则:</Text>
              <ul>
                <li>最小休息: {config.timing?.athleteRest?.minimumRest || '未设置'}分钟</li>
                <li>每日最多: {config.timing?.athleteRest?.maxEventsPerDay || '未设置'}项</li>
                <li>热身时间: {config.timing?.athleteRest?.warmupTime || '未设置'}分钟</li>
              </ul>
            </Col>
          </Row>
        </Card>

        {/* JSON 显示 */}
        {Object.keys(config).length > 0 && (
          <Card title="完整配置 JSON">
            <pre style={{ 
              backgroundColor: '#f5f5f5', 
              padding: '16px', 
              borderRadius: '4px',
              overflow: 'auto',
              maxHeight: '400px',
              fontSize: '12px'
            }}>
              {JSON.stringify(config, null, 2)}
            </pre>
          </Card>
        )}

        {/* 状态信息 */}
        <Card title="测试状态">
          <Text>
            配置对象键数量: <strong>{Object.keys(config).length}</strong>
          </Text>
          <br />
          <Text>
            配置是否为空: <strong>{Object.keys(config).length === 0 ? '是' : '否'}</strong>
          </Text>
          <br />
          <Text>
            模板加载状态: <strong>{config.basic?.schedulingMode ? '已加载' : '未加载'}</strong>
          </Text>
        </Card>
      </Space>
    </div>
  )
}

export default SimpleConfigTest