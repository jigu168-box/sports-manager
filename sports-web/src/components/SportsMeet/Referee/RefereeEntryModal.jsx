import React, { useState, useEffect, useRef } from 'react';
import { Modal, Table, Tabs, Button, Input, Switch, Space, message, Typography, Tag, Select, Row, Col, Card } from 'antd';
import { SaveOutlined, CloseOutlined, CheckOutlined, EnterOutlined } from '@ant-design/icons';
import { useDispatch } from 'react-redux';
import { batchCreateResults } from '../../../store/sportsMeetSlice';
// Force reload


const { Title, Text } = Typography;
const { TabPane } = Tabs;
const { Option } = Select;

const RefereeEntryModal = ({ visible, onClose, schedule, eventMap, sportsMeetId }) => {
    const dispatch = useDispatch();
    const [submitting, setSubmitting] = useState(false);
    const [activeTabKey, setActiveTabKey] = useState('0');

    // Local state to store edits
    // { [athleteId]: { result: "12.3", status: "normal", attempts: ["3.5", "X", "3.6"], verified: false, ... } }
    const [resultsBuffer, setResultsBuffer] = useState({});

    // Ref for keyboard navigation
    const inputRefs = useRef({});

    // Basic Validation Rules (Simple heuristics for MVP)
    const validatePerformance = (value, eventName) => {
        if (!value) return null;
        const num = parseFloat(value);
        if (isNaN(num)) return null; // Let backend handle non-numeric or special codes

        // Example heuristics
        if (eventName.includes('100米') && (num < 9 || num > 30)) return '成绩异常';
        if (eventName.includes('跳远') && (num > 9 || num < 1)) return '成绩异常';

        return null;
    };

    const handleKeyDown = (e, rowIndex, colIndex, totalRows) => {
        if (e.key === 'Enter' || e.key === 'ArrowDown') {
            e.preventDefault();
            const nextRow = rowIndex + 1;
            if (nextRow < totalRows) {
                const nextKey = `${nextRow}-${colIndex}`;
                const el = inputRefs.current[nextKey];
                if (el) {
                    el.focus();
                    if (el.select) el.select();
                }
            }
        } else if (e.key === 'ArrowUp') {
            e.preventDefault();
            const prevRow = rowIndex - 1;
            if (prevRow >= 0) {
                const prevKey = `${prevRow}-${colIndex}`;
                const el = inputRefs.current[prevKey];
                if (el) {
                    el.focus();
                    if (el.select) el.select();
                }
            }
        }
    };

    // Determine Event Type
    const isFieldEvent = () => {
        if (!schedule) return false;
        const name = schedule.eventName || '';
        return name.includes('跳') || name.includes('投') || name.includes('掷') || name.includes('球');
    };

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

    // 当赛程变化或Modal打开时，加载已录入的成绩
    useEffect(() => {
        setActiveTabKey('0');

        // 加载已录入的成绩
        const loadExistingResults = async () => {
            if (!schedule || !schedule.id) {
                setResultsBuffer({});
                return;
            }

            try {
                const token = localStorage.getItem('access_token');
                const response = await fetch(
                    `http://localhost:8000/api/sports/results/?schedule_id=${schedule.id}`,
                    {
                        headers: {
                            'Authorization': `Bearer ${token}`,
                            'Content-Type': 'application/json'
                        }
                    }
                );

                if (response.ok) {
                    const data = await response.json();
                    const existingResults = data.items || [];

                    // 将已有成绩转换为 resultsBuffer 格式
                    const buffer = {};
                    existingResults.forEach(result => {
                        buffer[result.student_id] = {
                            performance: result.performance || '',
                            status: result.is_disqualified ? 'dq' : 'normal',
                            verified: result.verified || false,
                            attempts: [],
                            existingId: result.id  // 保存已有成绩的ID用于更新
                        };
                    });

                    setResultsBuffer(buffer);

                    if (existingResults.length > 0) {
                        console.log(`已加载 ${existingResults.length} 条已录入成绩`);
                    }
                } else {
                    setResultsBuffer({});
                }
            } catch (error) {
                console.error('加载已录入成绩失败:', error);
                setResultsBuffer({});
            }
        };

        if (visible) {
            loadExistingResults();
        }
    }, [schedule, visible]);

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

            // Auto-calculate best for field events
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
                    const id = athlete.id || athlete.student_id || athlete.studentId;
                    const buffer = resultsBuffer[id];

                    if (buffer) {
                        const status = buffer.status || 'normal';

                        const resultEntry = {
                            student_id: athlete.student_id || athlete.studentId || athlete.id,
                            student_name: athlete.student_name || athlete.name || athlete.studentName,
                            athlete_number: athlete.athlete_number || athlete.bib || athlete.studentCode,
                            registration_id: athlete.registration_id || athlete.registrationId || 0,
                            // 注意：不传 schedule_id，后端会从 batch_data 中获取

                            performance: buffer.performance || '',
                            performance_value: parseFloat(buffer.performance) || 0,
                            verified: buffer.verified || false,
                            notes: JSON.stringify({
                                status: status,
                                attempts: buffer.attempts
                            }),
                            is_final: true
                        };

                        if (status !== 'normal') {
                            resultEntry.performance = status.toUpperCase();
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

            const scheduleIdInt = parseInt(schedule.id, 10);
            if (isNaN(scheduleIdInt)) {
                message.error('当前赛程ID无效，无法保存');
                setSubmitting(false);
                return;
            }

            const payload = {
                sports_meet_id: sportsMeetId || schedule.sports_meet_id,
                event_id: schedule.event_id || (schedule.event && schedule.event.id) || 0,
                schedule_id: scheduleIdInt,
                results: resultsToSave
            };

            // 调试日志：检查发送的数据
            console.log('成绩保存 payload:', JSON.stringify(payload, null, 2));
            console.log('第一条成绩数据:', resultsToSave[0]);

            const result = await dispatch(batchCreateResults(payload)).unwrap();

            // 检查实际保存结果
            if (result.success > 0) {
                message.success(`成绩保存完成: 成功 ${result.success} 条, 失败 ${result.failed} 条`);
            } else if (result.failed > 0) {
                message.error(`保存失败: 所有 ${result.failed} 条记录都未能保存`);
                if (result.errors && result.errors.length > 0) {
                    console.error('成绩保存错误详情:', result.errors);
                }
                setSubmitting(false);
                return;
            } else {
                message.warning('没有成绩被保存');
            }
            onClose();

        } catch (error) {
            message.error(`保存失败: ${error}`);
        } finally {
            setSubmitting(false);
        }
    };

    // Columns Definition
    const getColumns = (heatIndex, totalRows) => {
        const baseColumns = [
            {
                title: '道次 / 排序',
                dataIndex: 'lane',
                width: 80,
                render: (lane, r, index) => (
                    <div style={{ textAlign: 'center' }}>
                        <Tag color="blue" style={{ fontSize: '16px', padding: '4px 10px' }}>{lane || index + 1}</Tag>
                    </div>
                )
            },
            {
                title: '运动员',
                key: 'athlete',
                width: 200,
                render: (r) => (
                    <div>
                        <div style={{ fontSize: '16px', fontWeight: 'bold' }}>{r.student_name || r.name || r.studentName || '未知'}</div>
                        <div style={{ color: '#888' }}>号码: {r.athlete_number || r.bib || r.studentCode || '-'}</div>
                    </div>
                )
            },
            {
                title: '状态',
                key: 'status',
                width: 140,
                render: (_, r) => {
                    const id = r.id || r.student_id || r.studentId;
                    const buffer = resultsBuffer[id] || {};

                    // 审核状态标签 - 从已录入成绩中获取
                    const auditStatus = buffer.auditStatus || r.status;
                    let auditTag = null;
                    if (auditStatus === 'disputed') {
                        auditTag = <Tag color="orange" style={{ marginBottom: 4 }}>有争议</Tag>;
                    } else if (buffer.existingId && auditStatus === 'verified') {
                        auditTag = <Tag color="cyan" style={{ marginBottom: 4 }}>已核实</Tag>;
                    } else if (buffer.existingId && auditStatus === 'confirmed') {
                        auditTag = <Tag color="green" style={{ marginBottom: 4 }}>已发布</Tag>;
                    }

                    return (
                        <div>
                            {auditTag}
                            <Select
                                value={buffer.status || 'normal'}
                                style={{ width: '100%' }}
                                onChange={val => handleInputChange(id, 'status', val)}
                                size="large"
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

        if (isFieldEvent()) {
            return [
                ...baseColumns,
                {
                    title: '成绩录入 (单位: 米)',
                    key: 'field_input',
                    render: (_, r, rowIndex) => {
                        const id = r.id || r.student_id || r.studentId;
                        const buffer = resultsBuffer[id] || {};
                        const attempts = buffer.attempts || ['', '', ''];
                        const isNormal = !buffer.status || buffer.status === 'normal';

                        return (
                            <Space size="middle">
                                {[0, 1, 2].map(colIndex => (
                                    <Input
                                        key={colIndex}
                                        ref={el => inputRefs.current[`${rowIndex}-${colIndex}`] = el}
                                        placeholder={`第${colIndex + 1}次`}
                                        value={attempts[colIndex]}
                                        onChange={e => handleAttemptChange(id, colIndex, e.target.value)}
                                        onKeyDown={(e) => handleKeyDown(e, rowIndex, colIndex, totalRows)}
                                        disabled={!isNormal}
                                        style={{ width: 80, textAlign: 'center' }}
                                        size="large"
                                    />
                                ))}
                                <div style={{ minWidth: 60, fontWeight: 'bold', fontSize: '18px', color: '#1890ff' }}>
                                    {buffer.performance || '-'}
                                </div>
                            </Space>
                        );
                    }
                }
            ];
        } else {
            return [
                ...baseColumns,
                {
                    title: '成绩录入 (单位: 秒)',
                    key: 'track_input',
                    render: (_, r, rowIndex) => {
                        const id = r.id || r.student_id || r.studentId;
                        const buffer = resultsBuffer[id] || {};
                        const isNormal = !buffer.status || buffer.status === 'normal';
                        const warning = validatePerformance(buffer.performance, schedule.eventName);

                        return (
                            <div>
                                <Input
                                    ref={el => inputRefs.current[`${rowIndex}-0`] = el}
                                    placeholder="请输入成绩... (Enter 跳转下一行)"
                                    value={buffer.performance || ''}
                                    onChange={e => handleInputChange(id, 'performance', e.target.value)}
                                    onKeyDown={(e) => handleKeyDown(e, rowIndex, 0, totalRows)}
                                    disabled={!isNormal}
                                    size="large"
                                    status={warning ? 'warning' : ''}
                                    style={{ fontSize: '20px', width: '200px', fontWeight: 'bold' }}
                                    prefix={<EnterOutlined style={{ color: '#bfbfbf' }} />}
                                />
                                {warning && <div style={{ color: '#faad14', fontSize: '12px', marginTop: 4 }}>{warning}</div>}
                            </div>
                        );
                    }
                }
            ];
        }
    };

    if (!schedule) return null;

    return (
        <Modal
            open={visible}
            onCancel={onClose}
            width="100%"
            style={{ top: 0, margin: 0, maxWidth: '100vw', paddingBottom: 0 }}
            bodyStyle={{ height: 'calc(100vh - 110px)', overflowY: 'auto', padding: '24px' }}
            title={
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: '0 12px' }}>
                    <Space size="large">
                        <Title level={4} style={{ margin: 0 }}>{schedule.eventName}</Title>
                        <Tag color="orange" style={{ fontSize: '16px', padding: '4px 12px' }}>{schedule.round || '决赛'}</Tag>
                        <Text type="secondary" style={{ fontSize: '16px' }}>{schedule.venue}</Text>
                    </Space>
                    <Space>
                        <Button size="large" onClick={onClose} icon={<CloseOutlined />}>取消</Button>
                        <Button
                            type="primary"
                            size="large"
                            icon={<SaveOutlined />}
                            loading={submitting}
                            onClick={handleSave}
                            style={{ minWidth: 120 }}
                        >
                            保存成绩
                        </Button>
                    </Space>
                </div>
            }
            footer={null}
            destroyOnClose
            closable={false}
        >
            <Card bordered={false} className="referee-entry-card">
                <Tabs
                    activeKey={activeTabKey}
                    onChange={setActiveTabKey}
                    type="card"
                    size="large"
                >
                    {heats.map((heat, idx) => (
                        <TabPane tab={heat.name} key={idx.toString()}>
                            <Table
                                dataSource={heat.athletes}
                                columns={getColumns(idx, heat.athletes.length)}
                                rowKey={(r) => r.id || r.student_id || r.studentId}
                                pagination={false}
                                size="middle"
                                rowClassName={() => 'referee-table-row'}
                            />
                        </TabPane>
                    ))}
                </Tabs>
            </Card>

            <style jsx global>{`
                .referee-table-row td {
                    padding: 16px !important;
                }
                .ant-modal-header {
                    padding: 16px 24px !important;
                    background: #f0f2f5;
                }
            `}</style>
        </Modal>
    );
};

export default RefereeEntryModal;
