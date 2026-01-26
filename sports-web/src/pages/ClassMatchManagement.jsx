import React, { useState, useEffect } from 'react';
import { Card, Table, Button, Space, Modal, Form, Input, Select, DatePicker, Tag, App as AntdApp, Popconfirm } from 'antd';
import { PlusOutlined, EditOutlined, DeleteOutlined, CalendarOutlined, SoundOutlined } from '@ant-design/icons';
import { useDispatch, useSelector } from 'react-redux';
import dayjs from 'dayjs';
import { fetchClassMatches, createClassMatch, updateClassMatch, deleteClassMatch } from '../store/classMatchSlice';
import NoticeManagerModal from '../components/SportsMeet/Dashboard/NoticeManagerModal';

const { Option } = Select;
const { TextArea } = Input;

const ClassMatchManagement = () => {
    const dispatch = useDispatch();
    const { message, notification } = AntdApp.useApp();
    const { items = [], loading = false } = useSelector(state => {
        return state.classMatch || {};
    });

    const [isModalVisible, setIsModalVisible] = useState(false);
    const [isNoticeModalVisible, setIsNoticeModalVisible] = useState(false);
    const [editingItem, setEditingItem] = useState(null);
    const [form] = Form.useForm();

    useEffect(() => {
        dispatch(fetchClassMatches());
    }, [dispatch]);

    const showModal = (item = null) => {
        setEditingItem(item);
        if (item) {
            form.setFieldsValue({
                ...item,
                match_date: dayjs(item.match_date)
            });
        } else {
            form.resetFields();
            form.setFieldsValue({ status: 'scheduled' });
        }
        setIsModalVisible(true);
    };

    const handleHandleOk = async () => {
        try {
            const values = await form.validateFields();
            const payload = {
                ...values,
                match_date: values.match_date.format('YYYY-MM-DD')
            };

            if (editingItem) {
                await dispatch(updateClassMatch({ id: editingItem.id, ...payload })).unwrap();
                message.success('更新成功');
            } else {
                await dispatch(createClassMatch(payload)).unwrap();
                message.success('创建成功');
            }
            setIsModalVisible(false);
            dispatch(fetchClassMatches());
        } catch (error) {
            if (error?.name !== 'ValidationError') {
                const errorInfo = error?.message || (typeof error === 'string' ? error : '未知错误');
                message.error('操作失败: ' + errorInfo);
            }
        }
    };

    const handleDelete = async (id) => {
        try {
            await dispatch(deleteClassMatch(id)).unwrap();
            message.success('删除成功');
            dispatch(fetchClassMatches());
        } catch (error) {
            message.error('删除失败: ' + error);
        }
    };

    const columns = [
        {
            title: '比赛主题',
            dataIndex: 'title',
            key: 'title',
            render: (text) => <strong>{text}</strong>,
        },
        {
            title: '年级',
            dataIndex: 'grade',
            key: 'grade',
            render: (grade) => <Tag color="blue">{grade}</Tag>,
        },
        {
            title: '比赛日期',
            dataIndex: 'match_date',
            key: 'match_date',
            render: (date) => dayjs(date).format('YYYY-MM-DD'),
        },
        {
            title: '时间',
            dataIndex: 'start_time',
            key: 'start_time',
        },
        {
            title: '场地',
            dataIndex: 'venue',
            key: 'venue',
        },
        {
            title: '参赛班级',
            dataIndex: 'participants',
            key: 'participants',
            render: (participants) => participants?.join(', ') || '-',
        },
        {
            title: '状态',
            dataIndex: 'status',
            key: 'status',
            render: (status) => {
                const statusMap = {
                    'scheduled': { color: 'blue', text: '待开始' },
                    'ongoing': { color: 'green', text: '进行中' },
                    'completed': { color: 'default', text: '已完成' },
                    'cancelled': { color: 'red', text: '已取消' }
                };
                const config = statusMap[status] || { color: 'default', text: status };
                return <Tag color={config.color}>{config.text}</Tag>;
            }
        },
        {
            title: '操作',
            key: 'action',
            width: 150,
            render: (_, record) => (
                <Space size="middle">
                    <Button type="link" icon={<EditOutlined />} onClick={() => showModal(record)}>编辑</Button>
                    <Popconfirm title="确定删除吗？" onConfirm={() => handleDelete(record.id)}>
                        <Button type="link" danger icon={<DeleteOutlined />}>删除</Button>
                    </Popconfirm>
                </Space>
            ),
        },
    ];

    const gradeOptions = ['一年级', '二年级', '三年级', '四年级', '五年级', '六年级', '初一', '初二', '初三', '全校'];

    return (
        <div className="class-match-management">
            <Card
                title={<span><CalendarOutlined style={{ marginRight: 8 }} />班级赛赛程编排</span>}
                extra={
                    <Space>
                        <Button
                            icon={<SoundOutlined />}
                            onClick={() => setIsNoticeModalVisible(true)}
                        >
                            通知管理
                        </Button>
                        <Button type="primary" icon={<PlusOutlined />} onClick={() => showModal()}>
                            安排新比赛
                        </Button>
                    </Space>
                }
            >
                <Table
                    columns={columns}
                    dataSource={items}
                    rowKey="id"
                    loading={loading}
                    pagination={{ pageSize: 10 }}
                />
            </Card>

            <Modal
                title={editingItem ? "编辑比赛安排" : "安排新比赛"}
                open={isModalVisible}
                onOk={handleHandleOk}
                onCancel={() => setIsModalVisible(false)}
                width={600}
                destroyOnClose
            >
                <Form form={form} layout="vertical">
                    <Form.Item name="title" label="比赛主题" rules={[{ required: true, message: '请输入比赛主题' }]}>
                        <Input placeholder="例如：三月五年级拔河赛" />
                    </Form.Item>
                    <div style={{ display: 'flex', gap: '16px' }}>
                        <Form.Item name="grade" label="适用年级" rules={[{ required: true }]} style={{ flex: 1 }}>
                            <Select placeholder="请选择年级">
                                {gradeOptions.map(g => <Option key={g} value={g}>{g}</Option>)}
                            </Select>
                        </Form.Item>
                        <Form.Item name="match_date" label="比赛日期" rules={[{ required: true }]} style={{ flex: 1 }}>
                            <DatePicker style={{ width: '100%' }} />
                        </Form.Item>
                    </div>
                    <div style={{ display: 'flex', gap: '16px' }}>
                        <Form.Item name="start_time" label="开始时间" style={{ flex: 1 }}>
                            <Input placeholder="例如：15:30" />
                        </Form.Item>
                        <Form.Item name="venue" label="比赛场地" style={{ flex: 1 }}>
                            <Input placeholder="例如：田径场南侧" />
                        </Form.Item>
                    </div>
                    <Form.Item name="participants" label="参赛班级 (多选)">
                        <Select mode="tags" placeholder="请输入或选择班级，按回车添加" style={{ width: '100%' }}>
                            {Array.from({ length: 12 }, (_, i) => `${i + 1}班`).map(c => <Option key={c} value={c}>{c}</Option>)}
                        </Select>
                    </Form.Item>
                    <Form.Item name="status" label="当前状态">
                        <Select>
                            <Option value="scheduled">待开始</Option>
                            <Option value="ongoing">进行中</Option>
                            <Option value="completed">已完成</Option>
                            <Option value="cancelled">已取消</Option>
                        </Select>
                    </Form.Item>
                    <Form.Item name="description" label="备注说明">
                        <TextArea rows={3} placeholder="比赛规则或其他注意事项..." />
                    </Form.Item>
                </Form>
            </Modal>

            <NoticeManagerModal
                open={isNoticeModalVisible}
                onCancel={() => setIsNoticeModalVisible(false)}
            />
        </div>
    );
};

export default ClassMatchManagement;
