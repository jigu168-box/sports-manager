import React, { useState } from 'react';
import { Input, Button, message, Space } from 'antd';
import { LockOutlined, RightCircleOutlined, InfoCircleOutlined } from '@ant-design/icons';

const RefereeCodeGate = ({ scheduleId, onVerified }) => {
    const [code, setCode] = useState('');
    const [loading, setLoading] = useState(false);

    const handleVerify = async () => {
        if (!code) {
            message.warning('请输入检录口令');
            return;
        }

        setLoading(true);
        try {
            const response = await fetch(`/api/sports/schedules/${scheduleId}/verify-code`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ code })
            });

            const data = await response.json();

            if (response.ok) {
                message.success('口令验证成功，欢迎接入指挥系统');
                // 将口令暂存在 Session 中，供后续提交成绩时校验
                sessionStorage.setItem(`referee_code_${scheduleId}`, code);
                onVerified(data);
            } else {
                message.error(data.detail || '口令错误');
            }
        } catch (error) {
            message.error('连接服务器失败');
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="mobile-referee-container" style={{
            display: 'flex',
            flexDirection: 'column',
            justifyContent: 'center',
            alignItems: 'center',
            textAlign: 'center'
        }}>
            <div className="gate-glow-circle" />

            <Space direction="vertical" size="large" style={{ width: '100%', maxWidth: 300, zIndex: 10 }}>
                <div style={{ marginBottom: 40 }}>
                    <div className="pulse" style={{
                        width: 80, height: 80, borderRadius: 40,
                        background: 'rgba(0, 242, 255, 0.1)',
                        display: 'flex', alignItems: 'center', justifyContent: 'center',
                        margin: '0 auto 20px',
                        border: '1px solid var(--mr-accent)'
                    }}>
                        <LockOutlined style={{ fontSize: 32, color: 'var(--mr-accent)' }} />
                    </div>
                    <h2 style={{ color: '#fff', marginBottom: 8, letterSpacing: 2 }}>系统门禁</h2>
                    <p style={{ color: 'var(--mr-text-dim)', fontSize: 13 }}>请输入该项目的录入口令以开启权限</p>
                </div>

                <Input
                    className="mr-input"
                    placeholder="请输入 4-6 位口令"
                    maxLength={10}
                    value={code}
                    onChange={e => setCode(e.target.value.toUpperCase())}
                    onPressEnter={handleVerify}
                    style={{ fontSize: 24, padding: '12px 0' }}
                />

                <Button
                    type="primary"
                    size="large"
                    block
                    icon={<RightCircleOutlined />}
                    onClick={handleVerify}
                    loading={loading}
                    style={{
                        height: 54,
                        background: 'linear-gradient(135deg, #00f2ff 0%, #00aaff 100%)',
                        border: 'none',
                        color: '#000',
                        fontWeight: 'bold',
                        fontSize: 16,
                        borderRadius: 8,
                        marginTop: 20
                    }}
                >
                    解除锁定
                </Button>

                <div style={{ marginTop: 40, color: 'var(--mr-text-dim)', fontSize: 12 }}>
                    <InfoCircleOutlined style={{ marginRight: 4 }} />
                    口令通常印在纸质检录单的页眉处
                </div>
            </Space>

            <style dangerouslySetInnerHTML={{
                __html: `
                .gate-glow-circle {
                    position: absolute;
                    width: 300px;
                    height: 300px;
                    background: radial-gradient(circle, rgba(0, 242, 255, 0.1) 0%, transparent 70%);
                    pointer-events: none;
                }
            `}} />
        </div>
    );
};

export default RefereeCodeGate;
