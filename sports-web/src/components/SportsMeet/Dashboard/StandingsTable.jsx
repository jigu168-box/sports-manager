import React from 'react';
import { Card, Table, Typography } from 'antd';
import { CrownOutlined } from '@ant-design/icons';
import { smartFormatClassName } from '../../../utils/sportsMeetUtils';

const { Text } = Typography;

const StandingsTable = ({ data, loading }) => {
    const columns = [
        {
            title: '排名',
            dataIndex: 'rank',
            key: 'rank',
            width: 80,
            align: 'center',
            render: (rank) => {
                const colors = ['#ff4d4f', '#ffaa00', '#ffec3d'];
                if (rank <= 3) {
                    return (
                        <div style={{ position: 'relative', display: 'inline-block' }}>
                            <CrownOutlined style={{ color: colors[rank - 1], fontSize: '20px' }} />
                            <div style={{ fontSize: '12px', fontWeight: 'bold', color: '#fff', marginTop: -4 }}>{rank}</div>
                        </div>
                    );
                }
                return <Text style={{ color: '#a0a0c0', fontFamily: 'monospace' }}>{rank.toString().padStart(2, '0')}</Text>;
            }
        },
        {
            title: '班级名称',
            dataIndex: 'name',
            key: 'name',
            render: (text, record) => (
                <Text style={{
                    color: record.rank <= 3 ? '#00f2ff' : '#e0e0ff',
                    fontWeight: record.rank <= 3 ? 'bold' : 'normal',
                    fontSize: record.rank <= 3 ? '15px' : '14px'
                }}>
                    {smartFormatClassName({
                        className: text,
                        grade: record.grade,
                        classCode: record.class_code
                    })}
                </Text>
            )
        },
        {
            title: '金/银/铜',
            key: 'medals',
            align: 'center',
            render: (_, record) => (
                <div style={{ display: 'flex', gap: '8px', justifyContent: 'center' }}>
                    <span style={{ color: '#ffec3d' }}>{record.medals?.gold || 0}</span>
                    <span style={{ color: '#d9d9d9' }}>{record.medals?.silver || 0}</span>
                    <span style={{ color: '#d48806' }}>{record.medals?.bronze || 0}</span>
                </div>
            )
        },
        {
            title: '总积分',
            dataIndex: 'total_points',
            key: 'total_points',
            align: 'right',
            render: (val, record) => (
                <span style={{
                    fontSize: '18px',
                    color: record.rank <= 3 ? '#00f2ff' : '#1890ff',
                    fontWeight: 'bold',
                    fontFamily: 'monospace',
                    textShadow: record.rank <= 3 ? '0 0 10px rgba(0, 242, 255, 0.5)' : 'none'
                }}>
                    {val}
                </span>
            )
        }
    ];

    return (
        <Card
            className="db-card"
            loading={loading}
            bodyStyle={{ padding: 0 }}
            style={{ height: '100%', overflow: 'hidden' }}
        >
            <div style={{ padding: '16px 20px', borderBottom: '1px solid rgba(0, 242, 255, 0.1)', background: 'rgba(255, 255, 255, 0.02)' }}>
                <Text className="db-statistic-title" style={{ letterSpacing: '2px' }}>📊 实时积分榜单 (实时更新)</Text>
            </div>
            <Table
                className="db-table"
                dataSource={data}
                columns={columns}
                rowKey="rank"
                pagination={false}
                size="small"
                scroll={{ y: 380 }}
            />
        </Card>
    );
};

export default StandingsTable;
