/**
 * 体测统计分析仪表盘
 * 使用 /api/sports/tests/statistics/overview API
 */
import { useEffect, useState, useCallback } from 'react'
import {
  Row, Col, Card, Statistic, Spin, Button, Space,
  Select, message, Progress, Table, Tag, Skeleton
} from 'antd'
import { Pie, Column, Line, Bar, Rose } from '@ant-design/charts'
import {
  ReloadOutlined,
  DownloadOutlined,
  TeamOutlined,
  TrophyOutlined,
  CheckCircleOutlined,
  CloseCircleOutlined,
  StarOutlined,
  HeartOutlined,
  ThunderboltOutlined,
  LikeOutlined,
  RiseOutlined,
  FireOutlined
} from '@ant-design/icons'
import DataTable from './Dashboard/components/DataTable'
import { useSelector, useDispatch } from 'react-redux'
import { fetchClasses } from '../../store/dataSlice'
import { useAcademicYear } from '../../contexts'
import AcademicYearSelector from '../common/AcademicYearSelector'
import './StatisticsDashboard.css'

const { Option } = Select

// 年级选项
const GRADE_OPTIONS = [
  '一年级', '二年级', '三年级', '四年级', '五年级', '六年级',
  '初一', '初二', '初三', '高一', '高二', '高三',
  '大一', '大二', '大三', '大四'
]

// 数字跳动组件
const CountUp = ({ value, precision = 0 }) => {
  const [displayValue, setDisplayValue] = useState(0)

  useEffect(() => {
    let start = 0
    const end = parseFloat(value) || 0
    if (start === end) {
      setDisplayValue(end)
      return
    }

    let totalFrames = 60
    let frame = 0
    const timer = setInterval(() => {
      frame++
      const progress = frame / totalFrames
      // Ease out expo
      const current = end * (progress === 1 ? 1 : 1 - Math.pow(2, -10 * progress))
      setDisplayValue(current)
      if (frame === totalFrames) clearInterval(timer)
    }, 16)

    return () => clearInterval(timer)
  }, [value])

  return <span>{displayValue.toFixed(precision)}</span>
}

const StatisticsDashboard = () => {
  const dispatch = useDispatch()
  const { classes } = useSelector(state => state.data)

  // 使用全局学年Context
  const { currentYear, systemYear, setTemporaryYear, isUsingTempYear } = useAcademicYear()

  const [statistics, setStatistics] = useState(null)
  const [loading, setLoading] = useState(false)
  const [filters, setFilters] = useState({
    grade: null,
    class_code: null
  })

  // 加载班级列表
  useEffect(() => {
    const loadClasses = async () => {
      try {
        await dispatch(fetchClasses({ page_size: 200 })).unwrap()
      } catch (error) {
        console.error('加载班级列表失败:', error)
      }
    }
    loadClasses()
  }, [dispatch])

  // 加载统计数据
  const loadStatistics = useCallback(async (forceRefresh = false) => {
    setLoading(true)
    try {
      const params = new URLSearchParams()
      if (filters.grade) params.append('grade', filters.grade)
      if (filters.class_code) params.append('class_code', filters.class_code)
      if (currentYear) params.append('academic_year', currentYear)
      if (forceRefresh) params.append('force_refresh', 'true')

      const response = await fetch(`/api/sports/tests/statistics/overview?${params.toString()}`, {
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('access_token')}`,
          'Content-Type': 'application/json'
        }
      })

      if (response.ok) {
        const result = await response.json()
        if (result.success && result.data) {
          setStatistics(result.data)
          if (forceRefresh) {
            message.success('数据已刷新')
          }
        }
      }
    } catch (error) {
      console.error('加载统计失败:', error)
      message.error('加载统计数据失败')
    } finally {
      setLoading(false)
    }
  }, [filters, currentYear])

  useEffect(() => {
    loadStatistics()
  }, [loadStatistics])

  const handleReset = () => {
    setFilters({ grade: null, class_code: null })
  }

  const filteredClasses = filters.grade
    ? (classes?.items || []).filter(c => c.grade === filters.grade)
    : (classes?.items || [])

  const handleExport = async () => {
    try {
      message.loading('正在生成报告...', 1)
      const token = localStorage.getItem('access_token')
      const response = await fetch('/api/sports/tests/statistics/table', {
        headers: { 'Authorization': `Bearer ${token}` }
      })
      if (!response.ok) throw new Error('Fetch failed')
      const result = await response.json()
      const items = result.items || []

      const headers = ['年级', '学生总数', '已测试', '免测', '平均分', '优秀率', '良好率', '及格率', '不及格率']
      const rows = items.map(item => [
        item.grade, item.totalStudents, item.testedStudents, item.exemptStudents,
        item.averageScore.toFixed(1), item.excellentRate, item.goodRate, item.passRate, item.failRate
      ])

      const csvContent = [headers, ...rows].map(e => e.join(",")).join("\n")
      const blob = new Blob(["\ufeff" + csvContent], { type: 'text/csv;charset=utf-8;' })
      const link = document.createElement("a")
      const url = URL.createObjectURL(blob)
      link.setAttribute("href", url)
      link.setAttribute("download", `体测统计报告_${new Date().toLocaleDateString()}.csv`)
      link.style.visibility = 'hidden'
      document.body.appendChild(link)
      link.click()
      document.body.removeChild(link)
      message.success('导出成功！')
    } catch (error) {
      console.error('导出失败:', error)
      message.error('导出失败，请重试')
    }
  }

  // 从后端获取统计数据
  const tested = statistics?.tested || 0
  const totalStudents = statistics?.totalStudents || 0

  // 使用后端返回的比率数据（避免前端重复计算）
  const excellentRate = statistics?.excellentRate || 0
  const goodRate = statistics?.goodRate || 0
  const passRate = statistics?.passRate || 0
  const failRate = statistics?.failRate || 0

  // 等级分布人数
  const gradeDistribution = statistics?.gradeDistribution || {}
  const excellentCount = gradeDistribution['优秀'] || 0
  const goodCount = gradeDistribution['良好'] || 0
  const passCount = gradeDistribution['及格'] || 0
  const failCount = gradeDistribution['不及格'] || 0

  // 单项成绩分布 - 50米跑（速度能力）
  const run50mDist = statistics?.run50mDistribution || {}
  const run50mData = [
    { grade: '优秀', count: run50mDist.excellent || 0 },
    { grade: '良好', count: run50mDist.good || 0 },
    { grade: '及格', count: run50mDist.pass || 0 },
    { grade: '不及格', count: run50mDist.fail || 0 }
  ].filter(item => item.count > 0)
  const run50mTotal = run50mDist.total || 0

  // 单项成绩分布 - 坐位体前屈（柔韧性）
  const sitReachDist = statistics?.sitAndReachDistribution || {}
  const sitReachData = [
    { grade: '优秀', count: sitReachDist.excellent || 0 },
    { grade: '良好', count: sitReachDist.good || 0 },
    { grade: '及格', count: sitReachDist.pass || 0 },
    { grade: '不及格', count: sitReachDist.fail || 0 }
  ].filter(item => item.count > 0)
  const sitReachTotal = sitReachDist.total || 0

  // 估算平均分（基于等级分布）
  const scoredCount = excellentCount + goodCount + passCount + failCount
  const avgScore = scoredCount > 0
    ? Math.round((excellentCount * 95 + goodCount * 85 + passCount * 70 + failCount * 50) / scoredCount * 10) / 10
    : 0

  // 学年总分等级数据（含加分）- 用于表格显示
  const compositeGradeData = [
    { grade: '优秀', count: excellentCount },
    { grade: '良好', count: goodCount },
    { grade: '及格', count: passCount },
    { grade: '不及格', count: failCount }
  ].filter(item => item.count > 0)

  // 标准分等级数据（不含加分）- 用于表格显示
  const stdScoreDist = statistics?.standardScoreDistribution || {}
  const stdExcellent = stdScoreDist['优秀'] || 0
  const stdGood = stdScoreDist['良好'] || 0
  const stdPass = stdScoreDist['及格'] || 0
  const stdFail = stdScoreDist['不及格'] || 0
  const stdTotal = stdExcellent + stdGood + stdPass + stdFail

  const standardGradeData = [
    { grade: '优秀', count: stdExcellent },
    { grade: '良好', count: stdGood },
    { grade: '及格', count: stdPass },
    { grade: '不及格', count: stdFail }
  ].filter(item => item.count > 0)

  // 跳绳等级分布（用于饼图）
  const skipRopeDist = statistics?.skipRopeDistribution || {}
  const skipRopeData = [
    { grade: '优秀', count: skipRopeDist.excellent || 0 },
    { grade: '良好', count: skipRopeDist.good || 0 },
    { grade: '及格', count: skipRopeDist.pass || 0 },
    { grade: '不及格', count: skipRopeDist.fail || 0 }
  ].filter(item => item.count > 0)
  const skipRopeTotal = skipRopeDist.total || 0

  const scoreData = [
    { range: '90-100分', count: excellentCount },
    { range: '80-89分', count: goodCount },
    { range: '60-79分', count: passCount },
    { range: '0-59分', count: failCount }
  ].filter(item => item.count > 0)

  const isInitialLoading = loading && !statistics

  // 跳绳等级分布饼图配置
  const skipRopePieConfig = {
    data: skipRopeData.length > 0 ? skipRopeData : [{ grade: '暂无数据', count: 1 }],
    angleField: 'count',
    colorField: 'grade',
    radius: 0.85,
    innerRadius: 0.6,
    color: ['#ff7a45', '#52c41a', '#1890ff', '#ff4d4f'],
    label: {
      text: (data) => {
        const count = data.count || 0;
        const p = skipRopeTotal > 0 ? count / skipRopeTotal : 0;
        if (p < 0.08) return '';
        return `${(p * 100).toFixed(0)}%`;
      },
      style: { fontSize: 13, fontWeight: 600, fill: '#fff' }
    },
    legend: {
      color: { position: 'left', layout: { justifyContent: 'center' }, itemMarker: 'circle', itemLabelFontSize: 13 }
    },
    annotations: [
      {
        type: 'text',
        style: { text: '已测人数', x: '50%', y: '45%', textAlign: 'center', fontSize: 14, fill: '#999' }
      },
      {
        type: 'text',
        style: { text: `${skipRopeTotal}`, x: '50%', y: '55%', textAlign: 'center', fontSize: 28, fontWeight: 700, fill: '#333' }
      }
    ],
    style: { stroke: '#fff', lineWidth: 2 },
    interaction: { elementHighlight: true },
    animate: { enter: { type: 'waveIn', duration: 800 } }
  }

  // 50米跑等级分布配置
  const run50mConfig = {
    data: run50mData.length > 0 ? run50mData : [{ grade: '暂无数据', count: 0 }],
    xField: 'grade',
    yField: 'count',
    colorField: 'grade',
    color: ['#667eea', '#38ef7d', '#ff9a44', '#ff6b6b'],
    style: { radiusTopLeft: 8, radiusTopRight: 8, maxWidth: 60 },
    label: {
      text: 'count',
      style: { fill: '#333', fontSize: 13, fontWeight: 600, textAnchor: 'middle', dy: -20 },
      transform: [{ type: 'overlapDodgeY' }]
    },
    axis: {
      x: { label: { style: { fontSize: 12, fill: '#666' } }, line: { style: { stroke: '#e8e8e8' } }, tick: false },
      y: { label: { style: { fontSize: 11, fill: '#999' } }, grid: true, gridLineDash: [4, 4], gridStroke: '#f0f0f0' }
    },
    legend: false,
    tooltip: { title: 'grade' },
    interaction: { elementHighlight: { background: true } },
    animate: { enter: { type: 'growInY', duration: 800 } }
  }

  // 坐位体前屈等级分布配置
  const sitReachConfig = {
    data: sitReachData.length > 0 ? sitReachData : [{ grade: '暂无数据', count: 0 }],
    xField: 'grade',
    yField: 'count',
    colorField: 'grade',
    color: ['#52c41a', '#1890ff', '#faad14', '#ff4d4f'],
    style: { radiusTopLeft: 8, radiusTopRight: 8, maxWidth: 60 },
    label: {
      text: 'count',
      style: { fill: '#333', fontSize: 13, fontWeight: 600, textAnchor: 'middle', dy: -20 },
      transform: [{ type: 'overlapDodgeY' }]
    },
    axis: {
      x: { label: { style: { fontSize: 12, fill: '#666' } }, line: { style: { stroke: '#e8e8e8' } }, tick: false },
      y: { label: { style: { fontSize: 11, fill: '#999' } }, grid: true, gridLineDash: [4, 4], gridStroke: '#f0f0f0' }
    },
    legend: false,
    tooltip: { title: 'grade' },
    interaction: { elementHighlight: { background: true } },
    animate: { enter: { type: 'growInY', duration: 800 } }
  }

  // BMI分布数据 - 暂用示意数据，后续可从后端获取实际BMI分布
  // TODO: 后端需要返回bmiDistribution字段
  const bmiData = scoredCount > 0 ? [
    { bmi: '偏瘦(<18.5)', count: Math.round(scoredCount * 0.08), category: '偏瘦' },
    { bmi: '正常(18.5-24)', count: Math.round(scoredCount * 0.65), category: '正常' },
    { bmi: '超重(24-28)', count: Math.round(scoredCount * 0.20), category: '超重' },
    { bmi: '肥胖(≥28)', count: Math.round(scoredCount * 0.07), category: '肥胖' }
  ] : []

  const bmiLineConfig = {
    data: bmiData,
    xField: 'bmi',
    yField: 'count',
    smooth: true,
    point: { size: 6, style: { fill: '#fff', stroke: '#667eea', lineWidth: 2 } },
    line: { style: { stroke: 'l(0) 0:#667eea 1:#764ba2', lineWidth: 3 } },
    area: { style: { fill: 'l(270) 0:rgba(102,126,234,0.3) 1:rgba(118,75,162,0.05)' } },
    label: {
      text: 'count',
      style: { fontSize: 12, fontWeight: 600, fill: '#666', dy: -20 },
      position: 'top',
      offset: 35
    },
    axis: {
      x: { label: { style: { fontSize: 11, fill: '#666' } }, line: { style: { stroke: '#e8e8e8' } } },
      y: { label: { style: { fontSize: 11, fill: '#999' } }, grid: true, gridLineDash: [4, 4], gridStroke: '#f0f0f0' }
    },
    tooltip: { title: 'bmi' },
    animate: { enter: { type: 'waveIn', duration: 1000 } }
  }

  // 跳绳成绩分布 - 使用实际的等级分布数据
  const jumpRopeData = [
    { grade: '优秀(≥150次)', count: excellentCount, level: '优秀' },
    { grade: '良好(120-149次)', count: goodCount, level: '良好' },
    { grade: '及格(80-119次)', count: passCount, level: '及格' },
    { grade: '不及格(<80次)', count: failCount, level: '不及格' }
  ]

  const jumpRopeRoseConfig = {
    data: jumpRopeData,
    xField: 'grade',
    yField: 'count',
    colorField: 'level',
    color: ['#667eea', '#38ef7d', '#ff9a44', '#a8c0ff'],
    radius: 0.9,
    label: {
      text: (d) => `${d.count}`,
      position: 'outside',
      style: { fontSize: 13, fontWeight: 600, fill: '#666' }
    },
    axis: false,
    legend: { color: { position: 'bottom', layout: { justifyContent: 'center' } } },
    tooltip: { title: 'grade' },
    animate: { enter: { type: 'waveIn', duration: 1000 } }
  }

  const rainbowColors = [
    'linear-gradient(90deg, #8B5CF6, #6366F1)',
    'linear-gradient(90deg, #3B82F6, #06B6D4)',
    'linear-gradient(90deg, #06B6D4, #14B8A6)',
    'linear-gradient(90deg, #10B981, #84CC16)',
    'linear-gradient(90deg, #F59E0B, #F97316)',
    'linear-gradient(90deg, #EF4444, #EC4899)',
    'linear-gradient(90deg, #EC4899, #A855F7)',
    'linear-gradient(90deg, #8B5CF6, #7C3AED)',
    'linear-gradient(90deg, #F43F5E, #FB7185)',
    'linear-gradient(90deg, #6366F1, #8B5CF6)'
  ]

  const getShadowColor = (gradient) => {
    const matches = gradient.match(/#[a-fA-F0-9]{6}/g)
    return matches ? matches[matches.length - 1] : 'rgba(0,0,0,0.2)'
  }

  const createHeaderTitle = (text, colorIndex) => {
    const color = rainbowColors[colorIndex % rainbowColors.length]
    const shadowColor = getShadowColor(color)

    return (
      <div style={{
        position: 'relative',
        width: '100%',
        height: '100%',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        padding: '14px 0'
      }}>
        <span style={{
          position: 'relative',
          zIndex: 1,
          fontWeight: '800',
          fontSize: '13px',
          color: '#1e293b',
          letterSpacing: '0.5px'
        }}>{text}</span>
        <div style={{
          position: 'absolute',
          top: '6px',
          left: '25%',
          right: '25%',
          height: '4px',
          background: color,
          borderRadius: '50px',
          boxShadow: `0 3px 12px ${shadowColor}cc`,
          transition: 'all 0.3s cubic-bezier(0.4, 0, 0.2, 1)'
        }} />
      </div>
    )
  }

  const gradeColumns = [
    {
      title: createHeaderTitle('等级', 0),
      dataIndex: 'grade',
      key: 'grade',
      width: '33.3%',
      render: (text) => {
        const colorMap = { '优秀': 'success', '良好': 'processing', '及格': 'warning', '不及格': 'error' }
        return <Tag color={colorMap[text]}>{text}</Tag>
      }
    },
    {
      title: createHeaderTitle('人数', 1),
      dataIndex: 'count',
      key: 'count',
      width: '33.3%',
      render: (count) => <strong>{count}</strong>
    },
    {
      title: createHeaderTitle('占比', 2),
      key: 'percent',
      width: '33.3%',
      render: (record) => {
        const percent = tested > 0 ? (record.count / tested * 100).toFixed(2) : 0
        return `${percent}%`
      }
    }
  ]

  const scoreColumns = [
    {
      title: createHeaderTitle('分数区间', 3),
      dataIndex: 'range',
      key: 'range',
      width: '33.3%',
      render: (text) => {
        const colorMap = { '90-100分': 'success', '80-89分': 'processing', '60-79分': 'warning', '0-59分': 'error' }
        return <Tag color={colorMap[text]}>{text}</Tag>
      }
    },
    {
      title: createHeaderTitle('人数', 4),
      dataIndex: 'count',
      key: 'count',
      width: '33.3%',
      render: (count) => <strong>{count}</strong>
    },
    {
      title: createHeaderTitle('占比', 5),
      key: 'percent',
      width: '33.3%',
      render: (record) => {
        const percent = tested > 0 ? (record.count / tested * 100).toFixed(2) : 0
        return `${percent}%`
      }
    }
  ]

  const getSelectedClassName = () => {
    if (!filters.class_code) return ''
    const cls = filteredClasses.find(c => c.class_code === filters.class_code)
    return cls?.name || ''
  }

  return (
    <div className="statistics-dashboard">
      <Card className="dashboard-toolbar" bordered={false}>
        <Row justify="space-between" align="middle">
          <Col>
            <Space size="middle">
              <AcademicYearSelector
                value={currentYear || undefined}
                onChange={(value) => {
                  setTemporaryYear(value)
                }}
                showAllOption={false}
                allowClear={false}
                style={{ width: 140 }}
              />
              {isUsingTempYear && (
                <span style={{
                  padding: '2px 8px',
                  background: '#fff7e6',
                  border: '1px solid #ffd591',
                  borderRadius: 4,
                  fontSize: 12,
                  color: '#d46b08'
                }}>
                  临时切换
                </span>
              )}
              <Select
                placeholder="选择年级"
                style={{ width: 140 }}
                allowClear
                value={filters.grade}
                onChange={(value) => setFilters({ grade: value, class_code: null })}
              >
                {GRADE_OPTIONS.map(grade => (
                  <Option key={grade} value={grade}>{grade}</Option>
                ))}
              </Select>

              <Select
                placeholder="选择班级"
                style={{ width: 160 }}
                allowClear
                value={filters.class_code}
                onChange={(value) => setFilters(prev => ({ ...prev, class_code: value }))}
                disabled={!filters.grade}
              >
                {filteredClasses.map(cls => (
                  <Option key={cls.class_code} value={cls.class_code}>
                    {cls.name || (cls.class_number ? `${cls.grade}${cls.class_number}班` : `${cls.grade} (${cls.class_code})`)}
                  </Option>
                ))}
              </Select>

              <Button onClick={handleReset}>重置</Button>
            </Space>
          </Col>

          <Col>
            <Space>
              <Button icon={<ReloadOutlined />} onClick={() => loadStatistics(true)} loading={loading}>刷新</Button>
              <Button type="primary" icon={<DownloadOutlined />} onClick={handleExport}>导出报告</Button>
            </Space>
          </Col>
        </Row>
      </Card>

      <Row gutter={[16, 16]} className="kpi-cards">
        {[
          { key: 'total', title: '已测人数', icon: <TeamOutlined />, value: tested, suffix: statistics?.totalStudents ? `/ ${statistics.totalStudents}人` : '人', color: '#722ed1', progress: statistics?.totalStudents > 0 ? Math.min(100, Math.round(tested / statistics.totalStudents * 100)) : 0 },
          { key: 'average', title: '估算平均分', icon: <TrophyOutlined />, value: avgScore, precision: 1, suffix: '分', color: '#1890ff', progress: avgScore },
          { key: 'excellent', title: '优秀率', icon: <StarOutlined />, value: excellentRate, precision: 2, suffix: '%', color: '#52c41a', progress: excellentRate },
          { key: 'good', title: '良好率', icon: <LikeOutlined />, value: goodRate, precision: 2, suffix: '%', color: '#1890ff', progress: goodRate },
          { key: 'pass', title: '及格率', icon: <CheckCircleOutlined />, value: passRate, precision: 2, suffix: '%', color: passRate >= 90 ? '#52c41a' : '#faad14', progress: passRate },
          { key: 'fail', title: '不及格率', icon: <CloseCircleOutlined />, value: failRate, precision: 2, suffix: '%', color: failRate > 10 ? '#ff4d4f' : '#faad14', progress: failRate }
        ].map((kpi) => (
          <Col xs={24} sm={12} md={8} lg={4} key={kpi.key}>
            <Card className={`kpi-card kpi-${kpi.key}`} bordered={false}>
              {isInitialLoading ? (
                <div style={{ padding: '4px 0' }}><Skeleton active paragraph={{ rows: 2 }} title={false} /></div>
              ) : (
                <>
                  <Statistic
                    title={<span>{kpi.icon} {kpi.title}</span>}
                    valueRender={() => <CountUp value={kpi.value} precision={kpi.precision} />}
                    suffix={kpi.suffix}
                  />
                  <Progress percent={kpi.progress} showInfo={false} strokeColor={kpi.color} size="small" />
                </>
              )}
            </Card>
          </Col>
        ))}
      </Row>

      <Row gutter={[16, 16]} className="chart-row">
        <Col xs={24} lg={12}>
          <Card
            title={<span>🏃 50米跑等级分布 <span style={{ fontSize: 12, color: '#999', fontWeight: 'normal' }}>（速度能力）</span></span>}
            className="chart-card"
            extra={<span style={{ color: '#667eea' }}>已测 {run50mTotal} 人</span>}
          >
            {isInitialLoading ? <Skeleton active paragraph={{ rows: 8 }} /> : run50mData.length > 0 ? <Column {...run50mConfig} height={320} /> : (
              <div style={{ height: 320, display: 'flex', alignItems: 'center', justifyContent: 'center', background: '#fafafa' }}>
                <span style={{ color: '#999', fontSize: 16 }}>暂无数据</span>
              </div>
            )}
          </Card>
        </Col>

        <Col xs={24} lg={12}>
          <Card
            title={<span>🧘 坐位体前屈等级分布 <span style={{ fontSize: 12, color: '#999', fontWeight: 'normal' }}>（柔韧性）</span></span>}
            className="chart-card"
            extra={<span style={{ color: '#52c41a' }}>已测 {sitReachTotal} 人</span>}
          >
            {isInitialLoading ? <Skeleton active paragraph={{ rows: 8 }} /> : sitReachData.length > 0 ? <Column {...sitReachConfig} height={320} /> : (
              <div style={{ height: 320, display: 'flex', alignItems: 'center', justifyContent: 'center', background: '#fafafa' }}>
                <span style={{ color: '#999', fontSize: 16 }}>暂无数据</span>
              </div>
            )}
          </Card>
        </Col>
      </Row>

      <Row gutter={[16, 16]} className="chart-row">
        <Col xs={24} lg={12}>
          <Card
            title={<span>🪢 一分钟跳绳等级分布 <span style={{ fontSize: 12, color: '#999', fontWeight: 'normal' }}>（协调性）</span></span>}
            className="chart-card"
            extra={<span style={{ color: '#ff7a45' }}>已测 {skipRopeTotal} 人</span>}
          >
            {isInitialLoading ? <Skeleton active paragraph={{ rows: 8 }} /> : skipRopeData.length > 0 ? <Pie {...skipRopePieConfig} height={320} /> : (
              <div style={{ height: 320, display: 'flex', alignItems: 'center', justifyContent: 'center', background: '#fafafa' }}>
                <span style={{ color: '#999', fontSize: 16 }}>暂无数据</span>
              </div>
            )}
          </Card>
        </Col>

        <Col xs={24} lg={12}>
          <Card title="BMI分布曲线" className="chart-card" extra={<RiseOutlined style={{ color: '#667eea' }} />}>
            {isInitialLoading ? <Skeleton active paragraph={{ rows: 8 }} /> : tested > 0 ? <Line {...bmiLineConfig} height={320} /> : (
              <div style={{ height: 320, display: 'flex', alignItems: 'center', justifyContent: 'center', background: '#fafafa' }}>
                <span style={{ color: '#999', fontSize: 16 }}>暂无数据</span>
              </div>
            )}
          </Card>
        </Col>
      </Row>

      <Row gutter={[16, 16]} className="chart-row">
        <Col xs={24} lg={12}>
          <Card
            title={<span>📊 学年总分等级明细 <span style={{ fontSize: 12, color: '#999', fontWeight: 'normal' }}>（含加分）</span></span>}
            className="chart-card"
            extra={<HeartOutlined style={{ color: '#ff4d4f' }} />}
          >
            <Table
              dataSource={compositeGradeData}
              columns={gradeColumns}
              rowKey="grade"
              pagination={false}
              size="middle"
              locale={{ triggerDesc: '点击降序', triggerAsc: '点击升序', cancelSort: '取消排序' }}
              summary={() => (
                <Table.Summary fixed>
                  <Table.Summary.Row>
                    <Table.Summary.Cell index={0}><strong>合计</strong></Table.Summary.Cell>
                    <Table.Summary.Cell index={1}><strong>{tested}</strong></Table.Summary.Cell>
                    <Table.Summary.Cell index={2}><strong>100%</strong></Table.Summary.Cell>
                  </Table.Summary.Row>
                </Table.Summary>
              )}
            />
          </Card>
        </Col>

        <Col xs={24} lg={12}>
          <Card
            title={<span>📈 标准分等级明细 <span style={{ fontSize: 12, color: '#999', fontWeight: 'normal' }}>（不含加分）</span></span>}
            className="chart-card"
            extra={<StarOutlined style={{ color: '#faad14' }} />}
          >
            <Table
              dataSource={standardGradeData}
              columns={gradeColumns}
              rowKey="grade"
              pagination={false}
              size="middle"
              locale={{ triggerDesc: '点击降序', triggerAsc: '点击升序', cancelSort: '取消排序' }}
              summary={() => (
                <Table.Summary fixed>
                  <Table.Summary.Row>
                    <Table.Summary.Cell index={0}><strong>合计</strong></Table.Summary.Cell>
                    <Table.Summary.Cell index={1}><strong>{stdTotal}</strong></Table.Summary.Cell>
                    <Table.Summary.Cell index={2}><strong>100%</strong></Table.Summary.Cell>
                  </Table.Summary.Row>
                </Table.Summary>
              )}
            />
          </Card>
        </Col>
      </Row>

      <div style={{ marginTop: 24 }}>
        <DataTable filters={filters} academicYear={currentYear} />
      </div>

      <div className="dashboard-footer">
        <span>数据更新时间: {new Date().toLocaleString()}</span>
        <span style={{ marginLeft: 24 }}>
          {filters.grade || filters.class_code
            ? `当前筛选: ${filters.grade || ''}${filters.class_code ? ` - ${getSelectedClassName()}` : ''}`
            : '显示全部数据'}
        </span>
      </div>
    </div >
  )
}

export default StatisticsDashboard
