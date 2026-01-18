import React, { useState, useEffect } from 'react'
import { 
  Card, Form, InputNumber, Select, Button, Space, Typography, 
  Row, Col, Modal, message, Tabs, Collapse,
  Input, Checkbox
} from 'antd'
import { 
  SettingOutlined, SaveOutlined, ReloadOutlined, 
  ExperimentOutlined 
} from '@ant-design/icons'

const { Title, Text, Paragraph } = Typography
const { Option } = Select
const { TabPane } = Tabs
const { Panel } = Collapse

const SchedulingConfiguration = ({ onConfigChange, initialConfig = {} }) => {
  const [form] = Form.useForm()
  const [config, setConfig] = useState({
    // 基础设置
    basic: {
      schedulingMode: 'auto', // auto: 自动编排, manual: 手动编排, hybrid: 混合模式
      competitionDays: 2, // 比赛天数
      dailyStartTime: '08:00',
      dailyEndTime: '17:00',
      breakDuration: 30, // 休息时间（分钟）
      bufferTime: 15, // 缓冲时间（分钟）
    },
    
    // 赛道和场地配置
    venues: {
      trackLanes: 8, // 跑道数量
      fieldStations: 6, // 田赛工位数
      simultaneousEvents: 3, // 同时进行的项目数
      venueChangeTime: 20, // 场地转换时间（分钟）
    },
    
    // 分组规则配置
    grouping: {
      // 径赛项目分组规则
      trackEvents: {
        groupingMethod: 'by_performance', // by_performance: 按成绩, by_class: 按班级, random: 随机, manual: 手动
        maxAthletesPerGroup: 8, // 每组最大人数（受赛道数限制）
        minAthletesPerGroup: 4, // 每组最小人数
        seedingMethod: 'snake', // snake: 蛇形排列, straight: 直接排列, random: 随机排列
        laneAssignment: 'performance_based', // performance_based: 按成绩分道, random: 随机分道, manual: 手动分道
        preliminaryRounds: true, // 是否设置预赛
        finalRounds: true, // 是否设置决赛
        advanceRule: 'top_n', // top_n: 前N名, time_standard: 达标时间, percentage: 按比例
        advanceCount: 8, // 晋级人数
      },
      
      // 田赛项目分组规则
      fieldEvents: {
        groupingMethod: 'by_class', // 田赛通常按班级分组
        maxAthletesPerGroup: 12, // 每组最大人数
        minAthletesPerGroup: 6, // 每组最小人数
        rotationSystem: true, // 是否采用轮换制
        attemptsPerRound: 3, // 每轮试跳/试投次数
        finalAttempts: 3, // 决赛额外试跳/试投次数
        measurementUnit: 'metric', // metric: 公制, imperial: 英制
      },
      
      // 接力项目分组规则
      relayEvents: {
        teamComposition: 'class_based', // class_based: 按班级组队, mixed: 混合组队
        maxTeamsPerHeat: 8, // 每组最大队伍数
        baton_zones: 20, // 接力区长度（米）
        lane_assignment: 'draw', // draw: 抽签, seeded: 按成绩排道
      }
    },
    
    // 时间安排规则
    timing: {
      eventDuration: {
        sprint: 30, // 短跑项目时长（分钟）
        middle_distance: 45, // 中长跑项目时长
        field: 90, // 田赛项目时长
        relay: 45, // 接力项目时长
        team: 60, // 团体项目时长
      },
      
      // 运动员休息时间规则
      athleteRest: {
        minimumRest: 60, // 最小休息时间（分钟）
        maxEventsPerDay: 3, // 每人每天最多参赛项目数
        restBetweenSimilarEvents: 120, // 相似项目间休息时间
        warmupTime: 20, // 热身时间
      },
      
      // 项目间隔时间
      eventGaps: {
        sameVenue: 15, // 同场地项目间隔
        differentVenue: 10, // 不同场地项目间隔
        genderChange: 5, // 性别转换间隔
        ageGroupChange: 10, // 年龄组转换间隔
      }
    },
    
    // 裁判和工作人员配置
    officials: {
      trackReferees: 3, // 径赛裁判数量
      fieldReferees: 2, // 田赛裁判数量
      timekeepers: 2, // 计时员数量
      announcers: 1, // 播音员数量
      maxEventsPerReferee: 5, // 每个裁判最多执裁项目数
      refereeRestTime: 30, // 裁判休息时间
    },
    
    // 特殊规则配置
    specialRules: {
      // 年龄组特殊规则
      ageGroupRules: {
        elementary: {
          maxEventDistance: 400, // 小学生最大比赛距离（米）
          restTimeMultiplier: 1.5, // 休息时间倍数
          groupSizeLimit: 6, // 分组人数限制
        },
        middle: {
          maxEventDistance: 1500,
          restTimeMultiplier: 1.2,
          groupSizeLimit: 8,
        },
        high: {
          maxEventDistance: 3000,
          restTimeMultiplier: 1.0,
          groupSizeLimit: 10,
        }
      },
      
      // 天气应急预案
      weatherContingency: {
        rainDelay: 30, // 雨天延迟时间
        windSpeedLimit: 2.0, // 风速限制（m/s）
        temperatureLimit: { min: 5, max: 35 }, // 温度限制（℃）
        indoorAlternatives: true, // 是否有室内备选方案
      },
      
      // 安全规则
      safetyRules: {
        medicalStaffRequired: true, // 是否需要医务人员
        emergencyProcedures: true, // 是否制定应急程序
        equipmentChecks: true, // 是否需要器材检查
        maxConcurrentFieldEvents: 2, // 最大同时进行田赛项目数
      }
    },
    
    // 成绩和排名规则
    scoring: {
      timingPrecision: 0.01, // 计时精度（秒）
      distancePrecision: 0.01, // 距离精度（米）
      tieBreakingRules: 'photo_finish', // photo_finish: 终点摄影, time_comparison: 时间对比
      recordEligibility: true, // 是否可创造记录
      windMeasurement: true, // 是否测量风速
      
      // 团体计分规则
      teamScoring: {
        enabled: true,
        pointSystem: 'standard', // standard: 标准计分, custom: 自定义计分
        individualPoints: [10, 8, 6, 5, 4, 3, 2, 1], // 个人项目得分
        relayMultiplier: 2, // 接力项目倍数
        participationPoints: 1, // 参与分
      }
    },
    
    // 自定义规则
    customRules: {
      enabled: false,
      rules: []
    }
  })

  const [activeTab, setActiveTab] = useState('basic')
  const [previewMode, setPreviewMode] = useState(false)

  useEffect(() => {
    // 初始化配置
    if (Object.keys(initialConfig).length > 0) {
      const mergedConfig = { ...config, ...initialConfig }
      setConfig(mergedConfig)
      // 使用 setTimeout 确保表单已经渲染完成
      setTimeout(() => {
        form.setFieldsValue(mergedConfig)
      }, 100)
    }
  }, [initialConfig])

  // 保存配置
  const handleSave = () => {
    form.validateFields().then(values => {
      const newConfig = { ...config, ...values }
      setConfig(newConfig)
      onConfigChange?.(newConfig)
      message.success('编排配置已保存')
    }).catch(error => {
      console.log('配置验证失败:', error)
      message.error('配置验证失败，请检查输入')
    })
  }

  // 重置配置
  const handleReset = () => {
    Modal.confirm({
      title: '确认重置',
      content: '是否要重置所有配置为默认值？',
      onOk: () => {
        form.resetFields()
        setConfig({})
        message.success('配置已重置')
      }
    })
  }

  // 预览配置效果
  const handlePreview = () => {
    setPreviewMode(true)
    // 这里可以添加预览逻辑
    message.info('配置预览功能开发中...')
  }

  // 导入配置模板
  const handleImportTemplate = (templateType) => {
    try {
      const templates = {
        elementary: {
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
              finalRounds: true,
              seedingMethod: 'straight',
              laneAssignment: 'random',
              advanceRule: 'top_n',
              advanceCount: 6
            },
            fieldEvents: { 
              groupingMethod: 'by_class',
              maxAthletesPerGroup: 8, 
              minAthletesPerGroup: 6,
              attemptsPerRound: 2,
              finalAttempts: 2,
              rotationSystem: true,
              measurementUnit: 'metric'
            },
            relayEvents: {
              teamComposition: 'class_based',
              maxTeamsPerHeat: 6,
              baton_zones: 20,
              lane_assignment: 'draw'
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
            },
            eventGaps: {
              sameVenue: 10,
              differentVenue: 8,
              genderChange: 5,
              ageGroupChange: 8
            }
          },
          officials: {
            trackReferees: 2,
            fieldReferees: 2,
            timekeepers: 1,
            announcers: 1,
            maxEventsPerReferee: 4,
            refereeRestTime: 20
          },
          specialRules: {
            ageGroupRules: {
              elementary: {
                maxEventDistance: 400,
                restTimeMultiplier: 1.5,
                groupSizeLimit: 6
              }
            },
            safetyRules: {
              medicalStaffRequired: true,
              emergencyProcedures: true,
              equipmentChecks: true,
              maxConcurrentFieldEvents: 2
            },
            weatherContingency: {
              rainDelay: 30,
              windSpeedLimit: 2.0,
              temperatureLimit: { min: 10, max: 30 },
              indoorAlternatives: true
            }
          },
          scoring: {
            timingPrecision: 0.1,
            distancePrecision: 0.01,
            tieBreakingRules: 'time_comparison',
            recordEligibility: false,
            windMeasurement: false,
            teamScoring: {
              enabled: true,
              pointSystem: 'standard',
              individualPoints: [7, 5, 4, 3, 2, 1],
              relayMultiplier: 1.5,
              participationPoints: 1
            }
          }
        },
        middle: {
          basic: { 
            schedulingMode: 'auto',
            competitionDays: 2, 
            dailyStartTime: '08:30', 
            dailyEndTime: '17:00',
            breakDuration: 30,
            bufferTime: 15
          },
          venues: { 
            trackLanes: 8, 
            fieldStations: 6,
            simultaneousEvents: 3,
            venueChangeTime: 20
          },
          grouping: {
            trackEvents: { 
              groupingMethod: 'by_performance',
              maxAthletesPerGroup: 8, 
              minAthletesPerGroup: 6,
              preliminaryRounds: true,
              finalRounds: true,
              seedingMethod: 'snake',
              laneAssignment: 'performance_based',
              advanceRule: 'top_n',
              advanceCount: 8
            },
            fieldEvents: { 
              groupingMethod: 'by_class',
              maxAthletesPerGroup: 10, 
              minAthletesPerGroup: 8,
              attemptsPerRound: 3,
              finalAttempts: 3,
              rotationSystem: true,
              measurementUnit: 'metric'
            },
            relayEvents: {
              teamComposition: 'class_based',
              maxTeamsPerHeat: 8,
              baton_zones: 20,
              lane_assignment: 'seeded'
            }
          },
          timing: {
            eventDuration: {
              sprint: 30,
              middle_distance: 45,
              field: 90,
              relay: 45,
              team: 60
            },
            athleteRest: {
              minimumRest: 60,
              maxEventsPerDay: 3,
              restBetweenSimilarEvents: 120,
              warmupTime: 20
            },
            eventGaps: {
              sameVenue: 15,
              differentVenue: 10,
              genderChange: 5,
              ageGroupChange: 10
            }
          },
          officials: {
            trackReferees: 3,
            fieldReferees: 2,
            timekeepers: 2,
            announcers: 1,
            maxEventsPerReferee: 5,
            refereeRestTime: 30
          },
          specialRules: {
            ageGroupRules: {
              middle: {
                maxEventDistance: 1500,
                restTimeMultiplier: 1.2,
                groupSizeLimit: 8
              }
            },
            safetyRules: {
              medicalStaffRequired: true,
              emergencyProcedures: true,
              equipmentChecks: true,
              maxConcurrentFieldEvents: 2
            },
            weatherContingency: {
              rainDelay: 30,
              windSpeedLimit: 2.0,
              temperatureLimit: { min: 5, max: 35 },
              indoorAlternatives: true
            }
          },
          scoring: {
            timingPrecision: 0.01,
            distancePrecision: 0.01,
            tieBreakingRules: 'photo_finish',
            recordEligibility: true,
            windMeasurement: true,
            teamScoring: {
              enabled: true,
              pointSystem: 'standard',
              individualPoints: [10, 8, 6, 5, 4, 3, 2, 1],
              relayMultiplier: 2,
              participationPoints: 1
            }
          }
        },
        professional: {
          basic: { 
            schedulingMode: 'auto',
            competitionDays: 3, 
            dailyStartTime: '08:00', 
            dailyEndTime: '18:00',
            breakDuration: 30,
            bufferTime: 15
          },
          venues: { 
            trackLanes: 10, 
            fieldStations: 8,
            simultaneousEvents: 4,
            venueChangeTime: 20
          },
          grouping: {
            trackEvents: { 
              groupingMethod: 'by_performance',
              maxAthletesPerGroup: 10, 
              minAthletesPerGroup: 8,
              preliminaryRounds: true,
              finalRounds: true,
              seedingMethod: 'snake',
              laneAssignment: 'performance_based',
              advanceRule: 'top_n',
              advanceCount: 8
            },
            fieldEvents: { 
              groupingMethod: 'by_performance',
              maxAthletesPerGroup: 12, 
              minAthletesPerGroup: 10,
              attemptsPerRound: 3,
              finalAttempts: 3,
              rotationSystem: true,
              measurementUnit: 'metric'
            },
            relayEvents: {
              teamComposition: 'mixed',
              maxTeamsPerHeat: 10,
              baton_zones: 20,
              lane_assignment: 'seeded'
            }
          },
          timing: {
            eventDuration: {
              sprint: 30,
              middle_distance: 45,
              field: 90,
              relay: 45,
              team: 60
            },
            athleteRest: {
              minimumRest: 60,
              maxEventsPerDay: 3,
              restBetweenSimilarEvents: 120,
              warmupTime: 20
            },
            eventGaps: {
              sameVenue: 15,
              differentVenue: 10,
              genderChange: 5,
              ageGroupChange: 10
            }
          },
          officials: {
            trackReferees: 3,
            fieldReferees: 2,
            timekeepers: 2,
            announcers: 1,
            maxEventsPerReferee: 5,
            refereeRestTime: 30
          },
          specialRules: {
            ageGroupRules: {
              high: {
                maxEventDistance: 3000,
                restTimeMultiplier: 1.0,
                groupSizeLimit: 10
              }
            },
            safetyRules: {
              medicalStaffRequired: true,
              emergencyProcedures: true,
              equipmentChecks: true,
              maxConcurrentFieldEvents: 2
            },
            weatherContingency: {
              rainDelay: 30,
              windSpeedLimit: 2.0,
              temperatureLimit: { min: 5, max: 35 },
              indoorAlternatives: true
            }
          },
          scoring: {
            timingPrecision: 0.01,
            distancePrecision: 0.01,
            tieBreakingRules: 'photo_finish',
            recordEligibility: true,
            windMeasurement: true,
            teamScoring: {
              enabled: true,
              pointSystem: 'standard',
              individualPoints: [10, 8, 6, 5, 4, 3, 2, 1],
              relayMultiplier: 2,
              participationPoints: 1
            }
          }
        }
      }

      const template = templates[templateType]
      if (template) {
        console.log(`正在加载${templateType}模板:`, template)
        
        // 更新配置状态
        setConfig(template)
        
        // 更新表单值
        form.setFieldsValue(template)
        
        // 通知父组件配置变更
        onConfigChange?.(template)
        
        const templateNames = {
          elementary: '小学',
          middle: '中学', 
          professional: '专业'
        }
        
        message.success(`已导入${templateNames[templateType]}模板配置`)
      } else {
        message.error('模板不存在')
      }
    } catch (error) {
      console.error('导入模板时出错:', error)
      message.error('导入模板失败: ' + error.message)
    }
  }

  return (
    <div style={{ padding: '24px' }}>
      <div style={{ marginBottom: '24px', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <Title level={3}>
          <SettingOutlined /> 赛程编排参数配置
        </Title>
        <Space>
          <Button onClick={() => handleImportTemplate('elementary')}>
            小学模板
          </Button>
          <Button onClick={() => handleImportTemplate('middle')}>
            中学模板
          </Button>
          <Button onClick={() => handleImportTemplate('professional')}>
            专业模板
          </Button>
          <Button icon={<ExperimentOutlined />} onClick={handlePreview}>
            预览效果
          </Button>
          <Button icon={<ReloadOutlined />} onClick={handleReset}>
            重置
          </Button>
          <Button type="primary" icon={<SaveOutlined />} onClick={handleSave}>
            保存配置
          </Button>
        </Space>
      </div>

      <Form form={form} layout="vertical" onValuesChange={(changedValues, allValues) => {
        setConfig({ ...config, ...allValues })
        onConfigChange?.({ ...config, ...allValues })
      }}>
        <Tabs activeKey={activeTab} onChange={setActiveTab}>
          {/* 基础设置 */}
          <TabPane tab="基础设置" key="basic">
            <Card title="基本参数">
              <Row gutter={16}>
                <Col span={8}>
                  <Form.Item 
                    name={['basic', 'schedulingMode']} 
                    label="编排模式"
                    tooltip="选择编排方式：自动编排、手动编排或混合模式"
                  >
                    <Select>
                      <Option value="auto">自动编排</Option>
                      <Option value="manual">手动编排</Option>
                      <Option value="hybrid">混合模式</Option>
                    </Select>
                  </Form.Item>
                </Col>
                <Col span={8}>
                  <Form.Item name={['basic', 'competitionDays']} label="比赛天数">
                    <InputNumber min={1} max={7} />
                  </Form.Item>
                </Col>
                <Col span={8}>
                  <Form.Item name={['basic', 'breakDuration']} label="休息时间(分钟)">
                    <InputNumber min={10} max={60} />
                  </Form.Item>
                </Col>
              </Row>
              
              <Row gutter={16}>
                <Col span={12}>
                  <Form.Item name={['basic', 'dailyStartTime']} label="每日开始时间">
                    <Input placeholder="请输入开始时间，格式：HH:mm" />
                  </Form.Item>
                </Col>
                <Col span={12}>
                  <Form.Item name={['basic', 'dailyEndTime']} label="每日结束时间">
                    <Input placeholder="请输入结束时间，格式：HH:mm" />
                  </Form.Item>
                </Col>
              </Row>
            </Card>
          </TabPane>

          {/* 场地配置 */}
          <TabPane tab="场地配置" key="venues">
            <Card title="赛道和场地设置">
              <Row gutter={16}>
                <Col span={8}>
                  <Form.Item 
                    name={['venues', 'trackLanes']} 
                    label="跑道数量"
                    tooltip="决定径赛项目每组最大参赛人数"
                  >
                    <InputNumber min={4} max={12} />
                  </Form.Item>
                </Col>
                <Col span={8}>
                  <Form.Item name={['venues', 'fieldStations']} label="田赛工位数">
                    <InputNumber min={2} max={10} />
                  </Form.Item>
                </Col>
                <Col span={8}>
                  <Form.Item name={['venues', 'simultaneousEvents']} label="同时进行项目数">
                    <InputNumber min={1} max={6} />
                  </Form.Item>
                </Col>
              </Row>
              
              <Form.Item name={['venues', 'venueChangeTime']} label="场地转换时间(分钟)">
                <InputNumber min={5} max={30} />
              </Form.Item>
            </Card>
          </TabPane>

          {/* 分组规则 */}
          <TabPane tab="分组规则" key="grouping">
            <Collapse defaultActiveKey={['track', 'field', 'relay']}>
              <Panel header="径赛项目分组" key="track">
                <Row gutter={16}>
                  <Col span={12}>
                    <Form.Item name={['grouping', 'trackEvents', 'groupingMethod']} label="分组方式">
                      <Select>
                        <Option value="by_performance">按成绩分组</Option>
                        <Option value="by_class">按班级分组</Option>
                        <Option value="random">随机分组</Option>
                        <Option value="manual">手动分组</Option>
                      </Select>
                    </Form.Item>
                  </Col>
                  <Col span={12}>
                    <Form.Item name={['grouping', 'trackEvents', 'seedingMethod']} label="排道方式">
                      <Select>
                        <Option value="snake">蛇形排列</Option>
                        <Option value="straight">直接排列</Option>
                        <Option value="random">随机排列</Option>
                      </Select>
                    </Form.Item>
                  </Col>
                </Row>
                
                <Row gutter={16}>
                  <Col span={8}>
                    <Form.Item name={['grouping', 'trackEvents', 'maxAthletesPerGroup']} label="每组最大人数">
                      <InputNumber min={4} max={12} />
                    </Form.Item>
                  </Col>
                  <Col span={8}>
                    <Form.Item name={['grouping', 'trackEvents', 'minAthletesPerGroup']} label="每组最小人数">
                      <InputNumber min={2} max={8} />
                    </Form.Item>
                  </Col>
                  <Col span={8}>
                    <Form.Item name={['grouping', 'trackEvents', 'advanceCount']} label="晋级人数">
                      <InputNumber min={4} max={16} />
                    </Form.Item>
                  </Col>
                </Row>
                
                <Row gutter={16}>
                  <Col span={12}>
                    <Form.Item name={['grouping', 'trackEvents', 'preliminaryRounds']} valuePropName="checked">
                      <Checkbox>设置预赛</Checkbox>
                    </Form.Item>
                  </Col>
                  <Col span={12}>
                    <Form.Item name={['grouping', 'trackEvents', 'finalRounds']} valuePropName="checked">
                      <Checkbox>设置决赛</Checkbox>
                    </Form.Item>
                  </Col>
                </Row>
              </Panel>

              <Panel header="田赛项目分组" key="field">
                <Row gutter={16}>
                  <Col span={12}>
                    <Form.Item name={['grouping', 'fieldEvents', 'groupingMethod']} label="分组方式">
                      <Select>
                        <Option value="by_class">按班级分组</Option>
                        <Option value="by_performance">按成绩分组</Option>
                        <Option value="random">随机分组</Option>
                      </Select>
                    </Form.Item>
                  </Col>
                  <Col span={12}>
                    <Form.Item name={['grouping', 'fieldEvents', 'rotationSystem']} valuePropName="checked">
                      <Checkbox>采用轮换制</Checkbox>
                    </Form.Item>
                  </Col>
                </Row>
                
                <Row gutter={16}>
                  <Col span={8}>
                    <Form.Item name={['grouping', 'fieldEvents', 'maxAthletesPerGroup']} label="每组最大人数">
                      <InputNumber min={6} max={20} />
                    </Form.Item>
                  </Col>
                  <Col span={8}>
                    <Form.Item name={['grouping', 'fieldEvents', 'attemptsPerRound']} label="每轮试跳次数">
                      <InputNumber min={2} max={6} />
                    </Form.Item>
                  </Col>
                  <Col span={8}>
                    <Form.Item name={['grouping', 'fieldEvents', 'finalAttempts']} label="决赛额外次数">
                      <InputNumber min={1} max={3} />
                    </Form.Item>
                  </Col>
                </Row>
              </Panel>

              <Panel header="接力项目分组" key="relay">
                <Row gutter={16}>
                  <Col span={12}>
                    <Form.Item name={['grouping', 'relayEvents', 'teamComposition']} label="组队方式">
                      <Select>
                        <Option value="class_based">按班级组队</Option>
                        <Option value="mixed">混合组队</Option>
                        <Option value="grade_based">按年级组队</Option>
                      </Select>
                    </Form.Item>
                  </Col>
                  <Col span={12}>
                    <Form.Item name={['grouping', 'relayEvents', 'maxTeamsPerHeat']} label="每组最大队伍数">
                      <InputNumber min={4} max={10} />
                    </Form.Item>
                  </Col>
                </Row>
              </Panel>
            </Collapse>
          </TabPane>

          {/* 时间安排 */}
          <TabPane tab="时间安排" key="timing">
            <Card title="项目时长设置" style={{ marginBottom: 16 }}>
              <Row gutter={16}>
                <Col span={8}>
                  <Form.Item name={['timing', 'eventDuration', 'sprint']} label="短跑项目(分钟)">
                    <InputNumber min={15} max={60} />
                  </Form.Item>
                </Col>
                <Col span={8}>
                  <Form.Item name={['timing', 'eventDuration', 'middle_distance']} label="中长跑(分钟)">
                    <InputNumber min={30} max={90} />
                  </Form.Item>
                </Col>
                <Col span={8}>
                  <Form.Item name={['timing', 'eventDuration', 'field']} label="田赛项目(分钟)">
                    <InputNumber min={60} max={180} />
                  </Form.Item>
                </Col>
              </Row>
            </Card>

            <Card title="运动员休息规则">
              <Row gutter={16}>
                <Col span={8}>
                  <Form.Item name={['timing', 'athleteRest', 'minimumRest']} label="最小休息时间(分钟)">
                    <InputNumber min={30} max={180} />
                  </Form.Item>
                </Col>
                <Col span={8}>
                  <Form.Item name={['timing', 'athleteRest', 'maxEventsPerDay']} label="每日最多参赛项目">
                    <InputNumber min={1} max={5} />
                  </Form.Item>
                </Col>
                <Col span={8}>
                  <Form.Item name={['timing', 'athleteRest', 'warmupTime']} label="热身时间(分钟)">
                    <InputNumber min={10} max={30} />
                  </Form.Item>
                </Col>
              </Row>
            </Card>
          </TabPane>

          {/* 裁判配置 */}
          <TabPane tab="裁判配置" key="officials">
            <Card title="裁判人员配置">
              <Row gutter={16}>
                <Col span={8}>
                  <Form.Item name={['officials', 'trackReferees']} label="径赛裁判数量">
                    <InputNumber min={1} max={10} />
                  </Form.Item>
                </Col>
                <Col span={8}>
                  <Form.Item name={['officials', 'fieldReferees']} label="田赛裁判数量">
                    <InputNumber min={1} max={8} />
                  </Form.Item>
                </Col>
                <Col span={8}>
                  <Form.Item name={['officials', 'maxEventsPerReferee']} label="每人最多执裁项目">
                    <InputNumber min={3} max={10} />
                  </Form.Item>
                </Col>
              </Row>
            </Card>
          </TabPane>

          {/* 特殊规则 */}
          <TabPane tab="特殊规则" key="special">
            <Collapse>
              <Panel header="年龄组特殊规则" key="age">
                <Row gutter={16}>
                  <Col span={8}>
                    <Form.Item name={['specialRules', 'ageGroupRules', 'elementary', 'maxEventDistance']} label="小学最大距离(米)">
                      <InputNumber min={100} max={1000} />
                    </Form.Item>
                  </Col>
                  <Col span={8}>
                    <Form.Item name={['specialRules', 'ageGroupRules', 'elementary', 'groupSizeLimit']} label="小学分组人数限制">
                      <InputNumber min={4} max={8} />
                    </Form.Item>
                  </Col>
                  <Col span={8}>
                    <Form.Item name={['specialRules', 'ageGroupRules', 'elementary', 'restTimeMultiplier']} label="休息时间倍数">
                      <InputNumber min={1.0} max={2.0} step={0.1} />
                    </Form.Item>
                  </Col>
                </Row>
              </Panel>

              <Panel header="安全规则" key="safety">
                <Row gutter={16}>
                  <Col span={8}>
                    <Form.Item name={['specialRules', 'safetyRules', 'medicalStaffRequired']} valuePropName="checked">
                      <Checkbox>需要医务人员</Checkbox>
                    </Form.Item>
                  </Col>
                  <Col span={8}>
                    <Form.Item name={['specialRules', 'safetyRules', 'equipmentChecks']} valuePropName="checked">
                      <Checkbox>器材安全检查</Checkbox>
                    </Form.Item>
                  </Col>
                  <Col span={8}>
                    <Form.Item name={['specialRules', 'safetyRules', 'maxConcurrentFieldEvents']} label="最大同时田赛项目">
                      <InputNumber min={1} max={4} />
                    </Form.Item>
                  </Col>
                </Row>
              </Panel>

              <Panel header="天气应急预案" key="weather">
                <Row gutter={16}>
                  <Col span={8}>
                    <Form.Item name={['specialRules', 'weatherContingency', 'rainDelay']} label="雨天延迟(分钟)">
                      <InputNumber min={15} max={120} />
                    </Form.Item>
                  </Col>
                  <Col span={8}>
                    <Form.Item name={['specialRules', 'weatherContingency', 'windSpeedLimit']} label="风速限制(m/s)">
                      <InputNumber min={1.0} max={5.0} step={0.1} />
                    </Form.Item>
                  </Col>
                  <Col span={8}>
                    <Form.Item name={['specialRules', 'weatherContingency', 'indoorAlternatives']} valuePropName="checked">
                      <Checkbox>室内备选方案</Checkbox>
                    </Form.Item>
                  </Col>
                </Row>
              </Panel>
            </Collapse>
          </TabPane>

          {/* 成绩规则 */}
          <TabPane tab="成绩规则" key="scoring">
            <Card title="计时和测量精度">
              <Row gutter={16}>
                <Col span={12}>
                  <Form.Item name={['scoring', 'timingPrecision']} label="计时精度(秒)">
                    <Select>
                      <Option value={0.1}>0.1秒</Option>
                      <Option value={0.01}>0.01秒</Option>
                      <Option value={0.001}>0.001秒</Option>
                    </Select>
                  </Form.Item>
                </Col>
                <Col span={12}>
                  <Form.Item name={['scoring', 'distancePrecision']} label="距离精度(米)">
                    <Select>
                      <Option value={0.1}>0.1米</Option>
                      <Option value={0.01}>0.01米</Option>
                      <Option value={0.001}>0.001米</Option>
                    </Select>
                  </Form.Item>
                </Col>
              </Row>
            </Card>

            <Card title="团体计分规则" style={{ marginTop: 16 }}>
              <Row gutter={16}>
                <Col span={12}>
                  <Form.Item name={['scoring', 'teamScoring', 'enabled']} valuePropName="checked">
                    <Checkbox>启用团体计分</Checkbox>
                  </Form.Item>
                </Col>
                <Col span={12}>
                  <Form.Item name={['scoring', 'teamScoring', 'relayMultiplier']} label="接力项目倍数">
                    <InputNumber min={1} max={3} step={0.5} />
                  </Form.Item>
                </Col>
              </Row>
            </Card>
          </TabPane>
        </Tabs>
      </Form>

      {/* 配置预览模态框 */}
      <Modal
        title="配置预览"
        open={previewMode}
        onCancel={() => setPreviewMode(false)}
        width={800}
        footer={[
          <Button key="close" onClick={() => setPreviewMode(false)}>
            关闭
          </Button>
        ]}
      >
        <div>
          <Paragraph>
            <Text strong>编排模式：</Text>{config.basic?.schedulingMode || '自动编排'}
          </Paragraph>
          <Paragraph>
            <Text strong>比赛天数：</Text>{config.basic?.competitionDays || 2}天
          </Paragraph>
          <Paragraph>
            <Text strong>跑道数量：</Text>{config.venues?.trackLanes || 8}道
          </Paragraph>
          <Paragraph>
            <Text strong>径赛分组：</Text>每组最多{config.grouping?.trackEvents?.maxAthletesPerGroup || 8}人
          </Paragraph>
          <Paragraph>
            <Text strong>田赛分组：</Text>每组最多{config.grouping?.fieldEvents?.maxAthletesPerGroup || 12}人
          </Paragraph>
          {/* 更多预览信息... */}
        </div>
      </Modal>
    </div>
  )
}

export default SchedulingConfiguration