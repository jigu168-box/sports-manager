import React, { useState, useEffect } from 'react';
import { SoundOutlined, InfoCircleOutlined, WarningOutlined } from '@ant-design/icons';
import api from '../../../services/api';
import './BroadcastStrip.css';

const BroadcastStrip = ({ sportsMeetId, target }) => {
    const [broadcasts, setBroadcasts] = useState([]);
    const [currentIndex, setCurrentIndex] = useState(0);

    const fetchBroadcasts = async () => {
        if (!sportsMeetId) return;
        try {
            const resp = await api.get(`/sports/broadcasts/?sports_meet_id=${sportsMeetId}&active_only=true`);
            // Filter by target
            const filtered = resp.data.filter(b => b.targets.includes(target));
            setBroadcasts(filtered);
        } catch (e) {
            console.error('Fetch broadcasts failed', e);
        }
    };

    useEffect(() => {
        fetchBroadcasts();
        const timer = setInterval(fetchBroadcasts, 10000); // 10s poll
        return () => clearInterval(timer);
    }, [sportsMeetId, target]);

    useEffect(() => {
        if (broadcasts.length > 1) {
            const cycle = setInterval(() => {
                setCurrentIndex(prev => (prev + 1) % broadcasts.length);
            }, 5000); // 5s cycle
            return () => clearInterval(cycle);
        }
    }, [broadcasts]);

    if (broadcasts.length === 0) return null;

    const current = broadcasts[currentIndex];

    return (
        <div className={`broadcast-strip broadcast-type-${current.type}`}>
            <div className="broadcast-icon">
                {current.type === 'emergency' ? <WarningOutlined /> : (current.type === 'activity' ? <InfoCircleOutlined /> : <SoundOutlined />)}
            </div>
            <div className="broadcast-label">
                {current.type === 'emergency' ? '紧急通知' : (current.type === 'activity' ? '赛事动态' : '公告')}
            </div>
            <div className="broadcast-content">
                <div key={current.id} className="marquee-text">
                    {current.content}
                </div>
            </div>
        </div>
    );
};

export default BroadcastStrip;
