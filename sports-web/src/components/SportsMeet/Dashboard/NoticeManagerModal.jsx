import React, { useState, useEffect } from 'react';
import { Modal, List, Button, Form, Input, InputNumber, DatePicker, Space, Tag, Popconfirm, App as AntdApp } from 'antd';
import { useDispatch, useSelector } from 'react-redux';
import { SoundOutlined, DeleteOutlined, PlusOutlined } from '@ant-design/icons';
import dayjs from 'dayjs';
import { fetchActiveNotices, createNotice, deleteNotice } from '../../../store/classMatchSlice';

const { TextArea } = Input;

const NoticeManagerModal = ({ open, onCancel }) => {
    const dispatch = useDispatch();
    const { message } = AntdApp.useApp();
    const { notices = [], loading = false } = useSelector(state => state.classMatch || {});

    const [form] = Form.useForm();
    const [submitting, setSubmitting] = useState(false);

    useEffect(() => {
        if (open) {
            dispatch(fetchActiveNotices());
        }
    }, [open, dispatch]);

    const handleCreate = async () => {
        try {
            const values = await form.validateFields();
            setSubmitting(true);

            const payload = {
                ...values,
                expires_at: values.expires_at ? values.expires_at.format('YYYY-MM-DD HH:mm:ss') : null
            };

            await dispatch(createNotice(payload)).unwrap();
            message.success('通知发布成功');
            form.resetFields();
            dispatch(fetchActiveNotices());
        } catch (error) {
            if (error?.name !== 'ValidationError') {
                message.error('发布失败: ' + (error?.message || '未知错误'));
            }
        } finally {
            setSubmitting(false);
        }
    };

    const handleDelete = async (id) => {
        try {
            await dispatch(deleteNotice(id)).unwrap();
            message.success('通知已删除');
            dispatch(fetchActiveNotices());
        } catch (error) {
            message.error('删除失败: ' + error);
        }
    };

    return (
        <Modal
            title={<span><SoundOutlined style={{ marginRight: 8 }} />班级赛通知管理</span>}
            open={open}
            onCancel={onCancel}
            footer={null}
            width={700}
            destroyOnClose
        >
            <div className="notice-manager-content">
                <div style={{ marginBottom: 24, paddingBottom: 24, borderBottom: '1px solid #f0f0f0' }}>
                    <h4 style={{ marginBottom: 16 }}>发布新通知</h4>
                    <Form form={form} layout="vertical" onFinish={handleCreate}>
                        <Form.Item
                            name="content"
                            label="通知内容"
                            rules={[{ required: true, message: '请输入通知内容' }]}
                        >
                            <TextArea rows={2} placeholder="输入要在走马灯显示的通知文字..." maxLength={500} showCount />
                        </Form.Item>
                        <div style={{ display: 'flex', gap: '16px' }}>
                            <Form.Item name="priority" label="优先级" initialValue={0} style={{ flex: 1 }}>
                                <InputNumber style={{ width: '100%' }} placeholder="数字越大越靠前" />
                            </Form.Item>
                            <Form.Item name="expires_at" label="有效期至 (可选)" style={{ flex: 1 }}>
                                <DatePicker
                                    showTime
                                    style={{ width: '100%' }}
                                    placeholder="过期后自动隐藏"
                                    disabledDate={(current) => current && current < dayjs().startOf('day')}
                                />
                            </Form.Item>
                            <Form.Item label=" " style={{ alignSelf: 'flex-end' }}>
                                <Button type="primary" icon={<PlusOutlined />} onClick={handleCreate} loading={submitting}>
                                    发布
                                </Button>
                            </Form.Item>
                        </div>
                    </Form>
                </div>

                <div className="notice-list-section">
                    <h4 style={{ marginBottom: 16 }}>当前活跃通知 ({notices.length})</h4>
                    <List
                        loading={loading}
                        itemLayout="horizontal"
                        dataSource={notices}
                        renderItem={item => (
                            <List.Item
                                actions={[
                                    <Popconfirm title="确定删除此通知吗？" onConfirm={() => handleDelete(item.id)}>
                                        <Button type="link" danger icon={<DeleteOutlined />}>删除</Button>
                                    </Popconfirm>
                                ]}
                            >
                                <List.Item.Meta
                                    title={
                                        <Space>
                                            <span style={{ fontWeight: 500 }}>{item.content}</span>
                                            {item.priority > 0 && <Tag color="orange">置顶 {item.priority}</Tag>}
                                        </Space>
                                    }
                                    description={
                                        <Space split={<span>|</span>} style={{ fontSize: '12px', color: '#999' }}>
                                            <span>发布人: {item.created_by}</span>
                                            <span>发布时间: {dayjs(item.created_at).format('YYYY-MM-DD HH:mm')}</span>
                                            {item.expires_at && (
                                                <span style={{ color: dayjs(item.expires_at).isBefore(dayjs()) ? '#ff4d4f' : '#faad14' }}>
                                                    有效期至: {dayjs(item.expires_at).format('YYYY-MM-DD HH:mm')}
                                                </span>
                                            )}
                                        </Space>
                                    }
                                />
                            </List.Item>
                        )}
                        locale={{ emptyText: '暂无活跃通知' }}
                    />
                </div>
            </div>
        </Modal>
    );
};

export default NoticeManagerModal;
