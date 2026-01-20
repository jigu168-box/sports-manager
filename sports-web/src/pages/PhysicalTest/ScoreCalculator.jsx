/**
 * 体测成绩计算器
 * 独立工具页面，无需后端数据即可使用
 */
import React, { useState, useMemo, useCallback } from 'react'
import {
    Card, Form, Select, InputNumber, Button, Row, Col, Space, Tag, Divider,
    Typography, message, Result, Progress, Statistic, Alert
} from 'antd'
import {
    CalculatorOutlined, UserOutlined, ManOutlined, WomanOutlined,
    TrophyOutlined, CheckCircleOutlined, CloseCircleOutlined, ReloadOutlined
} from '@ant-design/icons'
import { getTestItemsForGrade, TEST_ITEMS } from '../../utils/gradeStageMapping'

const { Title, Text, Paragraph } = Typography
const { Option } = Select

// 年级选项
const GRADE_OPTIONS = [
    '一年级', '二年级', '三年级', '四年级', '五年级', '六年级'
]

// 等级颜色和名称
const GRADE_LEVELS = {
    excellent: { name: '优秀', color: '#52c41a', range: '90-100分' },
    good: { name: '良好', color: '#1890ff', range: '80-89分' },
    pass: { name: '合格', color: '#faad14', range: '60-79分' },
    fail: { name: '不合格', color: '#ff4d4f', range: '60分以下' }
}

// 获取等级
const getGradeLevel = (score) => {
    if (score >= 90) return 'excellent'
    if (score >= 80) return 'good'
    if (score >= 60) return 'pass'
    return 'fail'
}

// BMI计算
const calculateBMI = (height, weight) => {
    if (!height || !weight) return null
    const heightM = height / 100
    return weight / (heightM * heightM)
}

// 获取BMI等级（简化版）
const getBMILevel = (bmi, gender) => {
    if (!bmi) return null
    // 简化的BMI评判标准
    if (bmi < 15) return { level: '偏瘦', score: 80 }
    if (bmi < 18.5) return { level: '正常偏瘦', score: 90 }
    if (bmi < 24) return { level: '正常', score: 100 }
    if (bmi < 28) return { level: '超重', score: 80 }
    return { level: '肥胖', score: 60 }
}

// 简化的评分规则（示例，实际应根据国家标准）
const SCORING_RULES = {
    vitalCapacity: {  // 肺活量
        male: { excellent: 2200, good: 1800, pass: 1400 },
        female: { excellent: 1800, good: 1500, pass: 1200 }
    },
    run50m: {  // 50米跑（越小越好）
        male: { excellent: 8.5, good: 9.5, pass: 11.0 },
        female: { excellent: 9.0, good: 10.0, pass: 11.5 }
    },
    sitAndReach: {  // 坐位体前屈
        male: { excellent: 12, good: 7, pass: 2 },
        female: { excellent: 15, good: 10, pass: 5 }
    },
    ropeSkipping: {  // 跳绳（一分钟）
        male: { excellent: 130, good: 100, pass: 70 },
        female: { excellent: 125, good: 95, pass: 65 }
    },
    sitUps: {  // 仰卧起坐
        male: { excellent: 45, good: 35, pass: 25 },
        female: { excellent: 45, good: 35, pass: 25 }
    }
}

// 根据成绩计算单项得分（简化版）
const calculateItemScore = (itemCode, value, gender) => {
    const rules = SCORING_RULES[itemCode]
    if (!rules) return 80  // 无规则时默认80分

    const genderRules = gender === '男' ? rules.male : rules.female
    if (!genderRules) return 80

    // 时间类项目（越小越好）
    const isTimeItem = ['run50m', 'run50m8x', 'run800m', 'run1000m'].includes(itemCode)

    if (isTimeItem) {
        if (value <= genderRules.excellent) return 95
        if (value <= genderRules.good) return 85
        if (value <= genderRules.pass) return 70
        return 50
    } else {
        if (value >= genderRules.excellent) return 95
        if (value >= genderRules.good) return 85
        if (value >= genderRules.pass) return 70
        return 50
    }
}

const ScoreCalculator = () => {
    const [form] = Form.useForm()
    const [studentInfo, setStudentInfo] = useState({ grade: null, gender: null })
    const [testScores, setTestScores] = useState({})
    const [calculated, setCalculated] = useState(false)

    // 获取当前适用的测试项目
    const applicableItems = useMemo(() => {
        if (!studentInfo.grade || !studentInfo.gender) return []
        return getTestItemsForGrade(studentInfo.grade, studentInfo.gender)
    }, [studentInfo.grade, studentInfo.gender])

    // 处理学生信息变化
    const handleStudentInfoChange = (field, value) => {
        setStudentInfo(prev => ({ ...prev, [field]: value }))
        setCalculated(false)
        setTestScores({})
        form.resetFields()
    }

    // 处理成绩输入变化
    const handleScoreChange = (itemCode, value) => {
        setTestScores(prev => ({ ...prev, [itemCode]: value }))
        setCalculated(false)
    }

    // 计算总分
    const calculateTotal = useCallback(() => {
        if (!studentInfo.grade || !studentInfo.gender) {
            message.warning('请先选择年级和性别')
            return
        }

        const height = testScores.height
        const weight = testScores.weight

        // 计算BMI
        const bmi = calculateBMI(height, weight)
        const bmiResult = getBMILevel(bmi, studentInfo.gender)

        // 计算各项得分
        const itemScores = {}
        let totalScore = 0
        let itemCount = 0

        applicableItems.forEach(item => {
            if (item.code === 'height' || item.code === 'weight') {
                // 身高体重通过BMI评分
                if (bmiResult) {
                    itemScores[item.code] = bmiResult.score
                }
            } else {
                const value = testScores[item.code]
                if (value !== undefined && value !== null) {
                    const score = calculateItemScore(item.code, value, studentInfo.gender)
                    itemScores[item.code] = score
                    totalScore += score
                    itemCount++
                }
            }
        })

        // 加上BMI分数
        if (bmiResult) {
            totalScore += bmiResult.score
            itemCount++
        }

        // 平均分
        const averageScore = itemCount > 0 ? totalScore / itemCount : 0

        setTestScores(prev => ({
            ...prev,
            _itemScores: itemScores,
            _bmi: bmi,
            _bmiLevel: bmiResult?.level,
            _totalScore: Math.round(averageScore),
            _gradeLevel: getGradeLevel(averageScore)
        }))

        setCalculated(true)
        message.success('计算完成！')
    }, [studentInfo, testScores, applicableItems])

    // 重置
    const handleReset = () => {
        form.resetFields()
        setTestScores({})
        setCalculated(false)
    }

    // 渲染测试项目输入
    const renderTestItemInput = (item) => {
        const score = testScores._itemScores?.[item.code]

        return (
            <Col span={12} key={item.code}>
                <Form.Item
                    label={
                        <Space>
                            {item.name}
                            {score && (
                                <Tag color={getGradeLevel(score) === 'fail' ? 'error' : 'success'}>
                                    {score}分
                                </Tag>
                            )}
                        </Space>
                    }
                >
                    <InputNumber
                        style={{ width: '100%' }}
                        placeholder={`请输入${item.name}（${item.unit}）`}
                        value={testScores[item.code]}
                        onChange={(value) => handleScoreChange(item.code, value)}
                        suffix={item.unit}
                        min={0}
                        precision={item.type === 'count' ? 0 : 1}
                    />
                </Form.Item>
            </Col>
        )
    }

    // 渲染结果面板
    const renderResult = () => {
        if (!calculated) return null

        const totalScore = testScores._totalScore || 0
        const gradeLevel = testScores._gradeLevel || 'fail'
        const levelInfo = GRADE_LEVELS[gradeLevel]

        return (
            <Card
                className="result-card"
                style={{ marginTop: 24, background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)' }}
            >
                <Row gutter={24} align="middle">
                    <Col span={8}>
                        <div style={{ textAlign: 'center' }}>
                            <Progress
                                type="dashboard"
                                percent={totalScore}
                                strokeColor={levelInfo.color}
                                format={(percent) => (
                                    <div>
                                        <div style={{ fontSize: 36, fontWeight: 'bold', color: '#fff' }}>{percent}</div>
                                        <div style={{ fontSize: 14, color: 'rgba(255,255,255,0.8)' }}>总分</div>
                                    </div>
                                )}
                            />
                        </div>
                    </Col>
                    <Col span={16}>
                        <div style={{ color: '#fff' }}>
                            <Space direction="vertical" size="small">
                                <Title level={3} style={{ color: '#fff', margin: 0 }}>
                                    <TrophyOutlined /> 综合评价：{levelInfo.name}
                                </Title>
                                <Paragraph style={{ color: 'rgba(255,255,255,0.85)', margin: 0 }}>
                                    {gradeLevel === 'excellent' && '非常棒！体测成绩优秀，请继续保持！'}
                                    {gradeLevel === 'good' && '很好！体测成绩良好，再接再厉！'}
                                    {gradeLevel === 'pass' && '成绩合格，建议加强体育锻炼。'}
                                    {gradeLevel === 'fail' && '成绩不合格，需要加强体育锻炼。'}
                                </Paragraph>
                                {testScores._bmi && (
                                    <Text style={{ color: 'rgba(255,255,255,0.7)' }}>
                                        BMI指数：{testScores._bmi.toFixed(1)} ({testScores._bmiLevel})
                                    </Text>
                                )}
                            </Space>
                        </div>
                    </Col>
                </Row>

                {/* 各项得分 */}
                <Divider style={{ borderColor: 'rgba(255,255,255,0.2)', margin: '16px 0' }} />
                <Row gutter={[16, 8]}>
                    {applicableItems.map(item => {
                        const score = testScores._itemScores?.[item.code]
                        if (!score) return null
                        return (
                            <Col span={8} key={item.code}>
                                <div style={{
                                    background: 'rgba(255,255,255,0.1)',
                                    padding: '8px 12px',
                                    borderRadius: 8,
                                    display: 'flex',
                                    justifyContent: 'space-between',
                                    alignItems: 'center'
                                }}>
                                    <Text style={{ color: 'rgba(255,255,255,0.9)' }}>{item.name}</Text>
                                    <Tag color={GRADE_LEVELS[getGradeLevel(score)].color}>{score}分</Tag>
                                </div>
                            </Col>
                        )
                    })}
                </Row>
            </Card>
        )
    }

    return (
        <div style={{ padding: 24, maxWidth: 1200, margin: '0 auto' }}>
            <Card
                title={
                    <Space>
                        <CalculatorOutlined style={{ fontSize: 24, color: '#1890ff' }} />
                        <Title level={4} style={{ margin: 0 }}>体测成绩计算器</Title>
                    </Space>
                }
                extra={
                    <Button icon={<ReloadOutlined />} onClick={handleReset}>
                        重新计算
                    </Button>
                }
            >
                <Alert
                    message="使用说明"
                    description="选择年级和性别后，输入各项体测数据，点击计算按钮获得成绩评估。本计算器使用简化评分标准，仅供参考。"
                    type="info"
                    showIcon
                    style={{ marginBottom: 24 }}
                />

                {/* 学生信息选择 */}
                <Card title="📚 学生信息" size="small" style={{ marginBottom: 16 }}>
                    <Row gutter={24}>
                        <Col span={12}>
                            <Form.Item label="年级">
                                <Select
                                    placeholder="请选择年级"
                                    value={studentInfo.grade}
                                    onChange={(value) => handleStudentInfoChange('grade', value)}
                                    style={{ width: '100%' }}
                                >
                                    {GRADE_OPTIONS.map(grade => (
                                        <Option key={grade} value={grade}>{grade}</Option>
                                    ))}
                                </Select>
                            </Form.Item>
                        </Col>
                        <Col span={12}>
                            <Form.Item label="性别">
                                <Select
                                    placeholder="请选择性别"
                                    value={studentInfo.gender}
                                    onChange={(value) => handleStudentInfoChange('gender', value)}
                                    style={{ width: '100%' }}
                                >
                                    <Option value="男"><ManOutlined /> 男</Option>
                                    <Option value="女"><WomanOutlined /> 女</Option>
                                </Select>
                            </Form.Item>
                        </Col>
                    </Row>
                </Card>

                {/* 测试项目输入 */}
                {applicableItems.length > 0 ? (
                    <Card title="📝 测试数据录入" size="small" style={{ marginBottom: 16 }}>
                        <Form form={form} layout="vertical">
                            <Row gutter={24}>
                                {applicableItems.map(item => renderTestItemInput(item))}
                            </Row>
                        </Form>

                        <div style={{ textAlign: 'center', marginTop: 24 }}>
                            <Button
                                type="primary"
                                size="large"
                                icon={<CalculatorOutlined />}
                                onClick={calculateTotal}
                                style={{
                                    minWidth: 200,
                                    height: 48,
                                    fontSize: 16,
                                    background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
                                    border: 'none'
                                }}
                            >
                                计算成绩
                            </Button>
                        </div>
                    </Card>
                ) : (
                    <Result
                        icon={<UserOutlined style={{ color: '#1890ff' }} />}
                        title="请先选择年级和性别"
                        subTitle="选择后将显示对应的体测项目"
                    />
                )}

                {/* 结果展示 */}
                {renderResult()}
            </Card>
        </div>
    )
}

export default ScoreCalculator
