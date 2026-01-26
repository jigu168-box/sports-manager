import React from 'react';
import { Table, Input, Select, Tag, Typography } from 'antd';

const { Text } = Typography;
const { Option } = Select;

const ResultEntryTable = ({ data, loading, onChange, eventType = 'track' }) => {
    // Helper to check if event type implies field event logic
    // For simplicity, we accept eventType prop, but we can also infer from data if needed.
    // 'field' events show attempts. 'track' events show single result.
    const isField = eventType === 'field';

    const getColumns = () => {
        const baseColumns = [
            {
                title: '组/道',
                dataIndex: 'lane', // Assuming data has lane assignment
                key: 'lane',
                width: 85,
                render: (val, record) => <Tag color="blue">{val || record.lane_number || '-'}</Tag>
            },
            {
                title: '号码',
                dataIndex: 'athlete_number',
                key: 'bib',
                width: 90,
                align: 'center',
                render: (text) => <Text strong>{text || '-'}</Text>
            },
            {
                title: '姓名',
                dataIndex: 'student_name',
                key: 'name',
                width: 120,
                align: 'center',
            },
            {
                title: '班级',
                dataIndex: 'class_name',
                key: 'class_name',
                width: 120,
                align: 'center',
            },
            {
                title: '状态',
                key: 'status',
                width: 140,
                align: 'center',
                render: (_, record) => {
                    // 审核状态标签 - 特别显示争议和废弃状态
                    const auditStatus = record.status;
                    let auditTag = null;
                    if (auditStatus === 'disputed') {
                        auditTag = <Tag color="orange" style={{ marginBottom: 4 }}>有争议</Tag>;
                    } else if (auditStatus === 'invalid') {
                        auditTag = <Tag color="default" style={{ marginBottom: 4 }}>已废弃</Tag>;
                    } else if (auditStatus === 'provisional') {
                        auditTag = <Tag color="blue" style={{ marginBottom: 4 }}>待审核</Tag>;
                    } else if (auditStatus === 'verified') {
                        auditTag = <Tag color="cyan" style={{ marginBottom: 4 }}>已核实</Tag>;
                    } else if (auditStatus === 'confirmed') {
                        auditTag = <Tag color="green" style={{ marginBottom: 4 }}>已发布</Tag>;
                    }

                    // 成绩状态：正常/DNS/DNF/DQ
                    const isDisq = record.is_disqualified;
                    const statusValue = isDisq ? 'dq' : 'normal';

                    return (
                        <div>
                            {auditTag}
                            <Select
                                value={statusValue}
                                size="small"
                                onChange={(val) => onChange(record.registration_id, 'is_disqualified', val === 'dq')}
                                style={{ width: '100%' }}
                            >
                                <Option value="normal">正常</Option>
                                <Option value="dns">缺席 (DNS)</Option>
                                <Option value="dnf">未完赛 (DNF)</Option>
                                <Option value="dq">取消资格 (DQ)</Option>
                            </Select>
                        </div>
                    );
                }
            }
        ];

        if (isField) {
            // Field Event Columns: Attempt 1, 2, 3 + Best
            return [
                ...baseColumns,
                {
                    title: '第一次',
                    key: 'att1',
                    width: 100,
                    align: 'center',
                    render: (_, record) => (
                        <Input
                            size="small"
                            value={record.attempts?.[0] || ''}
                            onChange={(e) => handleAttemptChange(record, 0, e.target.value)}
                            disabled={record.status && record.status !== 'normal'}
                        />
                    )
                },
                {
                    title: '第二次',
                    key: 'att2',
                    width: 100,
                    align: 'center',
                    render: (_, record) => (
                        <Input
                            size="small"
                            value={record.attempts?.[1] || ''}
                            onChange={(e) => handleAttemptChange(record, 1, e.target.value)}
                            disabled={record.status && record.status !== 'normal'}
                        />
                    )
                },
                {
                    title: '第三次',
                    key: 'att3',
                    width: 100,
                    align: 'center',
                    render: (_, record) => (
                        <Input
                            size="small"
                            value={record.attempts?.[2] || ''}
                            onChange={(e) => handleAttemptChange(record, 2, e.target.value)}
                            disabled={record.status && record.status !== 'normal'}
                        />
                    )
                },
                {
                    title: '最佳成绩',
                    key: 'best',
                    width: 100,
                    align: 'center',
                    render: (_, record) => <Text strong>{record.score_value || '-'}</Text>
                }
            ];
        } else {
            // Track Event Columns: Single Result
            return [
                ...baseColumns,
                {
                    title: '成绩',
                    key: 'result',
                    width: 150,
                    align: 'center',
                    render: (_, record) => (
                        <Input
                            placeholder="如 12.34"
                            value={record.score_value || record.performance || ''}
                            onChange={(e) => onChange(record.registration_id, 'score_value', e.target.value)}
                            disabled={record.is_disqualified}
                        />
                    )
                }
            ];
        }
    };

    const handleAttemptChange = (record, index, value) => {
        // Construct new attempts array
        const currentAttempts = [...(record.attempts || ['', '', ''])];
        currentAttempts[index] = value;

        // Calculate best (simple max for now, assumes numeric)
        // Note: In real app, 'X' means fail.
        let best = 0;
        currentAttempts.forEach(v => {
            const num = parseFloat(v);
            if (!isNaN(num) && num > best) best = num;
        });

        // Trigger change for BOTH 'attempts' and 'score_value' (best)
        // We need a way to pass multiple updates or handle object update
        // Current interface `onChange(id, field, value)` is singular.
        // Let's call it twice or assume parent handles object merge if we pass a special obj?
        // Simpler: Just call twice for now.
        onChange(record.registration_id, 'attempts', currentAttempts);
        if (best > 0) {
            onChange(record.registration_id, 'score_value', best.toString());
        }
    };

    const columns = [
        ...getColumns(),
        {
            title: '排名',
            dataIndex: 'rank',
            key: 'rank',
            width: 80,
            align: 'center',
            render: (val) => val ? <Tag color="gold">{val}</Tag> : '-'
        },
        {
            title: '备注',
            dataIndex: 'notes',
            key: 'notes',
            width: 200,
            align: 'center',
            render: (text, record) => (
                <Input
                    placeholder="输入备注..."
                    value={record.notes || ''}
                    onChange={(e) => onChange(record.registration_id, 'notes', e.target.value)}
                    size="small"
                />
            )
        }
    ];

    return (
        <Table
            columns={columns}
            dataSource={data}
            rowKey="registration_id"
            loading={loading}
            pagination={false}
            size="small"
            bordered
        />
    );
};

export default ResultEntryTable;
