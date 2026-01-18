import React, { useMemo } from 'react';
import { Card, Row, Col, Typography, Space, Divider } from 'antd';
import CyberGauge from '../../../common/CyberGauge';

const { Text, Title } = Typography;

const GradeGauge = ({ grade, percent, tested, total }) => (
    <div style={{ textAlign: 'center', marginBottom: 16 }}>
        <CyberGauge
            percent={percent}
            size={100}
            title={grade}
            subTitle={`${tested}/${total}`}
            gapDegree={90}
        />
    </div>
);

const ProgressGauges = ({ statistics }) => {
    const { summary = {}, classProgress = [], gradeProgress = [] } = statistics;
    const totalStudents = summary.totalStudents || 0;
    const testedStudents = summary.testedStudents || 0;

    const completionRate = totalStudents > 0
        ? Math.round((testedStudents / totalStudents) * 100)
        : 0;

    // Use backend aggregated grade progress if available, otherwise aggregate safely
    const gradeStats = useMemo(() => {
        if (gradeProgress && gradeProgress.length > 0) {
            return gradeProgress;
        }

        // Fallback aggregation (only if backend update hasn't propagated)
        const gradeOrder = ['一年级', '二年级', '三年级', '四年级', '五年级', '六年级', '七年级', '八年级', '九年级', '高一', '高二', '高三'];
        const stats = {};

        classProgress.forEach(cls => {
            if (!stats[cls.grade]) {
                stats[cls.grade] = { total: 0, tested: 0 };
            }
            stats[cls.grade].total += cls.totalStudents || 0;
            stats[cls.grade].tested += cls.testedStudents || 0;
        });

        return Object.entries(stats)
            .map(([grade, data]) => ({
                grade,
                ...data,
                percent: data.total > 0 ? Math.round((data.tested / data.total) * 100) : 0
            }))
            .sort((a, b) => gradeOrder.indexOf(a.grade) - gradeOrder.indexOf(b.grade));
    }, [classProgress, gradeProgress]);

    return (
        <Card className="kpi-card kpi-blue">
            <Row gutter={24} align="middle">
                {/* Left: Overall Total */}
                <Col xs={24} md={8} lg={6} style={{ borderRight: '1px solid #f0f0f0' }}>
                    <Space orientation="vertical" size="middle" style={{ width: '100%', textAlign: 'center' }}>
                        <div>
                            <Title level={4} style={{ margin: 0 }}>体测总完成度</Title>
                            <Text type="secondary">全校进度</Text>
                        </div>

                        <CyberGauge
                            percent={completionRate}
                            size={180}
                            gapDegree={60}
                            title="全校"
                        />

                        <Space size="large" separator={<Divider orientation="vertical" />}>
                            <div>
                                <div style={{ fontSize: 12, color: '#8c8c8c' }}>应测</div>
                                <div style={{ fontSize: 16, fontWeight: 'bold' }}>{totalStudents}</div>
                            </div>
                            <div>
                                <div style={{ fontSize: 12, color: '#8c8c8c' }}>已测</div>
                                <div style={{ fontSize: 16, fontWeight: 'bold' }}>{testedStudents}</div>
                            </div>
                        </Space>
                    </Space>
                </Col>

                {/* Right: Grade Breakdown Grid */}
                <Col xs={24} md={16} lg={18}>
                    <div style={{ paddingLeft: 16 }}>
                        <div style={{ marginBottom: 16 }}>
                            <Text strong>各年级完成情况</Text>
                        </div>
                        {gradeStats.length > 0 ? (
                            <Row gutter={[16, 0]}>
                                {gradeStats.map(item => (
                                    <Col span={8} key={item.grade} style={{ display: 'flex', justifyContent: 'center' }}>
                                        <GradeGauge {...item} />
                                    </Col>
                                ))}
                            </Row>
                        ) : (
                            <div style={{ textAlign: 'center', padding: '20px 0', color: '#999' }}>暂无年级数据</div>
                        )}
                    </div>
                </Col>
            </Row>
        </Card>
    );
};

export default ProgressGauges;
