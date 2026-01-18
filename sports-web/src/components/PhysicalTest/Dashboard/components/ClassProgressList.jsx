import React from 'react';
import { Card, List, Progress, Typography, Tag, Space } from 'antd';
import { BarChartOutlined } from '@ant-design/icons';

const { Text } = Typography;

const ClassProgressList = ({ classes = [] }) => {
    return (
        <Card
            title={null} // Remove internal title since external title is used
            variant="borderless"
            className="kpi-card kpi-blue"
            style={{ height: '100%', display: 'flex', flexDirection: 'column' }} // Full height flex container
            styles={{
                body: {
                    flex: 1,
                    padding: '12px 16px 12px 24px',
                    overflow: 'hidden',
                    display: 'flex',
                    flexDirection: 'column'
                }
            }}
        >
            <div className="class-list-scroll-container">
                {classes.map((item, index) => (
                    <div key={index} style={{ padding: '12px 0', borderBottom: '1px solid #f0f0f0' }}>
                        <div style={{ width: '100%' }}>
                            <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 4 }}>
                                <Space>
                                    <Text strong>{index + 1}. {item.grade}{item.className}</Text>
                                    {item.percent === 100 ? (
                                        <Tag color="green">已完成</Tag>
                                    ) : item.percent > 0 ? (
                                        <Tag color="blue">进行中</Tag>
                                    ) : (
                                        <Tag color="default">未开始</Tag>
                                    )}
                                </Space>
                                <Text type="secondary">{item.testedStudents}/{item.totalStudents}</Text>
                            </div>
                            <Progress
                                percent={item.percent}
                                strokeColor={item.percent === 100 ? "#52c41a" : "#1890ff"}
                                size="small"
                            />
                        </div>
                    </div>
                ))}
            </div>
        </Card>
    );
};

export default ClassProgressList;
