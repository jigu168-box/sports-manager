import React from 'react';
import { Typography } from 'antd';

const { Title } = Typography;

const MasterScheduleReport = ({ schedules, sportsMeetMap, eventMap }) => {

    // Helper to organize schedules by date
    const getScheduleGroups = () => {
        if (!schedules || schedules.length === 0) return {};

        // Sort by Date + Time first
        const sorted = [...schedules].sort((a, b) => {
            const dateDetailsA = `${a.date} ${a.startTime}`;
            const dateDetailsB = `${b.date} ${b.startTime}`;
            return dateDetailsA.localeCompare(dateDetailsB);
        });

        // Group by Date
        const groups = {};
        sorted.forEach(item => {
            if (!groups[item.date]) {
                groups[item.date] = [];
            }
            groups[item.date].push(item);
        });

        return groups;
    };

    const scheduleGroups = getScheduleGroups();
    const dates = Object.keys(scheduleGroups).sort();

    // Get meet name from the first schedule
    const meetName = schedules && schedules.length > 0
        ? (sportsMeetMap[schedules[0].sports_meet_id]?.name || '运动会')
        : (Object.values(sportsMeetMap)[0]?.name || '运动会');

    // Helper for Grade mapping
    const getGradeName = (gradeCode) => {
        if (!gradeCode) return '';
        const gradeMap = { '1': '一年级', '2': '二年级', '3': '三年级', '4': '四年级', '5': '五年级', '6': '六年级' };
        return gradeMap[gradeCode] || (gradeCode.includes('年级') ? gradeCode : `${gradeCode}年级`);
    };

    // Helper for Gender mapping
    const getGenderName = (genderCode) => {
        const genderMap = { 'M': '男', 'F': '女', 'Male': '男', 'Female': '女' };
        return genderMap[genderCode] || genderCode || '';
    };

    if (!schedules || schedules.length === 0) {
        return <div style={{ textAlign: 'center', padding: '50px' }}>暂无赛程安排</div>;
    }

    return (
        <div className="print-area">
            <div style={{ textAlign: 'center', marginBottom: '30px' }}>
                <Title level={2} style={{ margin: '0 0 10px 0' }}>{meetName}</Title>
                <Title level={3} style={{ margin: '0' }}>赛事日程表</Title>
            </div>

            {dates.map((date, index) => (
                <div key={date}>
                    <div style={{
                        fontSize: '18px',
                        fontWeight: 'bold',
                        marginTop: '30px',
                        marginBottom: '10px',
                        borderBottom: '2px solid #333',
                        paddingBottom: '10px'
                    }}>
                        📅 比赛日期: {date}
                    </div>
                    <table style={{ width: '100%', borderCollapse: 'collapse', marginBottom: '20px' }}>
                        <thead>
                            <tr>
                                <th style={{ width: '15%', border: '1px solid black', padding: '8px', textAlign: 'center', background: '#f0f0f0', fontWeight: 'bold' }}>时间</th>
                                <th style={{ width: '15%', border: '1px solid black', padding: '8px', textAlign: 'center', background: '#f0f0f0', fontWeight: 'bold' }}>组别</th>
                                <th style={{ width: '25%', border: '1px solid black', padding: '8px', textAlign: 'center', background: '#f0f0f0', fontWeight: 'bold' }}>项目</th>
                                <th style={{ width: '15%', border: '1px solid black', padding: '8px', textAlign: 'center', background: '#f0f0f0', fontWeight: 'bold' }}>轮次</th>
                                <th style={{ width: '10%', border: '1px solid black', padding: '8px', textAlign: 'center', background: '#f0f0f0', fontWeight: 'bold' }}>组数</th>
                                <th style={{ width: '20%', border: '1px solid black', padding: '8px', textAlign: 'center', background: '#f0f0f0', fontWeight: 'bold' }}>场地</th>
                            </tr>
                        </thead>
                        <tbody>
                            {scheduleGroups[date].map(item => {
                                const eventName = eventMap[item.event_id]?.name || item.eventName || '';
                                const groupCount = item.groups?.length
                                    || (item.groupDetails?.athletes ? 1 : (item.groupCount || 1));

                                return (
                                    <tr key={item.id} style={{ pageBreakInside: 'avoid' }}>
                                        <td style={{ border: '1px solid black', padding: '8px', textAlign: 'center' }}>{item.startTime} - {item.endTime}</td>
                                        <td style={{ border: '1px solid black', padding: '8px', textAlign: 'center' }}>{getGradeName(item.grade)} {getGenderName(item.gender)}</td>
                                        <td style={{ border: '1px solid black', padding: '8px', textAlign: 'center' }}>{eventName}</td>
                                        <td style={{ border: '1px solid black', padding: '8px', textAlign: 'center' }}>{item.round || '决赛'}</td>
                                        <td style={{ border: '1px solid black', padding: '8px', textAlign: 'center' }}>{groupCount}</td>
                                        <td style={{ border: '1px solid black', padding: '8px', textAlign: 'center' }}>{item.venue}</td>
                                    </tr>
                                );
                            })}
                        </tbody>
                    </table>
                    {/* Page break after each day, except the last one */}
                    {index < dates.length - 1 && <div style={{ pageBreakAfter: 'always' }}></div>}
                </div>
            ))}

            <div style={{ marginTop: '50px', textAlign: 'center', fontSize: '12px', color: '#666' }}>
                生成时间: {new Date().toLocaleString()}
            </div>
        </div>
    );
};

export default MasterScheduleReport;
