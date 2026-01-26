import React from 'react';
import { Card, List, Empty, Typography, Timeline, Badge } from 'antd';
import { ClockCircleOutlined, EnvironmentOutlined, SendOutlined } from '@ant-design/icons';

const { Text } = Typography;

const CurrentSchedule = ({ data, loading }) => {
    const ongoing = data?.ongoing || [];
    const upcoming = data?.upcoming || [];

    return (
        <Card
            className="db-card"
            loading={loading}
            bodyStyle={{ padding: 0 }}
            style={{ height: '100%', overflow: 'hidden' }}
        >
            <div style={{ padding: '16px 20px', borderBottom: '1px solid rgba(0, 242, 255, 0.1)', background: 'rgba(255, 255, 255, 0.02)' }}>
                <Text className="db-statistic-title" style={{ letterSpacing: '2px' }}>⏱️ 赛事进程监控 (实时追踪)</Text>
            </div>

            <div style={{ padding: '24px', overflowY: 'auto', maxHeight: '420px' }}>
                {/* 正在进行 */}
                <div style={{ marginBottom: 32 }}>
                    <div style={{ display: 'flex', alignItems: 'center', marginBottom: 16 }}>
                        <div className="pulse-dot" style={{ marginRight: 10 }}></div>
                        <Text style={{ color: '#00f2ff', fontWeight: 'bold', fontSize: '14px' }}>进行中项目</Text>
                    </div>

                    {ongoing.length > 0 ? (
                        <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
                            {ongoing.map((item, index) => (
                                <div key={index} className="neon-border" style={{
                                    padding: '12px 16px',
                                    background: 'rgba(0, 242, 255, 0.05)',
                                    borderLeft: '4px solid #00f2ff',
                                    borderRadius: '0 8px 8px 0'
                                }}>
                                    <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 4 }}>
                                        <Text style={{ color: '#fff', fontSize: '15px', fontWeight: 'bold' }}>{item.event_name}</Text>
                                        <Badge status="processing" color="#00f2ff" text={<span style={{ color: '#00f2ff', fontSize: '11px' }}>直播中</span>} />
                                    </div>
                                    <div style={{ fontSize: '12px', color: '#a0a0c0' }}>
                                        <EnvironmentOutlined /> {item.venue} // {item.group_name}
                                    </div>
                                </div>
                            ))}
                        </div>
                    ) : (
                        <div style={{ padding: '20px', textAlign: 'center', background: 'rgba(255,255,255,0.02)', borderRadius: 8 }}>
                            <Text style={{ color: '#555' }}>暂无正在进行的比赛项目</Text>
                        </div>
                    )}
                </div>

                {/* 即将开始 */}
                <div>
                    <div style={{ display: 'flex', alignItems: 'center', marginBottom: 16 }}>
                        <SendOutlined style={{ color: '#1890ff', marginRight: 10 }} />
                        <Text style={{ color: '#1890ff', fontWeight: 'bold', fontSize: '14px' }}>即将开始 (后续 3 项)</Text>
                    </div>

                    <Timeline
                        pending={upcoming.length > 3 ? "正在连接后续赛程数据..." : false}
                        style={{ paddingLeft: '4px' }}
                    >
                        {upcoming.map((item, index) => (
                            <Timeline.Item key={index} color="#00f2ff">
                                <div style={{ marginBottom: 0 }}>
                                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                                        <Text style={{ color: '#e0e0ff', fontSize: '14px', fontWeight: 'bold' }}>{item.event_name}</Text>
                                        <Text style={{ color: '#00f2ff', fontSize: '12px', fontFamily: 'monospace' }}>
                                            <ClockCircleOutlined /> {item.time}
                                        </Text>
                                    </div>
                                    <Text style={{ color: '#888', fontSize: '11px' }}>{item.venue} - {item.round_name}</Text>
                                </div>
                            </Timeline.Item>
                        ))}
                    </Timeline>
                </div>
            </div>
        </Card>
    );
};

export default CurrentSchedule;
