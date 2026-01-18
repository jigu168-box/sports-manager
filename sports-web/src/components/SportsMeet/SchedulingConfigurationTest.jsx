import React, { useState } from 'react'
import { Button, Card, Space, Typography, message } from 'antd'
import SchedulingConfiguration from './SchedulingConfiguration'

const { Title, Text } = Typography

/**
 * 赛程编排配置系统测试组件
 * 用于测试配置组件的功能和集成
 */
const SchedulingConfigurationTest = () => {
  const [config, setConfig] = useState({})
  const [showConfig, setShowConfig] = useState(false)

  const handleConfigChange = (newConfig) => {
    setConfig(newConfig)
    message.success('配置已更新')
    console.log('新配置:', newConfig)
  }

  const testConfigs = {
    elementary: {
      basic: { 
        schedulingMode: 'auto', 
        competitionDays: 1, 
        dailyStartTime: '09:00', 
        dailyEndTime: '16:00' 
      },
      venues: { 
        trackLanes: 6, 
        fieldStations: 4, 
        simultaneousEvents: 2 
      },
      grouping: {
        trackEvents: { 
          maxAthletesPerGroup: 6, 
          preliminaryRounds: false,
          groupingMethod: 'by_class'
        },
        fieldEvents: { 
          maxAthletesPerGroup: 8, 
          attemptsPerRound: 2,
          groupingMethod: 'by_class'
        }
      },
      timing: {
        athleteRest: {
          minimumRest: 45,
          maxEventsPerDay: 2
        },
        eventDuration: {
          sprint: 25,
          field: 60
        }
      }
    },
    
    middle: {
      basic: { 
        schedulingMode: 'auto', 
        competitionDays: 2, 
        dailyStartTime: '08:30', 
        dailyEndTime: '17:00' 
      },
      venues: { 
        trackLanes: 8, 
        fieldStations: 6, 
        simultaneousEvents: 3 
      },
      grouping: {
        trackEvents: { 
          maxAthletesPerGroup: 8, 
          preliminaryRounds: true,
          groupingMethod: 'by_performance'
        },
        fieldEvents: { 
          maxAthletesPerGroup: 10, 
          attemptsPerRound: 3,
          groupingMethod: 'by_class'
        }
      },
      timing: {
        athleteRest: {
          minimumRest: 60,
          maxEventsPerDay: 3
        },
        eventDuration: {
          sprint: 30,
          field: 90
        }
      }
    }
  }

  const loadTestConfig = (configType) => {
    const testConfig = testConfigs[configType]
    setConfig(testConfig)
    message.success(`已加载${configType === 'elementary' ? '小学' : '中学'}测试配置`)
  }

  return (
    <div style={{ padding: '24px' }}>
      <Title level={2}>赛程编排配置系统测试</Title>
      
      <Space direction="vertical" size="large" style={{ width: '100%' }}>
        {/* 测试控制面板 */}
        <Card title="测试控制面板">
          <Space>
            <Button onClick={() => setShowConfig(!showConfig)}>
              {showConfig ? '隐藏' : '显示'}配置组件
            </Button>
            <Button onClick={() => loadTestConfig('elementary')}>
              加载小学配置
            </Button>
            <Button onClick={() => loadTestConfig('middle')}>
              加载中学配置
            </Button>
            <Button onClick={() => setConfig({})}>
              清空配置
            </Button>
          </Space>
        </Card>

        {/* 当前配置显示 */}
        <Card title="当前配置状态">
          <Text strong>配置对象键数量: </Text>
          <Text>{Object.keys(config).length}</Text>
          <br />
          <Text strong>编排模式: </Text>
          <Text>{config.basic?.schedulingMode || '未设置'}</Text>
          <br />
          <Text strong>跑道数量: </Text>
          <Text>{config.venues?.trackLanes || '未设置'}</Text>
          <br />
          <Text strong>径赛每组最多人数: </Text>
          <Text>{config.grouping?.trackEvents?.maxAthletesPerGroup || '未设置'}</Text>
          <br />
          <Text strong>最小休息时间: </Text>
          <Text>{config.timing?.athleteRest?.minimumRest || '未设置'}分钟</Text>
          
          {Object.keys(config).length > 0 && (
            <details style={{ marginTop: 16 }}>
              <summary style={{ cursor: 'pointer', fontWeight: 'bold' }}>
                查看完整配置 JSON
              </summary>
              <pre style={{ 
                backgroundColor: '#f5f5f5', 
                padding: 16, 
                borderRadius: 4, 
                overflow: 'auto',
                maxHeight: 300
              }}>
                {JSON.stringify(config, null, 2)}
              </pre>
            </details>
          )}
        </Card>

        {/* 配置组件 */}
        {showConfig && (
          <Card title="配置组件">
            <SchedulingConfiguration 
              onConfigChange={handleConfigChange}
              initialConfig={config}
            />
          </Card>
        )}

        {/* 使用说明 */}
        <Card title="测试说明">
          <ul>
            <li>点击"显示配置组件"查看完整的配置界面</li>
            <li>使用"加载小学配置"或"加载中学配置"测试预设配置</li>
            <li>在配置组件中修改参数，观察"当前配置状态"的变化</li>
            <li>测试不同模板的导入功能</li>
            <li>验证配置参数的保存和加载</li>
            <li>检查配置变更回调函数是否正常工作</li>
          </ul>
        </Card>
      </Space>
    </div>
  )
}

export default SchedulingConfigurationTest