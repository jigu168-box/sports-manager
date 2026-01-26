import React, { useState, useEffect } from 'react';
import { Card, Input, Button, List, Tag, Space, Modal, message, Select, Typography, Popconfirm } from 'antd';
import { ShareAltOutlined, SendOutlined, DeleteOutlined, InfoCircleOutlined, SoundOutlined } from '@ant-design/icons';
import api from '../../../services/api';

const { TextArea } = Input;
const { Text } = Typography;

const BroadcastManager = ({ sportsMeetId }) => {
    const [content, setContent] = useState('');
    const [type, setType] = useState('announcement');
    const [targets, setTargets] = useState(['big_screen', 'mobile_live']);
    const [broadcasts, setBroadcasts] = useState([]);
    const [loading, setLoading] = useState(false);

    useEffect(() => {
        if (sportsMeetId) {
            fetchBroadcasts();
        }
    }, [sportsMeetId]);

    const fetchBroadcasts = async () => {
        try {
            const resp = await api.get(`/sports/broadcasts/?sports_meet_id=${sportsMeetId}&active_only=false`);
            setBroadcasts(resp.data);
        } catch (e) {
            console.error(e);
        }
    };

    const handleSend = async () => {
        if (!content.trim()) return message.warning('请输入公告内容');
        setLoading(true);
        try {
            await api.post('/sports/broadcasts/', {
                sports_meet_id: sportsMeetId,
                content: content.trim(),
                type,
                targets,
                priority: type === 'emergency' ? 10 : 1,
                is_active: true
            });
            message.success('公告已发布，大屏及直播间将同步展示');
            setContent('');
            fetchBroadcasts();
        } catch (e) {
            message.error('发布失败');
        } finally {
            setLoading(false);
        }
    };

    const handleDelete = async (id) => {
        try {
            await api.delete(`/sports/broadcasts/${id}/`);
            message.success('已删除');
            fetchBroadcasts();
        } catch (e) {
            message.error('删除失败');
        }
    };

    const toggleActive = async (item) => {
        try {
            await api.put(`/sports/broadcasts/${item.id}/`, {
                is_active: !item.is_active
            });
            fetchBroadcasts();
        } catch (e) {
            message.error('更新失败');
        }
    };

    return (
        <Card title={<span><SoundOutlined style={{ color: '#1890ff' }} /> 赛事动态发布中心</span>}
            extra={<Text type="secondary" size="small">信息将实时推送到所有连接终端</Text>}>
            <div style={{ marginBottom: 24 }}>
                <TextArea
                    rows={3}
                    value={content}
                    onChange={e => setContent(e.target.value)}
                    placeholder="请输入要发布的消息（例如：请参加女子100米决赛的选手到检录处集合...）"
                    maxLength={200}
                    showCount
                />
                <div style={{ marginTop: 12, display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                    <Space>
                        <Select value={type} onChange={setType} style={{ width: 120 }}>
                            <Select.Option value="announcement">常规通告</Select.Option>
                            <Select.Option value="activity">精彩动态</Select.Option>
                            <Select.Option value="emergency">紧急通知</Select.Option>
                        </Select>
                        <Select
                            mode="multiple"
                            placeholder="投放终端"
                            value={targets}
                            onChange={setTargets}
                            style={{ width: 220 }}
                        >
                            <Select.Option value="big_screen">大屏端</Select.Option>
                            <Select.Option value="mobile_live">口袋直播</Select.Option>
                        </Select>
                    </Space>
                    <Button
                        type="primary"
                        icon={<SendOutlined />}
                        loading={loading}
                        onClick={handleSend}
                    >
                        立即发布
                    </Button>
                </div>
            </div>

            <List
                header={<Text strong>历史发布 (最近10条)</Text>}
                dataSource={broadcasts.slice(0, 10)}
                renderItem={item => (
                    <List.Item actions={[
                        <Button type="link" size="small" onClick={() => toggleActive(item)}>
                            {item.is_active ? '停止滚动' : '重新滚动'}
                        </Button>,
                        <Popconfirm title="确定删除此条记录？" onConfirm={() => handleDelete(item.id)}>
                            <Button type="link" danger size="small" icon={<DeleteOutlined />} />
                        </Popconfirm>
                    ]}>
                        <List.Item.Meta
                            title={
                                <Space>
                                    <Tag color={item.type === 'emergency' ? 'red' : (item.type === 'activity' ? 'gold' : 'blue')}>
                                        {item.type === 'emergency' ? '紧急' : (item.type === 'activity' ? '动态' : '公告')}
                                    </Tag>
                                    <Text delete={!item.is_active}>{item.content}</Text>
                                    {!item.is_active && <Tag>已下线</Tag>}
                                </Space>
                            }
                            description={new Date(item.created_at).toLocaleString()}
                        />
                    </List.Item>
                )}
            />
        </Card>
    );
};

export default BroadcastManager;
