import React from 'react';
import { Card, Progress, Typography, Empty } from 'antd';

const { Text } = Typography;

const ItemProgressGrid = ({ items = [] }) => {
    if (!items || items.length === 0) {
        return <Card><Empty description="暂无项目进度数据" /></Card>;
    }

    return (
        <div className="item-grid" style={{ marginTop: 16 }}>
            {items.map((item, index) => (
                <div key={index} className="item-progress-card">
                    <div className="item-name">{item.item}</div>
                    <Progress
                        percent={item.percent}
                        size="small"
                        status={item.percent === 100 ? "success" : "active"}
                        strokeColor={item.percent === 100 ? "#52c41a" : "#1890ff"}
                    />
                    <div style={{ marginTop: 8, display: 'flex', justifyContent: 'space-between' }}>
                        <Text type="secondary" style={{ fontSize: '12px' }}>
                            已测: {item.count}
                        </Text>
                        <Text type="secondary" style={{ fontSize: '12px' }}>
                            总计: {item.total}
                        </Text>
                    </div>
                </div>
            ))}
        </div>
    );
};

export default ItemProgressGrid;
