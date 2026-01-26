import React from 'react';
import { SoundOutlined } from '@ant-design/icons';
import './NoticeMarquee.css';

const NoticeMarquee = ({ notices = [] }) => {
    if (!notices || notices.length === 0) {
        return (
            <div className="notice-marquee-container empty">
                <SoundOutlined className="notice-icon" />
                <span className="notice-placeholder">暂无最新通知公告</span>
            </div>
        );
    }

    // 将所有通知拼接成一个长字符串，用间隔符分开
    const combinedNotice = notices.map(n => n.content).join(' ｜ ');

    return (
        <div className="notice-marquee-container">
            <div className="notice-label">
                <SoundOutlined className="notice-icon animated-pulse" />
                <span className="label-text">最新通知</span>
            </div>
            <div className="marquee-content-wrapper">
                <div className="marquee-text-flow">
                    <span className="marquee-item">{combinedNotice}</span>
                    <span className="marquee-item">{combinedNotice}</span>
                </div>
            </div>
        </div>
    );
};

export default NoticeMarquee;
