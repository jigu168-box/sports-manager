import React from 'react';
import { Card, List, Typography, Badge } from 'antd';
import { TrophyOutlined } from '@ant-design/icons';

const { Text } = Typography;

const RecentResults = ({ data, loading }) => {
    return (
        <Card
            className="db-card"
            loading={loading}
            bodyStyle={{ padding: 0 }}
            style={{ height: '100%', position: 'relative', overflow: 'hidden' }}
        >
            <div className="scan-line"></div>
            <div style={{ padding: '16px 20px', borderBottom: '1px solid rgba(0, 242, 255, 0.1)', background: 'rgba(255, 255, 255, 0.02)' }}>
                <Text className="db-statistic-title" style={{ letterSpacing: '2px' }}>📡 赛事即时战报 (最新结算)</Text>
            </div>

            <List
                style={{ padding: '0 20px', overflowY: 'auto', maxHeight: '420px' }}
                dataSource={data}
                renderItem={item => (
                    <List.Item key={item.event_id} style={{ borderBottom: '1px dashed rgba(255, 255, 255, 0.05)', padding: '20px 0' }}>
                        <div style={{ width: '100%' }}>
                            <div style={{ marginBottom: 12, display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                                <Badge status="processing" color="#00f2ff" text={
                                    <Text style={{ fontSize: '16px', color: '#00f2ff', fontWeight: 'bold' }}>{item.event_name}</Text>
                                } />
                                <Text style={{ fontSize: '11px', color: '#a0a0c0', background: 'rgba(255,255,255,0.05)', padding: '2px 8px', borderRadius: '10px' }}>
                                    {item.finished_at} 已完赛
                                </Text>
                            </div>

                            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '12px' }}>
                                {(item.winners || []).slice(0, 3).map((winner) => {
                                    const colors = { 1: '#ffaa00', 2: '#d9d9d9', 3: '#d48806' };
                                    const glows = { 1: '0 0 10px rgba(255, 170, 0, 0.3)', 2: 'none', 3: 'none' };

                                    return (
                                        <div key={winner.rank} style={{
                                            padding: '8px',
                                            background: winner.rank === 1 ? 'rgba(255, 170, 0, 0.05)' : 'rgba(255, 255, 255, 0.02)',
                                            border: `1px solid ${winner.rank === 1 ? 'rgba(255, 170, 0, 0.2)' : 'rgba(255, 255, 255, 0.05)'}`,
                                            borderRadius: 8,
                                            textAlign: 'center',
                                            boxShadow: glows[winner.rank]
                                        }}>
                                            <div style={{ color: colors[winner.rank], fontSize: '10px', marginBottom: 4 }}>
                                                {winner.rank === 1 && <TrophyOutlined />} 第 {winner.rank} 名
                                            </div>
                                            <div style={{ fontWeight: 'bold', fontSize: '13px', color: '#fff', marginBottom: 2 }}>{winner.name}</div>
                                            <div style={{ fontSize: '10px', color: '#a0a0c0' }}>{winner.class}</div>
                                            <div style={{ fontSize: '11px', color: '#00f2ff', marginTop: 4, fontFamily: 'monospace' }}>{winner.performance}</div>
                                        </div>
                                    );
                                })}
                            </div>
                        </div>
                    </List.Item>
                )}
            />
            {(!data || data.length === 0) && !loading && (
                <div style={{ textAlign: 'center', padding: '40px', opacity: 0.5 }}>
                    <Text style={{ color: '#a0a0c0' }}>等待今日赛事结算数据...</Text>
                </div>
            )}
        </Card>
    );
};

export default RecentResults;
