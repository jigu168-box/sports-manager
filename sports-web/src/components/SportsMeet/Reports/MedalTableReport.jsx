import React from 'react';
import { Table, Typography } from 'antd';
import { smartFormatClassName } from '../../../utils/sportsMeetUtils';

const { Title } = Typography;

const MedalTableReport = ({ data, sportsMeetName }) => {
    const columns = [
        {
            title: '排名', dataIndex: 'rank', key: 'rank', width: 80, align: 'center',
            render: (t, r, i) => i + 1
        },
        {
            title: '班级',
            dataIndex: 'class_name',
            key: 'class_name',
            align: 'center',
            render: (text, record) => smartFormatClassName({
                className: text,
                grade: record.grade,
                classCode: record.class_code
            })
        },
        { title: '金牌', dataIndex: 'gold', key: 'gold', align: 'center' },
        { title: '银牌', dataIndex: 'silver', key: 'silver', align: 'center' },
        { title: '铜牌', dataIndex: 'bronze', key: 'bronze', align: 'center' },
        {
            title: '总分', dataIndex: 'total_points', key: 'total_points', align: 'center',
            render: (v) => <span style={{ fontWeight: 'bold' }}>{v}</span>
        },
    ];

    return (
        <div className="print-area">
            <div style={{ textAlign: 'center', marginBottom: 20 }}>
                <Title level={3}>{sportsMeetName || '运动会'} - 团体总分榜</Title>
                <p>打印时间: {new Date().toLocaleString()}</p>
            </div>
            <Table
                columns={columns}
                dataSource={data}
                rowKey="class_id"
                pagination={false}
                bordered
                size="small"
            />
        </div>
    );
};

export default MedalTableReport;
