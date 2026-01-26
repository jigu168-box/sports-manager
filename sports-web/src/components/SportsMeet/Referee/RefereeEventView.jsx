
import React, { useState, useEffect } from 'react';
import { Drawer, Table, Tabs, Button, Input, Switch, Space, message, Typography, Tag, Select, InputNumber } from 'antd';
import { SaveOutlined } from '@ant-design/icons';
import { useDispatch } from 'react-redux';
import { batchCreateResults } from '../../../store/sportsMeetSlice';
// Force reload


const { Title, Text } = Typography;
const { TabPane } = Tabs;
const { Option } = Select;

const RefereeEventView = ({ visible, onClose, schedule, eventMap, sportsMeetId }) => {
    const dispatch = useDispatch();
    const [submitting, setSubmitting] = useState(false);

    // Local state to store edits
    // { [athleteId]: { result: "12.3", status: "normal", attempts: ["3.5", "X", "3.6"], verified: false, ... } }
    const [resultsBuffer, setResultsBuffer] = useState({});

    // Determine Event Type
    const isFieldEvent = () => {
        if (!schedule) return false;
        // Check eventMap or schedule name
        // Heuristic: If name contains '跳' (Jump) or '投' (Throw) -> Field
        const name = schedule.eventName || '';
        return name.includes('跳') || name.includes('投') || name.includes('掷') || name.includes('球');
    };

    const isRunningEvent = () => !isFieldEvent();

    // Parse Heats from Schedule
    const getHeats = () => {
        if (!schedule) return [];

        if (schedule.groups && schedule.groups.length > 0) {
            return schedule.groups.map((g, idx) => ({
                id: idx,
                name: g.groupName || `第 ${idx + 1} 组`,
                athletes: g.items || []
            }));
        }

        if (schedule.groupDetails?.athletes) {
            return [{
                id: 0,
                name: '所有报名',
                athletes: schedule.groupDetails.athletes
            }];
        }

        return [{
            id: 0,
            name: '默认分组',
            athletes: schedule.lane_assignments || []
        }];
    };

    const heats = getHeats();

    // Reset buffer when schedule changes
    useEffect(() => {
        setResultsBuffer({});
    }, [schedule]);

    const handleInputChange = (athleteId, field, value) => {
        setResultsBuffer(prev => ({
            ...prev,
            [athleteId]: {
                ...prev[athleteId],
                [field]: value
            }
        }));
    };

    const handleAttemptChange = (athleteId, attemptIndex, value) => {
        setResultsBuffer(prev => {
            const current = prev[athleteId] || {};
            const attempts = [...(current.attempts || ['', '', ''])];
            attempts[attemptIndex] = value;

            // Auto-calculate best for field events (simple max logic)
            // Note: 'X' is fault.
            let best = 0;
            attempts.forEach(val => {
                const num = parseFloat(val);
                if (!isNaN(num) && num > best) best = num;
            });

            return {
                ...prev,
                [athleteId]: {
                    ...current,
                    attempts: attempts,
                    performance: best > 0 ? best.toString() : ''
                }
            };
        });
    };

    const handleSave = async () => {
        setSubmitting(true);
        try {
            const resultsToSave = [];

            heats.forEach(heat => {
                heat.athletes.forEach(athlete => {
                    const id = athlete.id || athlete.studentId;
                    const buffer = resultsBuffer[id];

                    // Only save if there's data OR status is not normal
                    // If status is present (even 'normal'), we might want to save to confirm attendance?
                    // For MVP, save if performance exists OR status is changed from default.

                    if (buffer) {
                        const status = buffer.status || 'normal';
                        // If DNS/Forfeit, performance might be empty

                        // Basic payload construction
                        const resultEntry = {
                            student_id: athlete.studentId || athlete.id,
                            student_name: athlete.name || athlete.studentName,
                            athlete_number: athlete.bib || athlete.studentCode || athlete.athlete_number,
                            registration_id: athlete.registrationId || 0,
                            schedule_id: schedule.id,

                            performance: buffer.performance || '',
                            performance_value: parseFloat(buffer.performance) || 0,
                            verified: buffer.verified || false,
                            notes: JSON.stringify({
                                status: status,
                                attempts: buffer.attempts
                            }), // Store rich data in notes for now
                            is_final: true
                        };

                        if (status !== 'normal') {
                            // Mark special status
                            resultEntry.performance = status.toUpperCase(); // DNS, DNF
                            resultEntry.performance_value = 0;
                        }

                        resultsToSave.push(resultEntry);
                    }
                });
            });

            if (resultsToSave.length === 0) {
                message.warning('没有可保存的成绩数据');
                setSubmitting(false);
                return;
            }

            // Validate and Prepare Payload
            const scheduleIdInt = parseInt(schedule.id, 10);
            if (isNaN(scheduleIdInt)) {
                message.error('当前赛程ID无效（可能是临时排程），无法保存。请先保存赛程。');
                setSubmitting(false);
                return;
            }

            const payload = {
                sports_meet_id: sportsMeetId || schedule.sports_meet_id,
                event_id: schedule.event_id || (schedule.event && schedule.event.id) || 0, // Fallback
                schedule_id: scheduleIdInt,
                results: resultsToSave
            };

            if (!payload.event_id) {
                message.error('无法识别比赛项目ID');
                setSubmitting(false);
                return;
            }

            await dispatch(batchCreateResults(payload)).unwrap();

            message.success(`成功保存 ${resultsToSave.length} 条成绩`);
            onClose();

        } catch (error) {
            message.error(`保存失败: ${error}`);
        } finally {
            setSubmitting(false);
        }
    };

    // Columns Definition
    const getColumns = () => {
        const baseColumns = [
            {
                title: '组/道',
                dataIndex: 'lane',
                width: 70,
                align: 'center',
                render: (lane) => <Tag color="blue">{lane}</Tag>
            },
            {
                title: '号码',
                key: 'bib',
                width: 90,
                align: 'center',
                render: (r) => r.bib || r.studentCode || r.athlete_number || '-'
            },
            {
                title: '姓名',
                key: 'name',
                width: 100,
                align: 'center',
                render: (r) => <strong>{r.name || r.studentName}</strong>
            },
            {
                title: '状态',
                key: 'status',
                width: 100,
                align: 'center',
                render: (_, r) => {
                    const id = r.id || r.studentId;
                    const buffer = resultsBuffer[id] || {};
                    return (
                        <Select
                            value={buffer.status || 'normal'}
                            style={{ width: '100%' }}
                            onChange={val => handleInputChange(id, 'status', val)}
                            size="small"
                        >
                            <Option value="normal">正常</Option>
                            <Option value="dns">缺席</Option>
                            <Option value="dnf">未完赛</Option>
                            <Option value="dq">取消资格</Option>
                        </Select>
                    );
                }
            }
        ];

        if (isFieldEvent()) {
            // Field Event Columns: Attempt 1, 2, 3, Best
            return [
                ...baseColumns,
                {
                    title: '第一次',
                    key: 'att1',
                    width: 80,
                    align: 'center',
                    render: (_, r) => {
                        const id = r.id || r.studentId;
                        const buffer = resultsBuffer[id] || {};
                        const attempts = buffer.attempts || [];
                        return <Input size="small" value={attempts[0]} onChange={e => handleAttemptChange(id, 0, e.target.value)} />;
                    }
                },
                {
                    title: '第二次',
                    key: 'att2',
                    width: 80,
                    align: 'center',
                    render: (_, r) => {
                        const id = r.id || r.studentId;
                        const buffer = resultsBuffer[id] || {};
                        const attempts = buffer.attempts || [];
                        return <Input size="small" value={attempts[1]} onChange={e => handleAttemptChange(id, 1, e.target.value)} />;
                    }
                },
                {
                    title: '第三次',
                    key: 'att3',
                    width: 80,
                    align: 'center',
                    render: (_, r) => {
                        const id = r.id || r.studentId;
                        const buffer = resultsBuffer[id] || {};
                        const attempts = buffer.attempts || [];
                        return <Input size="small" value={attempts[2]} onChange={e => handleAttemptChange(id, 2, e.target.value)} />;
                    }
                },
                {
                    title: '最佳',
                    key: 'best',
                    width: 80,
                    align: 'center',
                    render: (_, r) => {
                        const id = r.id || r.studentId;
                        const buffer = resultsBuffer[id] || {};
                        return <strong>{buffer.performance || '-'}</strong>;
                    }
                }
            ];
        } else {
            // Track Event Columns: Result
            return [
                ...baseColumns,
                {
                    title: '成绩',
                    key: 'input',
                    width: 150,
                    align: 'center',
                    render: (_, r) => {
                        const id = r.id || r.studentId;
                        const buffer = resultsBuffer[id] || {};
                        const isNormal = !buffer.status || buffer.status === 'normal';
                        return (
                            <Input
                                placeholder="成绩 (秒)"
                                value={buffer.performance || ''}
                                onChange={e => handleInputChange(id, 'performance', e.target.value)}
                                disabled={!isNormal}
                            />
                        );
                    }
                }
            ];
        }
    };

    const finalColumns = [
        ...getColumns(),
        {
            title: '验证',
            key: 'verify',
            width: 80,
            align: 'center',
            render: (_, r) => {
                const id = r.id || r.studentId;
                const buffer = resultsBuffer[id] || {};
                return (
                    <Switch
                        size="small"
                        checked={buffer.verified || false}
                        onChange={checked => handleInputChange(id, 'verified', checked)}
                    />
                );
            }
        }
    ];

    if (!schedule) return null;

    return (
        <Drawer
            title={
                <div>
                    <div>{schedule.eventName} <Tag color="orange">{schedule.round || '决赛'}</Tag></div>
                    <div style={{ fontSize: '12px', fontWeight: 'normal', color: '#666' }}>
                        {schedule.startTime} @ {schedule.venue}
                    </div>
                </div>
            }
            placement="right"
            width={isFieldEvent() ? 900 : 720}
            onClose={onClose}
            open={visible}
            extra={
                <Space>
                    <Button onClick={onClose}>取消</Button>
                    <Button type="primary" icon={<SaveOutlined />} loading={submitting} onClick={handleSave}>
                        保存成绩
                    </Button>
                </Space>
            }
        >
            <Tabs defaultActiveKey="0">
                {heats.map((heat, idx) => (
                    <TabPane tab={heat.name} key={idx}>
                        <Table
                            dataSource={heat.athletes}
                            columns={finalColumns}
                            rowKey={(r) => r.id || r.studentId}
                            pagination={false}
                            size="small"
                        />
                    </TabPane>
                ))}
            </Tabs>
        </Drawer>
    );
};

export default RefereeEventView;
