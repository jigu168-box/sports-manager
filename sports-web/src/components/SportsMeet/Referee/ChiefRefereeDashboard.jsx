import React, { useState, useEffect } from 'react';
import { Layout, Typography, Tabs, Table, Tag, Button, Space, Card, Input, Select, message, Modal } from 'antd';
import { MonitorOutlined, CheckCircleOutlined, SyncOutlined, SearchOutlined, SafetyCertificateOutlined, ExclamationCircleOutlined, WarningOutlined, SoundOutlined } from '@ant-design/icons';
import { useDispatch, useSelector } from 'react-redux';
import { fetchResultsV2, verifyResultV2, fetchSportsMeets, fetchEventsV2 } from '../../../store/sportsMeetSlice';
import dayjs from 'dayjs';
import BroadcastManager from './BroadcastManager';

const { Title, Text } = Typography;
const { TabPane } = Tabs;
const { Option } = Select;
const { Content } = Layout;

const ChiefRefereeDashboard = () => {
    const dispatch = useDispatch();
    const [activeTab, setActiveTab] = useState('provisional');
    const [loading, setLoading] = useState(false);
    const [searchText, setSearchText] = useState('');
    const [selectedEvent, setSelectedEvent] = useState(null);
    const [reportModalVisible, setReportModalVisible] = useState(false);
    const [reportingResult, setReportingResult] = useState(null);
    const [reportReason, setReportReason] = useState('');
    const [selectedRowKeys, setSelectedRowKeys] = useState([]);

    // Get data from Redux
    const { items: results, total, currentPage } = useSelector(state => state.sportsMeet.results);
    const events = useSelector(state => state.sportsMeet.events.items);
    const sportsMeet = useSelector(state => state.sportsMeet.sportsMeets.current);

    // 获取运动会列表
    const sportsMeets = useSelector(state => state.sportsMeet.sportsMeets.items);

    // 初始化：获取运动会和项目列表
    useEffect(() => {
        if (!sportsMeets || sportsMeets.length === 0) {
            dispatch(fetchSportsMeets());
        }
    }, [dispatch]);

    // 获取项目列表
    useEffect(() => {
        const meetId = sportsMeet?.id || sportsMeets?.[0]?.id;
        if (meetId && (!events || events.length === 0)) {
            dispatch(fetchEventsV2({ meetId }));
        }
    }, [dispatch, sportsMeet, sportsMeets, events]);

    useEffect(() => {
        loadResults();
    }, [activeTab, selectedEvent, currentPage, sportsMeet, sportsMeets]);

    const loadResults = () => {
        // 获取运动会ID：优先使用当前运动会，否则使用第一个运动会
        const meetId = sportsMeet?.id || sportsMeets?.[0]?.id;

        setLoading(true);
        const params = {
            status: activeTab,
            page: currentPage,
            page_size: 20,
        };

        // 只有明确有运动会ID时才添加过滤
        if (meetId) {
            params.sports_meet_id = meetId;
        }
        if (selectedEvent) {
            params.event_id = selectedEvent;
        }

        dispatch(fetchResultsV2(params))
            .unwrap()
            .finally(() => setLoading(false));
    };

    // Tab切换时清空选择
    const handleTabChange = (key) => {
        setSelectedRowKeys([]);
        setActiveTab(key);
    };

    // 批量更新状态
    const handleBatchUpdateStatus = async (newStatus) => {
        if (selectedRowKeys.length === 0) {
            message.warning('请先选择要操作的成绩');
            return;
        }

        const statusLabel = newStatus === 'verified' ? '审核' : '发布';

        Modal.confirm({
            title: `批量${statusLabel}确认`,
            content: `确定要批量${statusLabel}选中的 ${selectedRowKeys.length} 条成绩吗？`,
            onOk: async () => {
                try {
                    // 使用 api 客户端通过 Vite 代理转发，避免 CORS 问题
                    const api = (await import('../../../services/api')).default;
                    const idsParam = selectedRowKeys.map(id => `result_ids=${id}`).join('&');
                    const response = await api.put(
                        `/sports/results/batch-status?${idsParam}&new_status=${newStatus}`
                    );
                    message.success(`批量${statusLabel}成功，已更新 ${response.data.updated} 条成绩`);
                    setSelectedRowKeys([]);
                    loadResults();
                } catch (e) {
                    // 处理 axios 错误
                    let errorMsg = e.message;
                    if (e.response?.data?.detail) {
                        const detail = e.response.data.detail;
                        if (typeof detail === 'string') {
                            errorMsg = detail;
                        } else if (Array.isArray(detail)) {
                            errorMsg = detail.map(d => d.msg || JSON.stringify(d)).join('; ');
                        } else {
                            errorMsg = JSON.stringify(detail);
                        }
                    }
                    message.error(`批量${statusLabel}失败: ` + errorMsg);
                }
            }
        });
    };

    const handleVerify = (result, newStatus) => {
        Modal.confirm({
            title: `确认更改状态为 ${newStatus === 'verified' ? '已核实' : newStatus === 'confirmed' ? '已发布' : '无效'}?`,
            content: `运动员: ${result.student_name}, 成绩: ${result.performance}`,
            onOk: async () => {
                try {
                    await dispatch(verifyResultV2({
                        id: result.id,
                        status: newStatus,
                        verified: newStatus !== 'provisional'
                    })).unwrap();
                    message.success('操作成功');
                    loadResults();
                } catch (err) {
                    message.error('操作失败: ' + err);
                }
            }
        });
    };

    // 上报争议成绩
    const handleReport = (result) => {
        setReportingResult(result);
        setReportReason('');
        setReportModalVisible(true);
    };

    const submitReport = async () => {
        if (!reportReason.trim()) {
            message.error('请输入上报原因');
            return;
        }
        try {
            const token = localStorage.getItem('access_token');
            const response = await fetch(
                `http://localhost:8000/api/sports/results/${reportingResult.id}/report?reason=${encodeURIComponent(reportReason)}`,
                {
                    method: 'PUT',
                    headers: {
                        'Authorization': `Bearer ${token}`,
                        'Content-Type': 'application/json'
                    }
                }
            );
            if (response.ok) {
                message.success('上报成功，已转交成绩总记录处理');
                setReportModalVisible(false);
                loadResults();
            } else {
                const err = await response.json();
                message.error('上报失败: ' + (err.detail || '未知错误'));
            }
        } catch (e) {
            message.error('上报失败: ' + e.message);
        }
    };

    const columns = [
        {
            title: '项目',
            key: 'eventName',
            render: (_, r) => {
                const event = events.find(e => e.id === r.event_id);
                return event ? event.name : `Event ${r.event_id}`;
            }
        },
        {
            title: '组别',
            key: 'group',
            render: (_, r) => {
                // 尝试多个可能的字段
                if (r.schedule?.group_name) return r.schedule.group_name;
                if (r.schedule_id) return `赛程 #${r.schedule_id}`;
                return '-';
            }
        },
        {
            title: '运动员',
            dataIndex: 'student_name',
            key: 'student_name',
            render: (text, r) => (
                <Space>
                    <Text strong>{text}</Text>
                    <Tag>{r.athlete_number}</Tag>
                </Space>
            )
        },
        {
            title: '成绩',
            dataIndex: 'performance',
            key: 'performance',
            render: (text, r) => (
                <Space>
                    <Text style={{ fontSize: '16px', fontWeight: 'bold' }}>{text}</Text>
                    {r.is_record && <Tag color="red">破纪录</Tag>}
                </Space>
            )
        },
        {
            title: '状态',
            dataIndex: 'status',
            key: 'status',
            render: (status) => {
                let color = 'default';
                let label = status;
                switch (status) {
                    case 'provisional': color = 'orange'; label = '待审核'; break;
                    case 'verified': color = 'blue'; label = '已核实'; break;
                    case 'confirmed': color = 'green'; label = '已发布'; break;
                    case 'disputed': color = 'red'; label = '争议中'; break;
                    case 'invalid': color = 'gray'; label = '无效'; break;
                }
                return <Tag color={color}>{label}</Tag>;
            }
        },
        {
            title: '录入人',
            dataIndex: 'recorded_by',
            key: 'recorded_by',
        },
        {
            title: '操作',
            key: 'actions',
            render: (_, r) => (
                <Space>
                    {activeTab === 'provisional' && (
                        <Button type="primary" size="small" onClick={() => handleVerify(r, 'verified')}>
                            通过核实
                        </Button>
                    )}
                    {activeTab === 'verified' && (
                        <>
                            <Button type="primary" style={{ backgroundColor: '#52c41a' }} size="small" onClick={() => handleVerify(r, 'confirmed')}>
                                发布成绩
                            </Button>
                            <Button type="default" size="small" icon={<WarningOutlined />} onClick={() => handleReport(r)}>
                                上报问题
                            </Button>
                        </>
                    )}
                    {activeTab === 'confirmed' && (
                        <Button type="default" size="small" icon={<WarningOutlined />} onClick={() => handleReport(r)}>
                            上报问题
                        </Button>
                    )}
                    {activeTab === 'disputed' && (
                        <Tag color="orange">待处理</Tag>
                    )}
                    {(activeTab === 'provisional' || activeTab === 'verified') && (
                        <Button danger size="small" onClick={() => handleVerify(r, 'invalid')}>
                            作废
                        </Button>
                    )}
                </Space>
            )
        }
    ];

    return (
        <Layout style={{ padding: '24px' }}>
            <div style={{ marginBottom: 24, display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
                <div>
                    <Title level={2} style={{ margin: 0 }}>
                        <SafetyCertificateOutlined /> 成绩公告中心
                    </Title>
                    <Text type="secondary" style={{ fontSize: 16 }}>
                        {sportsMeet?.name || sportsMeets?.[0]?.name || '正在加载运动会...'}
                    </Text>
                </div>
                <Space style={{ marginTop: 8 }}>
                    <Button icon={<SyncOutlined />} onClick={loadResults} loading={loading}>刷新</Button>
                </Space>
            </div>

            <Card bordered={false}>
                <Tabs activeKey={activeTab} onChange={handleTabChange} type="card" size="large">
                    <TabPane
                        tab={<span><MonitorOutlined />待审核</span>}
                        key="provisional"
                    />
                    <TabPane
                        tab={<span><CheckCircleOutlined />待发布</span>}
                        key="verified"
                    />
                    <TabPane
                        tab={<span><SafetyCertificateOutlined />已发布</span>}
                        key="confirmed"
                    />
                    <TabPane
                        tab={<span><ExclamationCircleOutlined />有争议</span>}
                        key="disputed"
                    />
                    <TabPane
                        tab={<span><SoundOutlined />赛事广播</span>}
                        key="broadcast"
                    />
                </Tabs>

                {activeTab !== 'broadcast' ? (
                    <>
                        <div style={{ marginBottom: 16, marginTop: 16, display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                            <Space>
                                <Select
                                    style={{ width: 200 }}
                                    placeholder="筛选项目"
                                    allowClear
                                    onChange={setSelectedEvent}
                                >
                                    {events.map(e => (
                                        <Option key={e.id} value={e.id}>{e.name}</Option>
                                    ))}
                                </Select>
                                <Input
                                    placeholder="搜索运动员/号码"
                                    prefix={<SearchOutlined />}
                                    style={{ width: 200 }}
                                    onChange={e => setSearchText(e.target.value)}
                                />
                            </Space>
                            <Space>
                                {activeTab === 'provisional' && (
                                    <Button
                                        type="primary"
                                        disabled={selectedRowKeys.length === 0}
                                        onClick={() => handleBatchUpdateStatus('verified')}
                                    >
                                        批量审核 ({selectedRowKeys.length})
                                    </Button>
                                )}
                                {activeTab === 'verified' && (
                                    <Button
                                        type="primary"
                                        style={{ backgroundColor: '#52c41a', borderColor: '#52c41a' }}
                                        disabled={selectedRowKeys.length === 0}
                                        onClick={() => handleBatchUpdateStatus('confirmed')}
                                    >
                                        批量发布 ({selectedRowKeys.length})
                                    </Button>
                                )}
                            </Space>
                        </div>

                        <Table
                            columns={columns}
                            dataSource={results}
                            rowKey="id"
                            loading={loading}
                            rowSelection={{
                                selectedRowKeys,
                                onChange: setSelectedRowKeys,
                                getCheckboxProps: (record) => ({
                                    disabled: activeTab === 'confirmed' || activeTab === 'disputed'
                                })
                            }}
                            pagination={{
                                current: currentPage,
                                total: total,
                                onChange: (page) => {
                                    // Dispatch page change if implemented in slice
                                }
                            }}
                        />
                    </>
                ) : (
                    <div style={{ marginTop: 24 }}>
                        <BroadcastManager sportsMeetId={sportsMeet?.id || sportsMeets?.[0]?.id} />
                    </div>
                )}
            </Card>

            {/* 上报问题弹窗 */}
            <Modal
                title="上报成绩问题"
                open={reportModalVisible}
                onOk={submitReport}
                onCancel={() => setReportModalVisible(false)}
                okText="确认上报"
                cancelText="取消"
            >
                {reportingResult && (
                    <div style={{ marginBottom: 16 }}>
                        <p><strong>运动员：</strong>{reportingResult.student_name}</p>
                        <p><strong>成绩：</strong>{reportingResult.performance}</p>
                    </div>
                )}
                <Input.TextArea
                    placeholder="请输入上报原因..."
                    rows={4}
                    value={reportReason}
                    onChange={e => setReportReason(e.target.value)}
                />
            </Modal>
        </Layout>
    );
};

export default ChiefRefereeDashboard;
