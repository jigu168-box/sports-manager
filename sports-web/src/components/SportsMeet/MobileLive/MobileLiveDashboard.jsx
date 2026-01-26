import React, { useState, useEffect } from 'react';
import { Space, Spin, Empty, Badge } from 'antd';
import {
    TrophyOutlined,
    FireOutlined,
    AppstoreOutlined,
    SyncOutlined,
    SearchOutlined
} from '@ant-design/icons';
import BroadcastStrip from '../Common/BroadcastStrip';
import './MobileLive.css';

const MobileLiveDashboard = ({ sportsMeetId }) => {
    const [activeTab, setActiveTab] = useState('results'); // 'results', 'standings'
    const [overview, setOverview] = useState(null);
    const [results, setResults] = useState([]);
    const [standings, setStandings] = useState([]);
    const [loading, setLoading] = useState(true);
    const [refreshing, setRefreshing] = useState(false);

    const fetchData = async (isManual = false) => {
        if (isManual) setRefreshing(true);
        else setLoading(true);

        try {
            const [ovResp, resResp, stdResp] = await Promise.all([
                fetch(`/api/sports/live/overview?sports_meet_id=${sportsMeetId}`),
                fetch(`/api/sports/live/recent-results?sports_meet_id=${sportsMeetId}`),
                fetch(`/api/sports/live/standings?sports_meet_id=${sportsMeetId}`)
            ]);

            if (ovResp.ok) setOverview(await ovResp.json());
            if (resResp.ok) setResults(await resResp.json());
            if (stdResp.ok) setStandings(await stdResp.json());
        } catch (error) {
            console.error('Fetch error:', error);
        } finally {
            setLoading(false);
            setRefreshing(false);
        }
    };

    useEffect(() => {
        if (sportsMeetId) {
            fetchData();
            // 自动每 30 秒刷新一次
            const timer = setInterval(() => fetchData(), 30000);
            return () => clearInterval(timer);
        }
    }, [sportsMeetId]);

    if (loading && !overview) {
        return (
            <div className="mobile-live-container" style={{ display: 'flex', justifyContent: 'center', alignItems: 'center' }}>
                <Spin tip="正在接入直播流..." sign="large" />
            </div>
        );
    }

    return (
        <div className="mobile-live-container">
            {/* Header */}
            <div className="live-header">
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                    <div className="live-title">口袋直播间</div>
                    <SyncOutlined
                        spin={refreshing}
                        onClick={() => fetchData(true)}
                        style={{ color: '#00f2ff', fontSize: 18 }}
                    />
                </div>
                <div className="live-progress-container">
                    <div className="progress-header">
                        <span>{overview?.sports_meet_name || '运动会'}</span>
                        <span>进度 {overview?.progress_percentage}%</span>
                    </div>
                    <div className="progress-bar-bg">
                        <div className="progress-bar-fill" style={{ width: `${overview?.progress_percentage}%` }}></div>
                    </div>
                    <div style={{ marginTop: 12, display: 'flex', gap: 16, fontSize: 12, color: '#a0a0c0' }}>
                        <span>🔥 产生项目: {overview?.finished_events}/{overview?.total_events}</span>
                        <span>🏆 破纪录: {overview?.records_broken}</span>
                    </div>
                </div>
            </div>

            {/* 实时公告条 */}
            <div style={{ margin: '0 12px 12px 12px' }}>
                <BroadcastStrip sportsMeetId={sportsMeetId} target="mobile_live" />
            </div>

            {/* Tabs */}
            <div className="live-tabs">
                <div className={`live-tab ${activeTab === 'results' ? 'active' : ''}`} onClick={() => setActiveTab('results')}>
                    <FireOutlined /> 实时战报
                </div>
                <div className={`live-tab ${activeTab === 'standings' ? 'active' : ''}`} onClick={() => setActiveTab('standings')}>
                    <TrophyOutlined /> 积分榜
                </div>
            </div>

            {/* Content */}
            <div className="live-content">
                {activeTab === 'results' && (
                    <>
                        {results.length === 0 ? <Empty description="暂无比赛成绩" /> : (
                            results.map((item, idx) => (
                                <div className="result-card" key={idx} style={{ animationDelay: `${idx * 0.1}s` }}>
                                    <div className="result-card-header">
                                        <span className="result-event-name">{item.event_name}</span>
                                        <Badge status="success" text="已完赛" style={{ color: '#52c41a' }} />
                                    </div>
                                    <div className="winner-list">
                                        {item.winners.map((winner, widx) => (
                                            <div className="winner-row" key={widx}>
                                                <div className={`winner-rank rank-${winner.rank}`}>{winner.rank}</div>
                                                <div className="winner-info">
                                                    <div className="winner-name">
                                                        {winner.name}
                                                        {winner.is_record && <span className="record-tag">破纪录</span>}
                                                    </div>
                                                    <div className="winner-class">{winner.class}</div>
                                                </div>
                                                <div className="winner-performance">{winner.performance}</div>
                                            </div>
                                        ))}
                                    </div>
                                </div>
                            ))
                        )}
                    </>
                )}

                {activeTab === 'standings' && (
                    <div className="standings-list" style={{ animation: 'slideIn 0.5s ease-out' }}>
                        {standings.length === 0 ? <Empty description="积分统计中..." /> : (
                            standings.map((team, idx) => (
                                <div className="standing-row" key={idx}>
                                    <div className={`standing-rank ${idx < 3 ? 'rank-top' : ''}`}>
                                        {idx === 0 ? '🥇' : idx === 1 ? '🥈' : idx === 2 ? '🥉' : team.rank}
                                    </div>
                                    <div className="standing-name">{team.class_name}</div>
                                    <div className="standing-points">
                                        {team.total_points}
                                        <span className="standing-points-unit">分</span>
                                    </div>
                                </div>
                            ))
                        )}
                        <div style={{ textAlign: 'center', padding: 20, color: '#606080', fontSize: 12 }}>
                            -- 仅显示前 20 名班级 --
                        </div>
                    </div>
                )}
            </div>

            {/* Footer Status */}
            <div style={{ padding: '20px 0', textAlign: 'center', color: '#404060', fontSize: 11 }}>
                <SyncOutlined style={{ marginRight: 4 }} />
                数据实时同步中 // 最后更新: {new Date().toLocaleTimeString()}
            </div>
        </div>
    );
};

export default MobileLiveDashboard;
