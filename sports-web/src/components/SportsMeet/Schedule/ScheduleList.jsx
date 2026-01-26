import React from 'react';
import { Table, Tag, Button, Space, Popconfirm, Tooltip } from 'antd';
import { EditOutlined, DeleteOutlined, ClockCircleOutlined, EnvironmentOutlined } from '@ant-design/icons';
import dayjs from 'dayjs';

const ScheduleList = ({ data, loading, onEdit, onDelete, eventsMap = {} }) => {

    const columns = [
        {
            title: '时间',
            dataIndex: 'scheduled_time',
            key: 'time',
            width: 140,
            render: (text, record) => (
                <div>
                    <div style={{ fontWeight: 'bold' }}>{dayjs(record.scheduled_date).format('MM-DD')}</div>
                    <div style={{ color: '#666' }}>{dayjs(text).format('HH:mm')}</div>
                </div>
            ),
            sorter: (a, b) => dayjs(a.scheduled_time).unix() - dayjs(b.scheduled_time).unix(),
        },
        {
            title: '项目',
            dataIndex: 'event_id',
            key: 'event',
            render: (id) => {
                const evt = eventsMap[id];
                return evt ? <span>{evt.name} <Tag>{evt.gender === 'male' ? '男' : '女'}</Tag></span> : '未知项目';
            }
        },
        {
            title: '轮次/分组',
            key: 'round',
            render: (_, record) => (
                <span>
                    <Tag color="geekblue">{record.round_name}</Tag>
                    {record.group_name && <span style={{ marginLeft: 4 }}>{record.group_name}</span>}
                </span>
            )
        },
        {
            title: '场地',
            dataIndex: 'venue',
            key: 'venue',
            render: (text) => <span><EnvironmentOutlined /> {text}</span>
        },
        {
            title: '状态',
            dataIndex: 'status',
            key: 'status',
            render: (status) => {
                let color = 'default';
                let text = '未开始';
                if (status === 'ongoing') { color = 'processing'; text = '进行中'; }
                if (status === 'completed') { color = 'success'; text = '已结束'; }
                return <Tag color={color}>{text}</Tag>;
            }
        },
        {
            title: '操作',
            key: 'action',
            render: (_, record) => (
                <Space size="small">
                    <Button
                        type="text"
                        icon={<EditOutlined />}
                        onClick={() => onEdit(record)}
                    />
                    <Popconfirm
                        title="确认删除该赛程?"
                        onConfirm={() => onDelete(record.id)}
                        okText="删除"
                        cancelText="取消"
                    >
                        <Button type="text" danger icon={<DeleteOutlined />} />
                    </Popconfirm>
                </Space>
            )
        }
    ];

    return (
        <Table
            columns={columns}
            dataSource={data}
            rowKey="id"
            loading={loading}
            pagination={{ pageSize: 15 }}
        />
    );
};

export default ScheduleList;
