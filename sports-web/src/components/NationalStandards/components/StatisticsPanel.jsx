/**
 * 统计面板组件
 * 显示国家标准的总体统计信息
 */

import { Row, Col, Card, Statistic, Divider } from 'antd'
import {
    DatabaseOutlined,
    ManOutlined,
    WomanOutlined,
    AppstoreOutlined
} from '@ant-design/icons'
import '../NationalStandards.css'

const StatisticsPanel = ({ statistics, currentFilters, currentCount }) => {
    if (!statistics) return null

    const { total, byGrade } = statistics
    const currentGradeData = byGrade[currentFilters.grade] || { total: 0, male: 0, female: 0 }

    return (
        <div style={{ marginBottom: 24 }}>
            <Row gutter={16}>
                <Col span={6}>
                    <Card className="kpi-card kpi-green">
                        <Statistic
                            title={<span><DatabaseOutlined /> 总评分标准数</span>}
                            value={total}
                            valueStyle={{ color: '#10B981', fontWeight: 'bold' }}
                            suffix="条"
                        />
                    </Card>
                </Col>

                <Col span={6}>
                    <Card className="kpi-card kpi-blue">
                        <Statistic
                            title={<span><AppstoreOutlined /> 当前年级标准</span>}
                            value={currentGradeData.total}
                            valueStyle={{ color: '#3B82F6', fontWeight: 'bold' }}
                            suffix="条"
                        />
                    </Card>
                </Col>

                <Col span={6}>
                    <Card className="kpi-card kpi-orange">
                        <Statistic
                            title={<span><ManOutlined /> 男生标准</span>}
                            value={currentGradeData.male}
                            valueStyle={{ color: '#F59E0B', fontWeight: 'bold' }}
                            suffix="条"
                        />
                    </Card>
                </Col>

                <Col span={6}>
                    <Card className="kpi-card kpi-red">
                        <Statistic
                            title={<span><WomanOutlined /> 女生标准</span>}
                            value={currentGradeData.female}
                            valueStyle={{ color: '#EF4444', fontWeight: 'bold' }}
                            suffix="条"
                        />
                    </Card>
                </Col>
            </Row>

            <Divider dashed style={{ margin: '16px 0' }} />

            <div style={{ display: 'flex', justifyContent: 'flex-end', color: '#8c8c8c', fontSize: '13px' }}>
                <span>当前筛选结果: <strong>{currentCount}</strong> 条评分条目</span>
            </div>
        </div>
    )
}

export default StatisticsPanel
