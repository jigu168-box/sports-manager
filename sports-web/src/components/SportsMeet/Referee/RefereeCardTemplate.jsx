import React from 'react';
import { QRCodeSVG } from 'qrcode.react';
import { Row, Col, Typography, Divider } from 'antd';

const { Text, Title } = Typography;

/**
 * 裁判证打印模板 - 专业重制版
 * 布局：项目名称大字居中，下方显示小字口令，极致减少留白
 */
const RefereeCardTemplate = React.forwardRef(({ referees, events, sportsMeetName }, ref) => {
    const baseUrl = window.location.origin;

    return (
        <div ref={ref} className="referee-cards-print-container">
            {referees.map((referee, index) => (
                <div key={referee.id} className="referee-card-v2">
                    <div className="card-top-banner">
                        <div className="meet-name">{sportsMeetName}</div>
                        <div className="card-type-label">裁 判 证</div>
                    </div>

                    <div className="card-content">
                        {/* 个人身份区 */}
                        <div className="identity-section">
                            <div className="referee-main-info">
                                <div className="name-box">
                                    <span className="label">裁判姓名</span>
                                    <span className="value">{referee.name}</span>
                                </div>
                                <div className="role-box">
                                    <span className="label">主要职责</span>
                                    <span className="value">{referee.work_type || '现场裁判'}</span>
                                </div>
                            </div>
                            <div className="qr-section">
                                <QRCodeSVG
                                    value={`${baseUrl}/referee-station`}
                                    size={64}
                                    level="M"
                                />
                                <div className="qr-hint">扫码录分</div>
                            </div>
                        </div>

                        <Divider className="modern-divider">负责项目及录入口令</Divider>

                        {/* 核心项目展示区 - 极致重点突出 */}
                        <div className="exclusive-assignments">
                            {(referee.assigned_events || []).length > 0 ? (
                                (referee.assigned_events || []).map(id => {
                                    const event = events.find(e => e.id === id);
                                    return (
                                        <div key={id} className="event-focus-box">
                                            <div className="event-focus-name">{event?.name || '未知项目'}</div>
                                            <div className="event-focus-code">
                                                <span className="code-label">录入口令：</span>
                                                <span className="code-value">{event?.referee_code || '8888'}</span>
                                            </div>
                                        </div>
                                    );
                                })
                            ) : (
                                <div className="no-assignment">未分配具体项目</div>
                            )}
                        </div>
                    </div>

                    <div className="card-bottom-footer">
                        <div className="footer-warning">请妥善保管证件，口令仅限本人使用</div>
                        <div className="footer-org">全能数字化运动会组委会</div>
                    </div>
                </div>
            ))}

            <style>{`
                .referee-cards-print-container {
                    padding: 40px;
                    display: grid;
                    grid-template-columns: repeat(2, 1fr);
                    gap: 30px;
                    background: #fff;
                }
                
                .referee-card-v2 {
                    width: 320px;
                    height: 500px;
                    border: 2px solid #1890ff;
                    border-radius: 12px;
                    overflow: hidden;
                    display: flex;
                    flex-direction: column;
                    background: #fff;
                    page-break-inside: avoid;
                    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial;
                }

                .card-top-banner {
                    background: linear-gradient(135deg, #1890ff 0%, #0050b3 100%);
                    color: #fff;
                    padding: 20px 15px;
                    text-align: center;
                    border-bottom: 4px solid #ffd666;
                }

                .meet-name {
                    font-size: 14px;
                    opacity: 0.9;
                    margin-bottom: 5px;
                    white-space: nowrap;
                    overflow: hidden;
                    text-overflow: ellipsis;
                }

                .card-type-label {
                    font-size: 32px;
                    font-weight: 800;
                    letter-spacing: 12px;
                    text-shadow: 0 2px 4px rgba(0,0,0,0.2);
                }

                .card-content {
                    flex: 1;
                    padding: 20px;
                    display: flex;
                    flex-direction: column;
                }

                .identity-section {
                    display: flex;
                    justify-content: space-between;
                    align-items: center;
                    margin-bottom: 10px;
                }

                .referee-main-info {
                    flex: 1;
                }

                .name-box .label, .role-box .label {
                    display: block;
                    font-size: 12px;
                    color: #8c8c8c;
                    margin-bottom: 2px;
                }

                .name-box .value {
                    font-size: 24px;
                    font-weight: bold;
                    color: #262626;
                }

                .role-box {
                    margin-top: 8px;
                }

                .role-box .value {
                    font-size: 16px;
                    color: #595959;
                }

                .qr-section {
                    text-align: center;
                    border-left: 1px solid #f0f0f0;
                    padding-left: 15px;
                }

                .qr-hint {
                    font-size: 10px;
                    color: #1890ff;
                    margin-top: 4px;
                    font-weight: bold;
                }

                .modern-divider {
                    margin: 15px 0 !important;
                    font-size: 12px !important;
                    color: #bfbfbf !important;
                }

                .exclusive-assignments {
                    flex: 1;
                    display: flex;
                    flex-direction: column;
                    justify-content: center;
                    gap: 15px;
                }

                .event-focus-box {
                    background: #f0f5ff;
                    border: 1px dashed #91d5ff;
                    border-radius: 8px;
                    padding: 15px;
                    text-align: center;
                }

                .event-focus-name {
                    font-size: 36px;
                    font-weight: 900;
                    color: #003a8c;
                    line-height: 1.2;
                    margin-bottom: 8px;
                }

                .event-focus-code {
                    background: #fff;
                    display: inline-block;
                    padding: 4px 12px;
                    border-radius: 20px;
                    border: 1px solid #1890ff;
                }

                .code-label {
                    font-size: 12px;
                    color: #8c8c8c;
                }

                .code-value {
                    font-size: 18px;
                    font-weight: bold;
                    color: #cf1322;
                    font-family: 'Courier New', Courier, monospace;
                }

                .no-assignment {
                    text-align: center;
                    color: #bfbfbf;
                    font-style: italic;
                }

                .card-bottom-footer {
                    padding: 15px;
                    background: #fafafa;
                    border-top: 1px solid #f0f0f0;
                    text-align: center;
                }

                .footer-warning {
                    font-size: 10px;
                    color: #ff4d4f;
                    margin-bottom: 2px;
                }

                .footer-org {
                    font-size: 11px;
                    color: #8c8c8c;
                    font-weight: 500;
                }

                @media print {
                    .referee-cards-print-container {
                        padding: 0;
                        gap: 10px;
                    }
                    .referee-card-v2 {
                        box-shadow: none;
                        -webkit-print-color-adjust: exact;
                        print-color-adjust: exact;
                    }
                }
            `}</style>
        </div>
    );
});

export default RefereeCardTemplate;
