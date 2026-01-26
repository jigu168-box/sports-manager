
import React, { useRef } from 'react';
import { Button, message, Typography } from 'antd';
import { FileTextOutlined } from '@ant-design/icons';

const { Title } = Typography;

const MasterSchedulePrintView = ({ schedules, sportsMeetMap, eventMap }) => {
    // Mutable ref to hold the current DOM element
    const contentRef = useRef(null);

    const handlePrint = () => {
        if (!contentRef.current) {
            message.error('无法获取打印内容');
            return;
        }

        // Get all styles from current page
        const styles = Array.from(document.querySelectorAll('link[rel="stylesheet"], style'))
            .map(el => el.outerHTML)
            .join('\n');

        const printContent = contentRef.current.innerHTML;

        const printWindowContent = `
<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>总日程表打印</title>
    ${styles}
    <style>
        body { margin: 0; padding: 20px; font-family: "SimSun", "Songti SC", serif; }
        .page-break { page-break-after: always; }
        table { width: 100%; border-collapse: collapse; margin-bottom: 20px; }
        th, td { border: 1px solid black; padding: 8px; text-align: center; font-size: 14px; }
        th { background-color: #f0f0f0; font-weight: bold; }
        .day-header { font-size: 18px; font-weight: bold; margin-top: 30px; margin-bottom: 10px; border-bottom: 2px solid #333; padding-bottom: 10px; }
        @media print {
            body { -webkit-print-color-adjust: exact; }
            .no-print { display: none; }
            button { display: none; }
        }
    </style>
</head>
<body>
    <div class="no-print" style="position: fixed; top: 10px; right: 10px; z-index: 1000;">
        <button onclick="window.print()" style="padding: 10px 20px; font-size: 16px; background: #1890ff; color: white; border: none; border-radius: 4px; cursor: pointer;">🖨️ 打印</button>
        <button onclick="window.close()" style="padding: 10px 20px; font-size: 16px; background: #d9d9d9; color: black; border: none; border-radius: 4px; cursor: pointer; margin-left: 10px;">✕ 关闭窗口</button>
    </div>
    <div class="print-content">
        ${printContent}
    </div>
</body>
</html>
        `;

        const printWindow = window.open('', '_blank', 'width=1000,height=800');
        if (printWindow) {
            printWindow.document.write(printWindowContent);
            printWindow.document.close();
        } else {
            message.error('无法打开打印窗口，请检查浏览器拦截设置');
        }
    };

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
        : '运动会';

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

    return (
        <span>
            <Button type="default" icon={<FileTextOutlined />} onClick={handlePrint} disabled={!schedules || schedules.length === 0}>
                打印总秩序册
            </Button>

            {/* Hidden Print Content */}
            <div style={{ position: 'absolute', top: '-9999px', left: '-9999px' }}>
                <div ref={contentRef}>
                    <div style={{ textAlign: 'center', marginBottom: '30px', marginTop: '20px' }}>
                        <h1 style={{ fontSize: '24px', margin: '0 0 10px 0' }}>{meetName}</h1>
                        <h2 style={{ fontSize: '20px', margin: '0' }}>赛事日程表</h2>
                    </div>

                    {dates.length > 0 ? dates.map((date, index) => (
                        <div key={date}>
                            <div className="day-header">
                                📅 比赛日期: {date}
                            </div>
                            <table>
                                <thead>
                                    <tr>
                                        <th style={{ width: '15%' }}>时间</th>
                                        <th style={{ width: '15%' }}>组别</th>
                                        <th style={{ width: '25%' }}>项目</th>
                                        <th style={{ width: '15%' }}>轮次</th>
                                        <th style={{ width: '10%' }}>组数</th>
                                        <th style={{ width: '20%' }}>场地</th>
                                    </tr>
                                </thead>
                                <tbody>
                                    {scheduleGroups[date].map(item => {
                                        const eventName = eventMap[item.event_id]?.name || item.eventName || '';
                                        const groupCount = item.groups?.length
                                            || (item.groupDetails?.athletes ? 1 : (item.groupCount || 1));

                                        return (
                                            <tr key={item.id}>
                                                <td>{item.startTime} - {item.endTime}</td>
                                                <td>{getGradeName(item.grade)} {getGenderName(item.gender)}</td>
                                                <td>{eventName}</td>
                                                <td>{item.round || '决赛'}</td>
                                                <td>{groupCount}</td>
                                                <td>{item.venue}</td>
                                            </tr>
                                        );
                                    })}
                                </tbody>
                            </table>
                            {/* Page break after each day, except the last one */}
                            {index < dates.length - 1 && <div className="page-break"></div>}
                        </div>
                    )) : (
                        <div style={{ textAlign: 'center', padding: '50px' }}>暂无赛程安排</div>
                    )}

                    <div style={{ marginTop: '50px', textAlign: 'center', fontSize: '12px', color: '#666' }}>
                        生成时间: {new Date().toLocaleString()}
                    </div>
                </div>
            </div>
        </span>
    );
};

export default MasterSchedulePrintView;
