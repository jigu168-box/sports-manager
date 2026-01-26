import React, { useState, useEffect } from 'react';
import { Modal, Button, Card, message, List, Tag, Space } from 'antd';
import { useDispatch } from 'react-redux';

const GroupManagementModal = ({ visible, onCancel, scheduleGroup, refreshData }) => {
    const dispatch = useDispatch();
    const [localSchedule, setLocalSchedule] = useState(null);

    useEffect(() => {
        if (scheduleGroup) {
            setLocalSchedule(scheduleGroup);
        }
    }, [scheduleGroup]);

    if (!localSchedule) return null;

    // Flatten children schedules to get all heats
    const heats = localSchedule.childrenSchedules || [localSchedule];

    const handleSave = () => {
        // Placeholder for saving re-arrangements
        message.success('分组调整已保存 (演示)');
        onCancel();
        if (refreshData) refreshData();
    };

    // Calculate title safely
    const gradeText = localSchedule.grade || '';
    const genderText = localSchedule.gender || '';
    const eventNameText = localSchedule.eventName || '';
    const modalTitle = `${gradeText} ${genderText} ${eventNameText} - 分组管理`;

    return (
        <Modal
            title={modalTitle}
            open={visible}
            onCancel={onCancel}
            width={800}
            footer={[
                <Button key="close" onClick={onCancel}>关闭</Button>,
                <Button key="save" type="primary" onClick={handleSave}>保存更改</Button>
            ]}
        >
            <div style={{ marginBottom: 16 }}>
                <Space wrap>
                    <Tag color="blue">{gradeText}</Tag>
                    <Tag color={genderText === '男' ? 'blue' : 'magenta'}>{genderText}</Tag>
                    <Tag>{eventNameText}</Tag>
                </Space>
            </div>

            <div style={{ maxHeight: '60vh', overflowY: 'auto' }}>
                {heats.map((heat, idx) => {
                    const heatNum = heat.heatNumber || heat.heat_number || (idx + 1);
                    const venueName = heat.venue || '未分配';
                    const cardTitle = `第 ${heatNum} 组 (场馆: ${venueName})`;
                    const timeRange = `${heat.startTime || ''} - ${heat.endTime || ''}`;

                    return (
                        <Card
                            key={heat.id || idx}
                            type="inner"
                            title={cardTitle}
                            size="small"
                            style={{ marginBottom: 16 }}
                            extra={<span style={{ fontSize: 12, color: '#999' }}>{timeRange}</span>}
                        >
                            <List
                                grid={{ gutter: 16, column: 4 }}
                                dataSource={heat.laneAssignments || heat.lane_assignments || []}
                                renderItem={item => {
                                    const genderColor = (item.gender === '男') ? '#1890ff' : '#eb2f96';
                                    return (
                                        <List.Item>
                                            <div style={{
                                                background: '#f5f5f5',
                                                padding: '8px',
                                                borderRadius: '4px',
                                                borderLeft: `4px solid ${genderColor}`
                                            }}>
                                                <div style={{ fontWeight: 'bold' }}>{item.lane}道: {item.student_name || item.name}</div>
                                                <div style={{ fontSize: 12, color: '#666' }}>{item.class_name || item.className}</div>
                                                <div style={{ fontSize: 12, color: '#999' }}>{item.athlete_number || item.athleteNumber}</div>
                                            </div>
                                        </List.Item>
                                    );
                                }}
                            />
                        </Card>
                    );
                })}
            </div>
            <div style={{ marginTop: 16, color: '#999', fontSize: 12 }}>
                * 目前仅支持查看分组，拖拽调整功能开发中 (TODO)
            </div>
        </Modal>
    );
};

export default GroupManagementModal;
