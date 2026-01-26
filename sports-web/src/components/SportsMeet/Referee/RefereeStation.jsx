
import React, { useState, useEffect } from 'react';
import { Card, Table, Tag, Button, Tabs, Badge, Space, Typography, Input, Select } from 'antd';
import { SearchOutlined, ReloadOutlined, FormOutlined, MobileOutlined } from '@ant-design/icons';
import { useSelector, useDispatch } from 'react-redux';
import { useNavigate } from 'react-router-dom';
import { fetchSchedulesV2, fetchSportsMeets, fetchEventsV2 } from '../../../store/sportsMeetSlice';
import dayjs from 'dayjs';

const { Title, Text } = Typography;
const { TabPane } = Tabs;

import RefereeEntryModal from './RefereeEntryModal';

const RefereeStation = () => {
    const dispatch = useDispatch();
    const navigate = useNavigate();
    const { schedules, events, sportsMeets } = useSelector(state => state.sportsMeet || {});

    // Local state
    const [searchText, setSearchText] = useState('');
    const [activeTab, setActiveTab] = useState('upcoming');
    const [refreshing, setRefreshing] = useState(false);

    // Drawer state
    const [selectedSchedule, setSelectedSchedule] = useState(null);
    const [isDrawerVisible, setIsDrawerVisible] = useState(false);

    // Initial Data Fetch
    useEffect(() => {
        // Fetch underlying data if needed. 
        // Assuming we always work with the first active sports meet for now.
        if (!sportsMeets?.items?.length) {
            dispatch(fetchSportsMeets());
        }
    }, [dispatch, sportsMeets?.items?.length]);

    useEffect(() => {
        const meet = (sportsMeets?.items || [])[0];
        if (meet) {
            dispatch(fetchEventsV2({ meetId: meet.id }));
            dispatch(fetchSchedulesV2({ meetId: meet.id }));
        }
    }, [dispatch, sportsMeets?.items]);

    const handleRefresh = () => {
        setRefreshing(true);
        const meet = (sportsMeets?.items || [])[0];
        if (meet) {
            dispatch(fetchSchedulesV2({ meetId: meet.id }))
                .finally(() => setRefreshing(false));
        } else {
            setRefreshing(false);
        }
    };

    // Helper: Map IDs to Names
    const getEventName = (eventId) => {
        const event = (events?.items || []).find(e => e.id === eventId);
        return event ? event.name : eventId;
    };

    // Filter Logic
    const getFilteredSchedules = (statusTab) => {
        let list = schedules?.items || [];

        // 1. Filter by Status/Tab
        if (statusTab === 'upcoming') {
            // 排除已完成和已取消
            list = list.filter(s => s.status !== '已完成' && s.status !== 'completed' && s.status !== 'cancelled' && s.status !== '已取消');
        } else if (statusTab === 'completed') {
            // 匹配已完成
            list = list.filter(s => s.status === '已完成' || s.status === 'completed');
        }

        // 2. Filter by Search
        if (searchText) {
            const lowerInfo = searchText.toLowerCase();
            list = list.filter(s =>
                (s.eventName || '').toLowerCase().includes(lowerInfo) ||
                (s.venue || '').toLowerCase().includes(lowerInfo)
            );
        }

        // 3. Sort by Date/Time
        return list.sort((a, b) => {
            const dateA = `${a.date} ${a.startTime}`;
            const dateB = `${b.date} ${b.startTime}`;
            return dateA.localeCompare(dateB);
        });
    };

    const handleOpenEntry = (schedule) => {
        setSelectedSchedule(schedule);
        setIsDrawerVisible(true);
    };

    const handleCloseEntry = () => {
        setIsDrawerVisible(false);
        setSelectedSchedule(null);
        // Refresh data on close to see updates?
        handleRefresh();
    };

    const columns = [
        {
            title: '时间',
            key: 'time',
            width: 150,
            render: (_, record) => (
                <div style={{ fontWeight: 500, fontSize: '15px' }}>{record.startTime}</div>
            )
        },
        {
            title: '项目 / 组别',
            key: 'event',
            render: (_, record) => (
                <div>
                    <div style={{ fontWeight: 'bold', fontSize: '16px' }}>
                        {record.eventName}
                        {record.group_name && <span style={{ marginLeft: 8, color: '#1890ff' }}>({record.group_name})</span>}
                    </div>
                    <Tag color="blue">{record.grade}</Tag>
                    <Tag color={record.gender === 'M' ? 'blue' : 'magenta'}>
                        {record.gender === 'M' ? '男' : (record.gender === 'F' ? '女' : record.gender)}
                    </Tag>
                    {record.round_name && <Tag color="orange">{record.round_name}</Tag>}
                </div>
            )
        },
        {
            title: '轮次',
            dataIndex: 'round',
            key: 'round',
            render: (text) => <Tag color="orange">{text || '决赛'}</Tag>
        },
        {
            title: '场地',
            dataIndex: 'venue',
            key: 'venue',
        },
        {
            title: '状态',
            dataIndex: 'status',
            key: 'status',
            render: (status) => {
                // 状态中英文映射
                const statusMap = {
                    'scheduled': '待开始',
                    'ongoing': '进行中',
                    'completed': '已完成',
                    'cancelled': '已取消',
                    '待开始': '待开始',
                    '进行中': '进行中',
                    '已完成': '已完成'
                };
                const displayText = statusMap[status] || status;
                const color = status === 'ongoing' || status === '进行中' ? 'processing'
                    : (status === 'completed' || status === '已完成' ? 'success' : 'default');
                return <Badge status={color} text={displayText} />;
            }
        },
        {
            title: '操作',
            key: 'action',
            render: (_, record) => (
                <Space>
                    <Button
                        type="primary"
                        size="small"
                        icon={<FormOutlined />}
                        onClick={() => handleOpenEntry(record)}
                    >
                        录入
                    </Button>
                    <Button
                        size="small"
                        icon={<MobileOutlined />}
                        onClick={() => navigate(`/sports-meet/referee-mobile/${record.id}`)}
                    >
                        手机版
                    </Button>
                </Space>
            )
        }
    ];

    return (
        <div style={{ padding: '24px' }}>
            <div style={{ marginBottom: 24, display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
                <div>
                    <Title level={2} style={{ margin: 0 }}>裁判工作台</Title>
                    <Text type="secondary" style={{ fontSize: 16 }}>
                        {(sportsMeets?.items || [])[0]?.name || '正在加载运动会...'}
                    </Text>
                </div>
                <Space style={{ marginTop: 8 }}>
                    <Input
                        placeholder="搜索项目/场地"
                        prefix={<SearchOutlined />}
                        onChange={e => setSearchText(e.target.value)}
                        style={{ width: 200 }}
                    />
                    <Button icon={<ReloadOutlined />} onClick={handleRefresh} loading={refreshing}>
                        刷新
                    </Button>
                </Space>
            </div>

            <Card>
                <Tabs activeKey={activeTab} onChange={setActiveTab}>
                    <TabPane tab="待进行 / 进行中" key="upcoming">
                        <Table
                            dataSource={getFilteredSchedules('upcoming')}
                            columns={columns}
                            rowKey="id"
                            pagination={{ pageSize: 10 }}
                        />
                    </TabPane>
                    <TabPane tab="已完成" key="completed">
                        <Table
                            dataSource={getFilteredSchedules('completed')}
                            columns={columns}
                            rowKey="id"
                            pagination={{ pageSize: 10 }}
                        />
                    </TabPane>
                </Tabs>
            </Card>

            <RefereeEntryModal
                visible={isDrawerVisible}
                onClose={handleCloseEntry}
                schedule={selectedSchedule}
                sportsMeetId={(sportsMeets?.items || [])[0]?.id}
                eventMap={events?.items?.reduce((acc, cur) => ({ ...acc, [cur.id]: cur }), {}) || {}}
            />
        </div>
    );
};

export default RefereeStation;
