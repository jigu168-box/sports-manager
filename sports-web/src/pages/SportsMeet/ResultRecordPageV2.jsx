import React, { useState, useEffect, useCallback } from 'react';
import { Card, Button, message, Space, Typography, Row, Col, Alert, Tag, Badge, List, Empty, Input, Spin, Modal, Popconfirm, Drawer } from 'antd';
import { SaveOutlined, ReloadOutlined, SearchOutlined, CheckCircleOutlined, ClockCircleOutlined, MinusCircleOutlined, DeleteOutlined, ExclamationCircleOutlined, BellOutlined } from '@ant-design/icons';
import { useSelector } from 'react-redux';
import api from '../../services/api';
import { scheduleService } from '../../services/scheduleService';
import { resultService } from '../../services/resultService';
import ResultEntryTable from '../../components/SportsMeet/Results/ResultEntryTable';

const { Title, Text } = Typography;

const ResultRecordPageV2 = () => {
    const { sportsMeets } = useSelector(state => state.sportsMeet || {});
    const currentMeet = sportsMeets?.current || (sportsMeets?.items && sportsMeets.items[0]);
    const [activeMeetId] = useState(currentMeet?.id || 1);
    const [schedules, setSchedules] = useState([]);
    const [selectedScheduleId, setSelectedScheduleId] = useState(null);
    const [searchText, setSearchText] = useState('');

    const [results, setResults] = useState([]);
    const [loading, setLoading] = useState(false);
    const [saving, setSaving] = useState(false);
    const [loadingSchedules, setLoadingSchedules] = useState(false);

    // 消息中心状态
    const [messageDrawerVisible, setMessageDrawerVisible] = useState(false);
    const [disputedResults, setDisputedResults] = useState([]);
    const [loadingDisputed, setLoadingDisputed] = useState(false);

    // 状态映射
    const statusConfig = {
        'completed': { text: '已完成', color: 'success', icon: <CheckCircleOutlined /> },
        'ongoing': { text: '进行中', color: 'processing', icon: <ClockCircleOutlined /> },
        'scheduled': { text: '待开始', color: 'default', icon: <MinusCircleOutlined /> }
    };

    // 加载赛程列表
    const loadSchedules = useCallback(async () => {
        setLoadingSchedules(true);
        try {
            const data = await scheduleService.getSchedules({
                sports_meet_id: activeMeetId,
                limit: 200,
            });
            const items = data.items || [];
            setSchedules(items);

            // 默认选中第一个赛程
            if (items.length > 0 && !selectedScheduleId) {
                setSelectedScheduleId(items[0].id);
            }
        } catch (error) {
            console.error(error);
            message.error('加载赛程失败');
        } finally {
            setLoadingSchedules(false);
        }
    }, [activeMeetId]);

    useEffect(() => {
        loadSchedules();
    }, [loadSchedules]);

    // 加载成绩
    const loadResults = useCallback(async (scheduleId) => {
        if (!scheduleId) return;
        setLoading(true);
        try {
            // 获取已有成绩
            const data = await resultService.getResults({ schedule_id: scheduleId });
            const existingResults = data.items || [];

            // 从当前赛程获取道次信息（基础名单）
            const schedule = schedules.find(s => s.id === scheduleId);
            const laneAssignments = schedule?.lane_assignments || [];

            // 核心修复：以 laneAssignments (即分配名单) 为基准，合并已有成绩
            // 这样即便成绩被清空了，表格里依然会显示这组有哪些学生，方便重新录入
            const resultsWithLane = laneAssignments.map(laneInfo => {
                // 查找该学生是否已有成绩
                const result = existingResults.find(
                    r => r.student_id === laneInfo.student_id
                );

                return {
                    // 如果有成绩，使用成绩数据；没有则使用道次里的基础数据
                    id: result?.id, // 如果没有，则是 undefined
                    student_id: laneInfo.student_id,
                    student_name: laneInfo.student_name || laneInfo.name,
                    athlete_number: laneInfo.athlete_number || laneInfo.number,
                    class_name: laneInfo.class_name || laneInfo.school,
                    lane: laneInfo.lane || '-',
                    performance: result?.performance || '',
                    performance_value: result?.performance_value,
                    rank: result?.rank,
                    points: result?.points,
                    // 核心修复：只有真实存在的成绩（有ID）才显示状态，否则不设状态标签
                    status: result ? (result.status || 'provisional') : null,
                    is_disqualified: result?.is_disqualified || false,
                    notes: result?.notes || '',
                };
            });

            setResults(resultsWithLane);
        } catch (error) {
            console.error(error);
            message.error('加载成绩失败');
        } finally {
            setLoading(false);
        }
    }, [schedules]);

    useEffect(() => {
        if (selectedScheduleId) {
            loadResults(selectedScheduleId);
        } else {
            setResults([]);
        }
    }, [selectedScheduleId, loadResults]);

    // 处理输入变化
    const handleResultChange = (regId, field, value) => {
        setResults(prev => prev.map(item => {
            // 注意：这里需要根据具体的数据结构来匹配，
            // loadResults 中构建的对象包含 student_id 等，
            // 让我们统一使用 student_id 或在构建时加入 registration_id
            if (item.registration_id === regId || item.student_id === regId) {
                return { ...item, [field]: value };
            }
            return item;
        }));
    };

    // 保存（逐条更新已有成绩）
    const handleSave = async () => {
        if (!selectedScheduleId || results.length === 0) return;
        setSaving(true);
        try {
            const token = localStorage.getItem('access_token');
            let successCount = 0;
            let failCount = 0;

            // 逐条更新成绩
            for (const r of results) {
                if (!r.id) continue; // 跳过没有ID的记录

                try {
                    const response = await api.put(
                        `/sports/results/${r.id}/`,
                        {
                            performance: r.score_value || r.performance,
                            status: r.status || 'provisional',
                            notes: r.notes
                        }
                    );
                    if (response.status === 200) {
                        successCount++;
                    } else {
                        failCount++;
                    }
                } catch (e) {
                    failCount++;
                }
            }

            if (failCount === 0) {
                message.success(`保存成功，已更新 ${successCount} 条成绩`);
            } else {
                message.warning(`部分保存成功: ${successCount} 成功, ${failCount} 失败`);
            }
            loadResults(selectedScheduleId);
            loadSchedules(); // 核心修复：保存成功后刷新左侧列表状态
        } catch (error) {
            console.error(error);
            message.error('保存失败: ' + (error.message || '未知错误'));
        } finally {
            setSaving(false);
        }
    };

    // 删除单条成绩
    const handleDeleteResult = async (resultId) => {
        try {
            const response = await api.delete(`/sports/results/${resultId}/`);
            if (response.status === 200 || response.status === 204) {
                message.success('删除成功');
                loadResults(selectedScheduleId);
                loadSchedules(); // 补齐：删除后刷新侧边栏状态
            } else {
                message.error('删除失败');
            }
        } catch (e) {
            message.error('删除失败: ' + (e.response?.data?.detail || e.message));
        }
    };

    // 清空赛程所有成绩
    const handleClearAllResults = () => {
        const ids = results.map(r => r.id).filter(Boolean);
        if (ids.length === 0) {
            message.info('当前没有已保存的成绩可以清空');
            return;
        }
        Modal.confirm({
            title: '确认清空',
            content: `确定要删除该赛程中已保存的 ${ids.length} 条成绩吗？此操作不可恢复！`,
            okText: '确认删除',
            okType: 'danger',
            onOk: async () => {
                try {
                    const response = await api.post('/sports/results/batch-delete/', { result_ids: ids });
                    if (response.status === 200) {
                        const data = response.data;
                        message.success(`已删除 ${data.deleted || ids.length} 条成绩`);
                        loadResults(selectedScheduleId);
                        loadSchedules(); // 核心修复：清空后刷新赛程列表状态
                    } else {
                        message.error('批量删除失败');
                    }
                } catch (e) {
                    message.error('批量删除失败: ' + (e.response?.data?.detail || e.message));
                }
            }
        });
    };

    // 加载问题成绩（消息中心）- 包括 disputed 和 invalid
    const loadDisputedResults = useCallback(async () => {
        setLoadingDisputed(true);
        try {
            const token = localStorage.getItem('access_token');
            // 同时获取 disputed 和 invalid 状态的成绩
            const [disputedRes, invalidRes] = await Promise.all([
                api.get('/sports/results/?status=disputed'),
                api.get('/sports/results/?status=invalid')
            ]);

            let allResults = [];
            if (disputedRes.status === 200) {
                allResults = [...allResults, ...(disputedRes.data.items || [])];
            }
            if (invalidRes.status === 200) {
                allResults = [...allResults, ...(invalidRes.data.items || [])];
            }
            setDisputedResults(allResults);
        } catch (e) {
            console.error('加载问题成绩失败:', e);
        } finally {
            setLoadingDisputed(false);
        }
    }, []);

    // 打开消息中心时加载争议成绩
    const openMessageCenter = () => {
        setMessageDrawerVisible(true);
        loadDisputedResults();
    };

    // 页面加载时获取争议数量
    useEffect(() => {
        loadDisputedResults();
    }, [loadDisputedResults]);

    // 重新提交审核（恢复问题成绩：disputed/invalid -> provisional）
    const handleResubmit = async (resultId) => {
        try {
            const response = await api.put(
                `/sports/results/${resultId}/`,
                {
                    status: 'provisional',
                    notes: '[已处理] 成绩已恢复，重新提交审核'
                }
            );
            if (response.status === 200) {
                message.success('已重新提交审核，请通知成绩公告中心');
                loadDisputedResults();
                loadResults(selectedScheduleId);
                loadSchedules(); // 补齐：重提后刷新侧边栏状态
            } else {
                message.error('操作失败');
            }
        } catch (e) {
            message.error('操作失败: ' + e.message);
        }
    };

    // 一键清空所有问题成绩
    const handleClearAllProblemResults = async () => {
        const ids = disputedResults.map(r => r.id);
        if (ids.length === 0) return;

        try {
            const response = await api.post('/sports/results/batch-delete/', { result_ids: ids });

            if (response.status === 200) {
                message.success('已清空所有问题成绩');
                loadDisputedResults();
                loadResults(selectedScheduleId);
                loadSchedules();
            } else {
                message.error('清空失败');
            }
        } catch (e) {
            console.error('Batch delete error:', e);
            message.error('清空失败: ' + (e.response?.data?.detail || e.message));
        }
    };

    const currentSchedule = schedules.find(s => s.id === selectedScheduleId);

    // 过滤赛程
    const filteredSchedules = schedules.filter(s => {
        if (!searchText) return true;
        const searchLower = searchText.toLowerCase();
        const eventName = (s.eventName || s.event_name || '').toLowerCase();
        const groupName = (s.group_name || '').toLowerCase();
        return eventName.includes(searchLower) || groupName.includes(searchLower);
    });

    // 获取状态配置
    const getStatusConfig = (status) => statusConfig[status] || statusConfig['scheduled'];

    return (
        <div style={{ padding: '0 12px' }}>
            <div style={{ marginBottom: 24, display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
                <div>
                    <Title level={2} style={{ margin: 0 }}>成绩总记录</Title>
                    <Text type="secondary" style={{ fontSize: 16 }}>
                        {currentMeet?.name || '正在加载运动会...'}
                    </Text>
                </div>
                <Space style={{ marginTop: 8 }}>
                    <Badge count={disputedResults.length} offset={[-5, 5]}>
                        <Button
                            icon={<BellOutlined />}
                            onClick={openMessageCenter}
                            type={disputedResults.length > 0 ? 'primary' : 'default'}
                        >
                            消息中心
                        </Button>
                    </Badge>
                    <Button icon={<ReloadOutlined />} onClick={loadSchedules}>刷新</Button>
                </Space>
            </div>

            <Row gutter={16}>
                {/* 左侧：赛程列表 */}
                <Col xs={24} md={8} lg={6}>
                    <Card
                        title="赛程列表"
                        size="small"
                        style={{ height: 'calc(100vh - 180px)', overflow: 'hidden', display: 'flex', flexDirection: 'column' }}
                        bodyStyle={{ flex: 1, overflow: 'auto', padding: '8px' }}
                        extra={<Text type="secondary">{schedules.length} 场</Text>}
                    >
                        <Input
                            placeholder="搜索项目..."
                            prefix={<SearchOutlined />}
                            value={searchText}
                            onChange={e => setSearchText(e.target.value)}
                            style={{ marginBottom: 8 }}
                            allowClear
                        />

                        {loadingSchedules ? (
                            <div style={{ textAlign: 'center', padding: 40 }}><Spin /></div>
                        ) : filteredSchedules.length === 0 ? (
                            <Empty description="暂无赛程" />
                        ) : (
                            <List
                                dataSource={filteredSchedules}
                                renderItem={item => {
                                    const status = getStatusConfig(item.status);
                                    const isSelected = item.id === selectedScheduleId;
                                    return (
                                        <div
                                            key={item.id}
                                            onClick={() => setSelectedScheduleId(item.id)}
                                            style={{
                                                padding: '12px',
                                                marginBottom: 8,
                                                borderRadius: 8,
                                                cursor: 'pointer',
                                                border: isSelected ? '2px solid #1890ff' : '1px solid #f0f0f0',
                                                backgroundColor: isSelected ? '#e6f7ff' : '#fff',
                                                transition: 'all 0.2s'
                                            }}
                                        >
                                            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
                                                <div style={{ flex: 1 }}>
                                                    <Text strong style={{ fontSize: 14 }}>
                                                        {item.eventName || item.event_name || '未知项目'}
                                                    </Text>
                                                    <div style={{ marginTop: 4 }}>
                                                        <Text type="secondary" style={{ fontSize: 12 }}>
                                                            {item.scheduled_time?.substring(11, 16) || ''} · {item.group_name || item.round_name || ''}
                                                        </Text>
                                                    </div>
                                                    {item.grade && (
                                                        <Tag color="blue" style={{ marginTop: 4 }}>{item.grade}</Tag>
                                                    )}
                                                    {item.gender && (
                                                        <Tag color={item.gender === '男' ? 'blue' : 'pink'} style={{ marginTop: 4 }}>
                                                            {item.gender}
                                                        </Tag>
                                                    )}
                                                </div>
                                                <Badge status={status.color} text={status.text} />
                                            </div>
                                        </div>
                                    );
                                }}
                            />
                        )}
                    </Card>
                </Col>

                {/* 右侧：成绩表格 */}
                <Col xs={24} md={16} lg={18}>
                    <Card
                        title={
                            currentSchedule
                                ? <Space>
                                    <span>{currentSchedule.eventName || currentSchedule.event_name} - 成绩单</span>
                                    <Tag color={getStatusConfig(currentSchedule.status).color}>
                                        {getStatusConfig(currentSchedule.status).text}
                                    </Tag>
                                </Space>
                                : "请选择赛程"
                        }
                        extra={
                            <Space>
                                <Button
                                    icon={<ReloadOutlined />}
                                    onClick={() => loadResults(selectedScheduleId)}
                                    disabled={!selectedScheduleId}
                                />
                                <Button
                                    type="primary"
                                    icon={<SaveOutlined />}
                                    onClick={handleSave}
                                    loading={saving}
                                    disabled={!selectedScheduleId}
                                >
                                    提交并计算排名
                                </Button>
                                <Button
                                    danger
                                    icon={<DeleteOutlined />}
                                    onClick={handleClearAllResults}
                                    disabled={!selectedScheduleId || !results.some(r => r.id)}
                                >
                                    清空成绩
                                </Button>
                            </Space>
                        }
                        style={{ height: 'calc(100vh - 180px)', overflow: 'hidden' }}
                        bodyStyle={{ height: 'calc(100% - 57px)', overflow: 'auto' }}
                    >
                        {selectedScheduleId ? (
                            <>
                                <Alert
                                    message="录入说明"
                                    description="输入成绩后点击提交。径赛格式如: 12.34 (秒)，田赛格式如: 5.60 (米)。"
                                    type="info"
                                    showIcon
                                    style={{ marginBottom: 16 }}
                                />
                                <ResultEntryTable
                                    data={results}
                                    loading={loading}
                                    onChange={handleResultChange}
                                />
                            </>
                        ) : (
                            <Empty
                                description="请在左侧选择一个赛程"
                                style={{ marginTop: 80 }}
                            />
                        )}
                    </Card>
                </Col>
            </Row>

            {/* 消息中心抽屉 */}
            <Drawer
                title={<Space><BellOutlined /> 消息中心 <Tag color="red">{disputedResults.length} 条待处理</Tag></Space>}
                placement="right"
                width={480}
                onClose={() => setMessageDrawerVisible(false)}
                open={messageDrawerVisible}
                extra={
                    <Popconfirm
                        title="确定要清空所有问题成绩吗？"
                        onConfirm={handleClearAllProblemResults}
                        okText="确定"
                        cancelText="取消"
                    >
                        <Button type="link" danger disabled={disputedResults.length === 0}>
                            清空全部
                        </Button>
                    </Popconfirm>
                }
            >
                {loadingDisputed ? (
                    <div style={{ textAlign: 'center', padding: 40 }}><Spin /></div>
                ) : disputedResults.length === 0 ? (
                    <Empty description="暂无问题成绩" />
                ) : (
                    <List
                        dataSource={disputedResults}
                        renderItem={item => (
                            <List.Item>
                                <div style={{ width: '100%' }}>
                                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                                        <Space>
                                            <Tag color={item.status === 'disputed' ? 'orange' : 'default'}>
                                                {item.status === 'disputed' ? '争议' : '已废弃'}
                                            </Tag>
                                            <Text strong>{item.student_name}</Text>
                                            <Text type="secondary">{item.athlete_number}</Text>
                                        </Space>
                                        <Text strong style={{ color: '#1890ff' }}>{item.performance}</Text>
                                    </div>
                                    {item.notes && (
                                        <Alert
                                            message={
                                                typeof item.notes === 'string' && item.notes.startsWith('{')
                                                    ? "成绩数据异常，请核实后重新提交"
                                                    : item.notes
                                            }
                                            type={item.status === 'disputed' ? 'warning' : 'error'}
                                            style={{ marginTop: 8 }}
                                            showIcon
                                        />
                                    )}
                                    <div style={{ marginTop: 8, display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                                        <Text type="secondary" style={{ fontSize: 12 }}>
                                            赛程ID: {item.schedule_id} | 录入人: {item.recorded_by}
                                        </Text>
                                        <Button
                                            type="primary"
                                            size="small"
                                            onClick={() => handleResubmit(item.id)}
                                        >
                                            重新提交审核
                                        </Button>
                                    </div>
                                </div>
                            </List.Item>
                        )}
                    />
                )}
            </Drawer>
        </div>
    );
};

export default ResultRecordPageV2;
