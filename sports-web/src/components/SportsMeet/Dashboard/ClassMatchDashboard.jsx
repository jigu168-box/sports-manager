import React, { useState, useEffect } from 'react';
import { Card, Calendar, Badge, List, Tag, Empty, Spin, Button } from 'antd';
import { CalendarOutlined, EnvironmentOutlined, TeamOutlined, ClockCircleOutlined, SettingOutlined } from '@ant-design/icons';
import { useNavigate } from 'react-router-dom';
import { useSelector, useDispatch } from 'react-redux';
import { fetchClassMatchCalendar, fetchActiveNotices } from '../../../store/classMatchSlice';
import dayjs from 'dayjs';
import NoticeMarquee from './NoticeMarquee';
import './ClassMatchDashboard.css';

const ClassMatchDashboard = ({ onDateSelect }) => {
    const dispatch = useDispatch();
    const navigate = useNavigate();
    const { calendarData = {}, notices = [], loading = false } = useSelector(state => {
        // console.log('Dashboard - ClassMatch state:', state.classMatch);
        return state.classMatch || {};
    });

    const [selectedDate, setSelectedDate] = useState(dayjs().format('YYYY-MM-DD'));
    const [allMonthMatches, setAllMonthMatches] = useState([]);

    useEffect(() => {
        const startDate = dayjs(selectedDate).startOf('month').format('YYYY-MM-DD');
        const endDate = dayjs(selectedDate).endOf('month').format('YYYY-MM-DD');
        dispatch(fetchClassMatchCalendar({ startDate, endDate }));
    }, [dispatch, dayjs(selectedDate).format('YYYY-MM')]);

    useEffect(() => {
        if (calendarData) {
            // 汇总本月所有比赛
            const matches = [];
            Object.keys(calendarData).forEach(date => {
                const dayMatches = calendarData[date].matches || [];
                dayMatches.forEach(m => {
                    matches.push({
                        ...m,
                        full_date: date
                    });
                });
            });
            // 按日期和时间排序
            matches.sort((a, b) => {
                const dateTimeA = `${a.full_date} ${a.start_time}`;
                const dateTimeB = `${b.full_date} ${b.start_time}`;
                return dateTimeA.localeCompare(dateTimeB);
            });
            // console.log("Dashboard - Processed Matches:", matches);
            setAllMonthMatches(matches);
        }
    }, [calendarData]);

    useEffect(() => {
        dispatch(fetchActiveNotices());
    }, [dispatch]);

    const dateCellRender = (value) => {
        const dateStr = value.format('YYYY-MM-DD');
        const dayData = calendarData[dateStr];
        if (dayData && dayData.total_matches > 0) {
            return (
                <div className="calendar-event-dot">
                    <Badge status="processing" color="#1890ff" />
                </div>
            );
        }
        return null;
    };

    const handleSelect = (newValue) => {
        const dateStr = newValue.format('YYYY-MM-DD');
        setSelectedDate(dateStr);
    };

    const getStatusTag = (status) => {
        const statusMap = {
            'scheduled': { color: 'blue', text: '待开始' },
            'ongoing': { color: 'green', text: '进行中' },
            'completed': { color: 'default', text: '已完成' },
            'cancelled': { color: 'red', text: '已取消' }
        };
        const config = statusMap[status] || { color: 'default', text: status };
        return <Tag color={config.color} className="status-tag">{config.text}</Tag>;
    };

    return (
        <div className="class-match-dashboard">
            <div className="dashboard-header">
                <h3 className="db-title">
                    <CalendarOutlined style={{ marginRight: 8 }} />
                    班级赛进度
                </h3>
                <Button
                    type="link"
                    size="small"
                    icon={<SettingOutlined />}
                    onClick={() => navigate('/class-match/management')}
                    className="manage-btn"
                >
                    管理安排
                </Button>
            </div>

            <div className="dashboard-content">
                <div className="calendar-panel">
                    <div className="calendar-wrapper glass-inner">
                        <Calendar
                            fullscreen={false}
                            cellRender={dateCellRender}
                            onSelect={handleSelect}
                            value={dayjs(selectedDate)}
                        />
                    </div>
                </div>

                <div className="schedule-panel-sticky">
                    <div className="panel-header">
                        <span className="selected-date-text">{dayjs(selectedDate).format('YYYY年MM月')} 总体安排</span>
                        <Badge count={allMonthMatches.length} overflowCount={99} style={{ backgroundColor: '#1890ff' }} />
                    </div>

                    <Spin spinning={loading}>
                        <div className="sticky-notes-container">
                            {allMonthMatches.length > 0 ? (
                                <div className="notes-wrapper">
                                    {allMonthMatches.map((item, index) => (
                                        <div key={item.id || index} className="sticky-note animated-fade-in" style={{ animationDelay: `${index * 0.1}s` }}>
                                            <div className="note-grade">{item.grade}</div>
                                            <div className="note-body">
                                                <div className="note-title">{item.title}</div>
                                                <div className="note-meta">
                                                    <div className="meta-item">
                                                        <ClockCircleOutlined /> {dayjs(item.full_date).format('MM/DD')} {item.start_time}
                                                        {getStatusTag(item.status)}
                                                    </div>
                                                    <div className="meta-item">
                                                        <EnvironmentOutlined /> {item.venue || '场馆未定'}
                                                    </div>
                                                    {item.description && (
                                                        <div className="meta-item note-remarks">
                                                            注：{item.description}
                                                        </div>
                                                    )}
                                                </div>
                                            </div>
                                        </div>
                                    ))}
                                </div>
                            ) : (
                                <Empty
                                    image={Empty.PRESENTED_IMAGE_SIMPLE}
                                    description={<span style={{ color: '#a0a0c0' }}>本月暂无比赛安排</span>}
                                    style={{ marginTop: 60 }}
                                />
                            )}
                        </div>
                    </Spin>

                    <div className="dashboard-footer-notice">
                        <NoticeMarquee notices={notices} />
                    </div>
                </div>
            </div>
        </div>
    );
};

export default ClassMatchDashboard;
