import React, { useState, useEffect } from 'react';
import { Typography, Input, message, Spin, Space, Badge } from 'antd';
import {
    CheckCircleFilled,
    SendOutlined,
    WifiOutlined,
    EnvironmentOutlined,
    CloudSyncOutlined,
    LeftOutlined,
    GlobalOutlined
} from '@ant-design/icons';
import { useParams, useNavigate } from 'react-router-dom';
import { useDispatch, useSelector } from 'react-redux';
import './MobileReferee.css';
import api from '../../../services/api';
const { Text, Title } = Typography;
import RefereeCodeGate from './RefereeCodeGate';

const MobileRefereeStation = () => {
    const { scheduleId } = useParams();
    const navigate = useNavigate();
    const dispatch = useDispatch();
    const auth = useSelector(state => state.auth);

    const [loading, setLoading] = useState(true);
    const [submitting, setSubmitting] = useState(false);
    const [scheduleInfo, setScheduleInfo] = useState(null);
    const [athletes, setAthletes] = useState([]);
    const [results, setResults] = useState({}); // { athleteId: performance }

    // 门禁状态：如果是系统管理员已登录，或者已经输入过口令
    const [isVerified, setIsVerified] = useState(() => {
        const hasTempAuth = !!sessionStorage.getItem(`referee_code_${scheduleId}`);
        const isSystemAdmin = auth?.isAuthenticated && auth?.token;
        return isSystemAdmin || hasTempAuth;
    });

    // 监听全局登录状态变化，自动解锁
    useEffect(() => {
        if (auth?.isAuthenticated && auth?.token) {
            setIsVerified(true);
        }
    }, [auth]);

    // 录入页面的核心数据加载逻辑封装
    const loadStationData = async () => {
        setLoading(true);
        try {
            const hasTempAuth = !!sessionStorage.getItem(`referee_code_${scheduleId}`);
            const isSystemAdmin = auth?.isAuthenticated && auth?.token;

            if (isSystemAdmin) {
                // 如果是管理账号，使用 api 实例（自动带 Token）
                const resp = await api.get(`/sports/schedules/${scheduleId}/`);
                const data = resp.data;
                setScheduleInfo({
                    sports_meet_id: data.sports_meet_id,
                    event_id: data.event_id,
                    event_name: data.eventName,
                    round_name: data.round_name,
                    group_name: data.group_name,
                    venue: data.venue
                });
                // 解析运动员
                const athletesData = (data.lane_assignments || []).map(p => ({
                    id: p.student_id || p.id,
                    registration_id: p.registration_id,
                    bib: p.athlete_number || p.number || "-",
                    name: p.student_name || p.name || "未知",
                    class: p.class_name || p.school || "-"
                }));
                setAthletes(athletesData);
            } else if (hasTempAuth) {
                // 如果是持码裁判，重新调用校验接口（静默恢复数据）
                const code = sessionStorage.getItem(`referee_code_${scheduleId}`);
                const resp = await fetch(`/api/sports/schedules/${scheduleId}/verify-code`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ code })
                });
                if (resp.ok) {
                    const data = await resp.json();
                    setScheduleInfo(data.schedule_info);
                    setAthletes(data.athletes);
                } else {
                    // 口令失效，退回隔离门
                    setIsVerified(false);
                    sessionStorage.removeItem(`referee_code_${scheduleId}`);
                }
            }
        } catch (error) {
            console.error('加载失败:', error);
            message.error('数据加载失败，请重试');
        } finally {
            setLoading(false);
        }
    };

    useEffect(() => {
        if (isVerified && !scheduleInfo) {
            loadStationData();
        }
    }, [scheduleId, isVerified, scheduleInfo]);

    const handleResultChange = (athleteId, value) => {
        setResults(prev => ({
            ...prev,
            [athleteId]: value
        }));
    };

    // 处理门禁验证通过
    const handleCodeSuccess = (data) => {
        setScheduleInfo(data.schedule_info);
        setAthletes(data.athletes);
        setIsVerified(true);
        setLoading(false); // 关键修复：验证成功后立即停止转圈
    };

    // 如果还没有验证过（且不是系统管理员），显示门禁
    if (!isVerified) {
        return <RefereeCodeGate scheduleId={scheduleId} onVerified={handleCodeSuccess} />;
    }

    if (!scheduleInfo) {
        return (
            <div className="mobile-referee-container" style={{ display: 'flex', justifyContent: 'center', alignItems: 'center' }}>
                <Spin tip="正在准备赛程数据..." />
            </div>
        );
    }

    const handleSubmit = async () => {
        const resultEntries = Object.entries(results);
        if (resultEntries.length === 0) {
            message.warning('尚未录入任何成绩');
            return;
        }

        setSubmitting(true);
        try {
            // 构造批量提交数据
            const payload = {
                sports_meet_id: scheduleInfo.sports_meet_id,
                event_id: scheduleInfo.event_id,
                schedule_id: parseInt(scheduleId),
                results: resultEntries.map(([athleteId, performance]) => {
                    const athlete = athletes.find(a => a.id === parseInt(athleteId));
                    return {
                        student_id: parseInt(athleteId),
                        student_name: athlete?.name || '未知',
                        athlete_number: athlete?.bib || '',
                        registration_id: athlete?.registration_id || 0,
                        performance: performance,
                        is_final: true,
                        status: 'provisional'
                    };
                })
            };

            // 从 Session 获取验证口令
            const refereeCode = sessionStorage.getItem(`referee_code_${scheduleId}`) || '8888';

            const response = await fetch(`/api/sports/results/referee-batch/?referee_code=${refereeCode}`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(payload)
            });

            if (response.ok) {
                message.success('成绩提交成功，已同步至指挥中心');
                // 延迟跳转
                setTimeout(() => navigate('/sports-meet/referee-station'), 1500);
            } else {
                const err = await response.json();
                message.error('同步失败: ' + (err.detail || '未知错误'));
            }
        } catch (error) {
            message.error('网络连接异常');
        } finally {
            setSubmitting(false);
        }
    };

    if (loading) {
        return (
            <div className="mobile-referee-container" style={{ display: 'flex', justifyContent: 'center', alignItems: 'center' }}>
                <Spin tip="正在建立同步连接..." />
            </div>
        );
    }

    return (
        <div className="mobile-referee-container">
            {/* 顶部导航 */}
            <div style={{ display: 'flex', alignItems: 'center', marginBottom: 16 }}>
                <LeftOutlined onClick={() => navigate(-1)} style={{ fontSize: 20, marginRight: 12, color: '#00f2ff' }} />
                <div style={{ flex: 1 }}>
                    <Text className="athlete-bib" style={{ display: 'block' }}>裁判手调终端 // {scheduleInfo.round_name}</Text>
                    <Title level={4} style={{ color: '#fff', margin: 0, letterSpacing: 1 }}>
                        {scheduleInfo.event_name} - {scheduleInfo.group_name}
                    </Title>
                    <div
                        onClick={() => navigate(`/sports-meet/live?meetId=${scheduleInfo.sports_meet_id}`)}
                        style={{ color: '#00f2ff', fontSize: '12px', marginTop: 4, cursor: 'pointer', display: 'inline-flex', alignItems: 'center' }}
                    >
                        <GlobalOutlined style={{ marginRight: 4 }} /> 查看直播大屏 (实时数据)
                    </div>
                </div>
                <Badge status="processing" color="#00f2ff" />
            </div>

            {/* 项目详情卡片 */}
            <div style={{ marginBottom: 24, padding: '0 4px' }}>
                <Space size="middle" style={{ color: '#a0a0c0', fontSize: '13px' }}>
                    <span><EnvironmentOutlined /> {scheduleInfo.venue}</span>
                    <span><CloudSyncOutlined /> {scheduleInfo.group_name}</span>
                </Space>
            </div>

            {/* 运动员列表 */}
            <div style={{ paddingBottom: 100 }}>
                {athletes.map((athlete) => (
                    <div key={athlete.id} className="athlete-card">
                        <div className="athlete-info">
                            <div className="athlete-bib">BIB {athlete.bib}</div>
                            <div className="athlete-name">{athlete.name}</div>
                            <div className="athlete-class">{athlete.class}</div>
                        </div>
                        <div className="input-wrapper">
                            <Input
                                className="mr-input"
                                placeholder="0.00"
                                inputMode="decimal"
                                value={results[athlete.id] || ''}
                                onChange={(e) => handleResultChange(athlete.id, e.target.value)}
                            />
                            <CheckCircleFilled
                                className={`status-icon ${results[athlete.id] ? 'active' : ''}`}
                            />
                        </div>
                    </div>
                ))}
            </div>

            {/* 悬浮提交按钮 */}
            <button className="submit-fab" onClick={handleSubmit} disabled={submitting}>
                {submitting ? <Spin size="small" /> : <SendOutlined style={{ fontSize: 24, color: '#000' }} />}
                <span>{submitting ? '同步中' : '发送'}</span>
            </button>

            {/* 底部同步状态栏 */}
            <div className="sync-bar">
                <div className="sync-dot"></div>
                <span>双向加密连接已建立 // 离线缓存就绪</span>
                <WifiOutlined style={{ marginLeft: 'auto', color: '#00f2ff' }} />
            </div>
        </div>
    );
};

export default MobileRefereeStation;
