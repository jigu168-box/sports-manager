import React, { useState, useEffect } from 'react';
import { useSearchParams } from 'react-router-dom';
import MobileLiveDashboard from '../../components/SportsMeet/MobileLive/MobileLiveDashboard';
import { Spin, Alert } from 'antd';

const MobileLivePage = () => {
    const [searchParams] = useSearchParams();
    const [meetId, setMeetId] = useState(searchParams.get('meetId'));
    const [loading, setLoading] = useState(!meetId);
    const [error, setError] = useState(null);

    useEffect(() => {
        const discoverMeet = async () => {
            if (meetId) return;

            try {
                // 公开获取运动会列表
                const resp = await fetch('/api/sports/meets/');
                if (resp.ok) {
                    const data = await resp.json();
                    const items = data.items || [];
                    // 优先找进行中的
                    const active = items.find(m => m.status === 'in_progress') || items[0];
                    if (active) {
                        setMeetId(active.id);
                    } else {
                        setError('当前暂无活跃的运动会赛事');
                    }
                } else {
                    setError('无法连接至赛事中心');
                }
            } catch (err) {
                setError('网络连接异常');
            } finally {
                setLoading(false);
            }
        };

        discoverMeet();
    }, [meetId]);

    if (loading) {
        return (
            <div style={{ height: '100vh', display: 'flex', justifyContent: 'center', alignItems: 'center', background: '#0a0a14' }}>
                <Spin tip="寻找并接入赛场信号..." />
            </div>
        );
    }

    if (error) {
        return (
            <div style={{ padding: 40, background: '#0a0a14', minHeight: '100vh' }}>
                <Alert message="直播间信号中断" description={error} type="error" showIcon />
            </div>
        );
    }

    return <MobileLiveDashboard sportsMeetId={meetId} />;
};

export default MobileLivePage;
