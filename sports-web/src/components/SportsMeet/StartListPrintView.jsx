
import React, { useRef } from 'react';
import { Button, Table, Typography, Space, Tag, message } from 'antd';
import { PrinterOutlined } from '@ant-design/icons';
import { useReactToPrint } from 'react-to-print';
import { aggregateSchedules, formatGrade } from '../../utils/sportsMeetUtils';

const { Title, Text } = Typography;

const getStartListColumns = (unit = '( 分 : 秒 . 毫秒 )') => [
    { title: '组/道', dataIndex: 'lane', key: 'lane', width: 85, align: 'center' },
    { title: '号码', dataIndex: 'athlete_number', key: 'athlete_number', width: 80, align: 'center' },
    { title: '姓名', dataIndex: 'student_name', key: 'student_name', width: 100, align: 'center' },
    { title: '班级', dataIndex: 'class_name', key: 'class_name', width: 120, align: 'center' },
    {
        title: `成绩记录 ${unit}`, dataIndex: 'result', key: 'result', align: 'center',
    },
    {
        title: '名次', dataIndex: 'rank', key: 'rank', width: 60, align: 'center',
    },
    {
        title: '备注', dataIndex: 'notes', key: 'notes', align: 'center',
    },
];

// ★ 团队项目表格列（按队伍显示，每行一队）
const getTeamEventColumns = (teamSize = 4) => {
    // 动态生成棒次列（最多显示4棒）
    const memberColumns = [];
    const displayCount = Math.min(teamSize, 4);

    for (let i = 1; i <= displayCount; i++) {
        memberColumns.push({
            title: `第${i}棒`,
            dataIndex: `member_${i}`,
            key: `member_${i}`,
            width: 100,
            align: 'center',
            render: (text) => text || '-'
        });
    }

    return [
        { title: '组/道', dataIndex: 'lane', key: 'lane', width: 85, align: 'center' },
        { title: '班级', dataIndex: 'class_name', key: 'class_name', width: 100, align: 'center' },
        ...memberColumns,
        { title: '成绩', dataIndex: 'result', key: 'result', width: 80, align: 'center' },
        { title: '名次', dataIndex: 'rank', key: 'rank', width: 50, align: 'center' },
        { title: '备注', dataIndex: 'notes', key: 'notes', width: 60, align: 'center' },
    ];
};

// ★ 将同道次的学生聚合为一行（团队项目用）
const aggregateTeamAssignments = (rawAssignments, teamSize) => {

    const byLane = {};
    rawAssignments.forEach(p => {
        const lane = p.lane;
        if (!byLane[lane]) {
            byLane[lane] = {
                lane,
                class_name: p.class_name,
                members: []
            };
        }
        byLane[lane].members.push(p);
    });


    return Object.values(byLane).map(team => {
        const row = {
            lane: team.lane,
            class_name: team.class_name,
            id: `team_${team.lane}_${team.class_name}`
        };
        const displayCount = Math.min(team.members.length, 4);

        for (let i = 0; i < displayCount; i++) {
            const m = team.members[i];
            // 显示格式：姓名(号码)
            row[`member_${i + 1}`] = m.athlete_number
                ? `${m.student_name}(${m.athlete_number})`
                : m.student_name;
        }

        // 如果人数超过4人，在备注中标注总人数
        if (team.members.length > 4) {
            row.notes = `共${team.members.length}人`;
        }

        return row;
    }).sort((a, b) => a.lane - b.lane);
};

const HeatSheet = ({ headerInfo, heats, isTeamEvent = false, teamSize = 4 }) => {
    // Ensure headerInfo.grade is displayed if available
    const displayName = headerInfo.grade ? `年级: ${headerInfo.grade}` : '';
    return (
        <div style={{ pageBreakAfter: 'always', padding: '20px' }}>
            <div style={{ textAlign: 'center', marginBottom: '20px' }}>
                <Title level={3} style={{ margin: 0 }}>{headerInfo.sportsMeetName}</Title>
                <Title level={4} style={{ margin: '10px 0' }}>分项检录/成绩单</Title>
            </div>

            <div style={{ marginBottom: '15px', borderBottom: '1px solid #ccc', paddingBottom: '10px' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '15px', fontWeight: 'bold' }}>
                    {displayName && <span>{displayName}</span>}
                    <span>项目: {headerInfo.eventName}</span>
                    <span>轮次: {headerInfo.roundName}</span>
                    <span>总组数: {heats.length} 组</span>
                </div>
            </div>

            {heats.map((heat, index) => (
                <div key={index} style={{ marginBottom: '30px' }}>
                    <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '5px', fontSize: '12px', alignItems: 'flex-end' }}>
                        <span style={{ fontWeight: 'bold', fontSize: '14px' }}>{heat.groupName}</span>
                        <span>时间: {heat.time}</span>
                        <span>场地: {heat.venue}</span>
                    </div>

                    <Table
                        dataSource={isTeamEvent ? aggregateTeamAssignments(heat.assignments, teamSize) : heat.assignments}
                        columns={isTeamEvent ? getTeamEventColumns(teamSize) : getStartListColumns(headerInfo.resultUnit)}
                        pagination={false}
                        bordered
                        size="small"
                        rowKey={(record) => record.id || record.studentId || record.lane}
                        locale={{ emptyText: '暂无运动员安排' }}
                    />
                </div>
            ))}

            <div style={{ marginTop: '40px', display: 'flex', justifyContent: 'space-between', fontSize: '14px' }}>
                <span>裁判长签字: _______________</span>
                <span>记录员签字: _______________</span>
                <span>日期: _______________</span>
            </div>
        </div>
    );
};

const StartListPrintView = ({ schedules, sportsMeetMap, eventMap, venueList, config }) => {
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

        const totalSheets = getPrintItems().length;

        const printWindowContent = `
<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>赛程单打印 (${totalSheets}张)</title>
    ${styles}
    <style>
        body { background-color: #f0f2f5; padding: 20px; }
        .print-container { background: white; padding: 20px; box-shadow: 0 2px 8px rgba(0,0,0,0.1); margin: 0 auto; max-width: 210mm; }
        @media print {
            body { background: white; padding: 0; }
            .print-container { box-shadow: none; max-width: none; width: 100%; padding: 0; margin: 0; }
            .page-break { page-break-after: always; }
            .avoid-break { page-break-inside: avoid; }
            .no-print { display: none !important; }
            @page { size: auto; margin: 10mm; }
        }
        /* Ensure tables look good */
        table { width: 100%; border-collapse: collapse; page-break-inside: auto; }
        tr { page-break-inside: avoid; page-break-after: auto; }
        th, td { border: 1px solid black !important; padding: 6px; font-size: 12px; }
    </style>
</head>
<body>
    <div class="no-print" style="margin-bottom: 20px; text-align: center;">
        <button onclick="window.print()" style="padding: 10px 20px; font-size: 16px; background: #1890ff; color: white; border: none; border-radius: 4px; cursor: pointer;">🖨️ 确认打印</button>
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

    // Determine if we should render anything
    const hasSchedules = schedules && schedules.length > 0;

    // Helper to generate print items (flattening groups)
    const getPrintItems = () => {
        // Use the centralized aggregation logic to ensure consistency with Table View
        const aggregatedItems = aggregateSchedules(schedules);

        const groupedEvents = {};

        aggregatedItems.forEach(groupItem => {
            const gradeName = formatGrade(groupItem.grade);
            const genderLabel = (groupItem.gender && groupItem.gender !== '混合') ? groupItem.gender : (groupItem.gender === '混合' ? '混合' : '');

            // Verify redundancy
            const rawEventName = eventMap[groupItem.event_id]?.name || groupItem.eventName || '比赛项目';
            // Logic to remove redundant grade name from event name, and ensure gender is prefixed
            const fullEventName = `${genderLabel} ${rawEventName}`.trim();

            const groupKey = groupItem._generatedKey;

            if (!groupedEvents[groupKey]) {
                const isFieldEvent = fullEventName && (fullEventName.includes('跳') || fullEventName.includes('投') || fullEventName.includes('掷') || fullEventName.includes('垒球') || fullEventName.includes('实心球'));
                const resultUnit = isFieldEvent ? '( 米 )' : '( 分 : 秒 . 毫秒 )';

                // ★ 获取项目类型信息，判断是否为团队项目
                const eventObj = eventMap[groupItem.event_id];
                const eventType = eventObj?.event_type || 'individual';
                const isTeamEvent = eventType === 'team' || eventType === 'relay';
                const teamSize = eventObj?.team_size || 4;

                groupedEvents[groupKey] = {
                    id: groupKey,
                    headerInfo: {
                        sportsMeetName: sportsMeetMap[groupItem.sports_meet_id]?.name || '运动会',
                        grade: gradeName,
                        eventName: fullEventName,
                        roundName: groupItem.round_name || '决赛',
                        resultUnit,
                    },
                    heats: [],
                    sortKey: `${groupItem.date || ''}-${groupItem.startTime || ''}-${gradeName}-${fullEventName}`,
                    // ★ 团队项目属性
                    isTeamEvent,
                    teamSize
                };
            }

            // Add all children (heats) to this group
            groupItem.childrenSchedules.forEach(scheduleItem => {
                // Determine Group Name
                let groupName = scheduleItem.groupName || scheduleItem.group_name;
                const heatNum = scheduleItem.heatNumber || scheduleItem.heat_number;
                if (!groupName) {
                    if (heatNum) groupName = `第 ${heatNum} 组`;
                    else groupName = `第 ${groupedEvents[groupKey].heats.length + 1} 组`;
                }

                const athletes = scheduleItem.laneAssignments || scheduleItem.lane_assignments || ((scheduleItem.participants && typeof scheduleItem.participants === 'string') ? JSON.parse(scheduleItem.participants) : scheduleItem.participants) || [];

                const rawAssignments = athletes.map(p => ({
                    lane: p.lane,
                    student_name: p.student_name || p.studentName || p.name,
                    athlete_number: p.athlete_number || p.athleteNumber || p.number,
                    class_name: p.class_name || p.className || p.school,
                    id: p.student_id || p.id,
                }));

                // Apply lane filling logic if needed for print view (Sprint events)
                const venue = (venueList || []).find(v => v.name === scheduleItem.venue);
                const configLanes = config?.venues?.trackLanes;
                // Use config first, then venue capacity, then default 8
                const venueCapacity = configLanes || venue?.capacity || 8;
                const isField = groupedEvents[groupKey].headerInfo.resultUnit === '( 米 )';

                let finalAssignments = rawAssignments;
                if (!isField) {
                    // ★ 修复：团队项目需要保留同道次的所有学生
                    const isTeamEvent = groupedEvents[groupKey].isTeamEvent;

                    if (isTeamEvent) {
                        // 团队项目：直接使用原始数据，不进行填充
                        finalAssignments = rawAssignments;
                    } else {
                        // 个人项目：Fill empty lanes for cleaner print layout
                        const maxLane = rawAssignments.reduce((max, curr) => Math.max(max, Number(curr.lane) || 0), 0);
                        const limit = Math.max(venueCapacity, maxLane);
                        const filled = [];
                        for (let l = 1; l <= limit; l++) {
                            const existing = rawAssignments.find(a => Number(a.lane) === l);
                            if (existing) filled.push(existing);
                            else filled.push({ lane: l, athlete_number: '', student_name: '', class_name: '', id: `empty_${scheduleItem.id}_${l}` });
                        }
                        // Sort by lane
                        finalAssignments = filled.sort((a, b) => Number(a.lane) - Number(b.lane));
                    }
                }

                groupedEvents[groupKey].heats.push({
                    groupName: groupName,
                    time: scheduleItem.startTime || '',
                    venue: scheduleItem.venue || '',
                    assignments: finalAssignments
                });
            });
        });

        // Conversion and Sorting
        const items = Object.values(groupedEvents).sort((a, b) => a.sortKey.localeCompare(b.sortKey));

        items.forEach(item => {
            item.heats.sort((a, b) => {
                const getNum = (str) => {
                    const match = str?.match(/第\s*(\d+)\s*组/);
                    return match ? parseInt(match[1]) : 0;
                };
                return getNum(a.groupName) - getNum(b.groupName);
            });
        });

        return items;
    };

    return (
        <div>
            {hasSchedules && (
                <div>
                    <Button type="primary" icon={<PrinterOutlined />} onClick={handlePrint}>
                        打印赛程单 ({schedules.length} 项)
                    </Button>
                </div>
            )}

            {/* Hidden print content area */}
            <div style={{ position: 'absolute', top: '-9999px', left: '-9999px' }}>
                <div ref={contentRef}>
                    {getPrintItems().map((item, index, arr) => (
                        <div key={item.id} style={{ marginBottom: index < arr.length - 1 ? '20px' : '0' }} className={index < arr.length - 1 ? 'page-break' : ''}>
                            <HeatSheet
                                headerInfo={item.headerInfo}
                                heats={item.heats}
                                isTeamEvent={item.isTeamEvent}
                                teamSize={item.teamSize}
                            />
                        </div>
                    ))}
                </div>
            </div>
        </div>
    );
};

export default StartListPrintView;
