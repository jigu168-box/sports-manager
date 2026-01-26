import React from 'react';
import { Table, Typography, Collapse, Tag } from 'antd';
import { TrophyOutlined, StarOutlined } from '@ant-design/icons';
import { smartFormatClassName } from '../../../utils/sportsMeetUtils';

const { Title, Text } = Typography;
const { Panel } = Collapse;

const OfficialResultsReport = ({ data, sportsMeetName }) => {
    if (!data || data.length === 0) {
        return <div style={{ textAlign: 'center', padding: 40 }}>暂无已发布的最终成绩</div>;
    }

    const columns = [
        {
            title: '排名',
            dataIndex: 'rank',
            key: 'rank',
            width: 80,
            align: 'center',
            render: (rank) => (
                <span style={{ fontWeight: rank <= 3 ? 'bold' : 'normal' }}>
                    {rank === 1 && <TrophyOutlined style={{ color: '#ffd700', marginRight: 4 }} />}
                    {rank === 2 && <TrophyOutlined style={{ color: '#c0c0c0', marginRight: 4 }} />}
                    {rank === 3 && <TrophyOutlined style={{ color: '#cd7f32', marginRight: 4 }} />}
                    {rank}
                </span>
            )
        },
        { title: '运动员', dataIndex: 'student_name', key: 'name', align: 'center' },
        { title: '号码', dataIndex: 'athlete_number', key: 'number', align: 'center' },
        {
            title: '班级',
            dataIndex: 'class_name',
            key: 'class_name',
            align: 'center',
            render: (text, record) => smartFormatClassName({
                className: text,
                grade: record.grade,
                athleteNumber: record.athlete_number
            })
        },
        {
            title: '成绩',
            dataIndex: 'performance',
            key: 'performance',
            align: 'center',
            render: (text, record) => (
                <span>
                    {text}
                    {record.is_record && <Tag color="error" style={{ marginLeft: 8 }}><StarOutlined /> 破纪录</Tag>}
                </span>
            )
        },
        {
            title: '备注',
            dataIndex: 'notes',
            key: 'notes',
            align: 'center',
            render: (text) => {
                if (!text) return '-';
                // 尝试解析是否为 JSON (过滤掉 {"status":"normal"} 这种系统标记)
                try {
                    const obj = JSON.parse(text);
                    if (obj.status === 'normal' && Object.keys(obj).length === 1) return '-';
                    // 如果有其他业务备注在 JSON 里，在此处处理显示
                    return JSON.stringify(obj);
                } catch (e) {
                    // 普通文本备注
                    return text;
                }
            }
        },
    ];

    return (
        <div className="print-area">
            <div style={{ textAlign: 'center', marginBottom: 30 }}>
                <Title level={2}>{sportsMeetName || '运动会'} - 官方成绩册</Title>
                <div style={{ color: '#666' }}>生成时间: {new Date().toLocaleString()}</div>
            </div>

            {data.map((gradeGroup, gIdx) => (
                <div key={gradeGroup.grade} style={{ marginBottom: 40, pageBreakAfter: gIdx < data.length - 1 ? 'auto' : 'none' }}>
                    <div style={{
                        background: '#f5f5f5',
                        padding: '8px 16px',
                        borderLeft: '4px solid #1890ff',
                        marginBottom: 16,
                        fontSize: '18px',
                        fontWeight: 'bold'
                    }}>
                        {gradeGroup.grade}
                    </div>

                    {gradeGroup.events.map((event, eIdx) => (
                        <div key={event.event_name} style={{ marginBottom: 24, pageBreakInside: 'avoid' }}>
                            <Title level={4} style={{ borderBottom: '1px solid #eee', paddingBottom: 8 }}>
                                🏁 {event.event_name}
                            </Title>
                            <Table
                                columns={columns}
                                dataSource={event.results}
                                pagination={false}
                                bordered
                                size="small"
                                rowKey={(record) => `${record.student_name}-${record.rank}`}
                            />
                        </div>
                    ))}
                    {/* 按年级分页 */}
                    {gIdx < data.length - 1 && <div style={{ pageBreakAfter: 'always' }} />}
                </div>
            ))}
        </div>
    );
};

export default OfficialResultsReport;
