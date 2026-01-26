import React from 'react';
import { Card, Row, Col, Statistic, Typography } from 'antd';
import { TrophyOutlined, TeamOutlined, RocketOutlined, FireOutlined } from '@ant-design/icons';

const { Text } = Typography;

const OverviewCards = ({ data, loading }) => {
    const cardItems = [
        {
            title: '参赛人数',
            value: data?.total_participants || 0,
            icon: <TeamOutlined style={{ color: '#00f2ff', fontSize: '24px' }} />,
            color: '#00f2ff'
        },
        {
            title: '项目进度',
            value: data?.finished_events || 0,
            suffix: `/ ${data?.total_events || 0}`,
            icon: <RocketOutlined style={{ color: '#1890ff', fontSize: '24px' }} />,
            color: '#1890ff'
        },
        {
            title: '金牌产生',
            value: data?.gold_medals || 0,
            icon: <TrophyOutlined style={{ color: '#ffaa00', fontSize: '24px' }} />,
            color: '#ffaa00'
        },
        {
            title: '打破纪录',
            value: data?.records_broken || 0,
            icon: <FireOutlined style={{ color: '#ff0055', fontSize: '24px' }} />,
            color: '#ff0055'
        }
    ];

    return (
        <Row gutter={[24, 24]}>
            {cardItems.map((item, index) => (
                <Col xs={24} sm={12} md={6} key={index}>
                    <Card className="db-card neon-border" loading={loading} bodyStyle={{ padding: '24px' }}>
                        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                            <div>
                                <Text className="db-statistic-title" style={{ display: 'block', marginBottom: 8 }}>{item.title}</Text>
                                <Statistic
                                    value={item.value}
                                    suffix={item.suffix}
                                    valueStyle={{ color: item.color, fontWeight: 'bold', fontSize: '28px', fontFamily: 'monospace' }}
                                />
                            </div>
                            <div style={{
                                background: `rgba(${parseInt(item.color.slice(1, 3), 16)}, ${parseInt(item.color.slice(3, 5), 16)}, ${parseInt(item.color.slice(5, 7), 16)}, 0.1)`,
                                padding: '16px',
                                borderRadius: '50%',
                                boxShadow: `0 0 15px ${item.color}33`
                            }}>
                                {item.icon}
                            </div>
                        </div>
                    </Card>
                </Col>
            ))}
        </Row>
    );
};

export default OverviewCards;
