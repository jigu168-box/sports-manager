import React from 'react';
import { Typography, Space } from 'antd';
import { QRCodeCanvas } from 'qrcode.react';
import {
    FireOutlined,
    TrophyOutlined,
    LineChartOutlined,
    GlobalOutlined
} from '@ant-design/icons';

const { Title, Text } = Typography;

const LivePromotionPoster = ({ sportsMeetName, sportsMeetId }) => {

    const getLiveUrl = () => {
        let host = window.location.host;
        // 自动识别局域网 IP 以便手机访问
        if (host.includes('localhost') || host.includes('127.0.0.1')) {
            host = '192.168.32.187:5173';
        }
        const protocol = window.location.protocol;
        return `${protocol}//${host}/sports-meet/live?meetId=${sportsMeetId}`;
    };

    return (
        <div style={{
            maxWidth: '800px',
            margin: '0 auto',
            padding: '40px',
            border: '4px solid #00f2ff',
            borderRadius: '24px',
            background: '#ffffff',
            textAlign: 'center',
            position: 'relative',
            overflow: 'hidden'
        }}>
            {/* 饰纹背景 */}
            <div style={{
                position: 'absolute',
                top: -100,
                right: -100,
                width: 300,
                height: 300,
                background: 'rgba(0, 242, 255, 0.05)',
                borderRadius: '50%',
                zIndex: 0
            }} />

            <div style={{ position: 'relative', zIndex: 1 }}>
                <div style={{ marginBottom: 30 }}>
                    <Text strong style={{ letterSpacing: 4, color: '#666', fontSize: 16 }}>OFFICIAL LIVE DASHBOARD</Text>
                    <Title level={1} style={{ marginTop: 8, fontSize: 42, color: '#1a1a1a' }}>{sportsMeetName}</Title>
                    <div style={{ height: 4, width: 80, background: '#00f2ff', margin: '20px auto' }} />
                </div>

                <Title level={2} style={{ marginBottom: 40, color: '#0072ff' }}>掌上赛事直播间 · 正式开启</Title>

                <div style={{
                    display: 'flex',
                    justifyContent: 'center',
                    alignItems: 'center',
                    gap: 60,
                    margin: '40px 0'
                }}>
                    {/* 左侧功能点 */}
                    <div style={{ textAlign: 'left' }}>
                        <Space direction="vertical" size="large">
                            <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
                                <FireOutlined style={{ fontSize: 24, color: '#ff4d4f' }} />
                                <div>
                                    <Text strong style={{ fontSize: 18 }}>实时战报</Text><br />
                                    <Text type="secondary">赛果录入秒级同步</Text>
                                </div>
                            </div>
                            <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
                                <TrophyOutlined style={{ fontSize: 24, color: '#ffd700' }} />
                                <div>
                                    <Text strong style={{ fontSize: 18 }}>积分榜单</Text><br />
                                    <Text type="secondary">班级荣誉实时追逐</Text>
                                </div>
                            </div>
                            <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
                                <LineChartOutlined style={{ fontSize: 24, color: '#00d2ff' }} />
                                <div>
                                    <Text strong style={{ fontSize: 18 }}>纪录追踪</Text><br />
                                    <Text type="secondary">见证每一个历史时刻</Text>
                                </div>
                            </div>
                        </Space>
                    </div>

                    {/* QR Code */}
                    <div style={{
                        padding: 20,
                        border: '2px dashed #00f2ff',
                        borderRadius: 16,
                        background: '#f8feff'
                    }}>
                        <QRCodeCanvas
                            value={getLiveUrl()}
                            size={200}
                            style={{ margin: '0 auto' }}
                        />
                        <div style={{ marginTop: 12 }}>
                            <Text strong style={{ color: '#0072ff' }}>扫码即刻接入</Text>
                        </div>
                    </div>
                </div>

                <div style={{ marginTop: 50, padding: 20, background: '#f5f5f5', borderRadius: 12 }}>
                    <Space size="large" style={{ color: '#888' }}>
                        <span><GlobalOutlined /> 无需下载</span>
                        <span>•</span>
                        <span>无需登录</span>
                        <span>•</span>
                        <span>全校共享</span>
                    </Space>
                </div>

                <div style={{ marginTop: 40, fontSize: 12, color: '#ccc' }}>
                    体育数字化教学平台 // 指挥中心系统输出
                </div>
            </div>
        </div>
    );
};

export default LivePromotionPoster;
