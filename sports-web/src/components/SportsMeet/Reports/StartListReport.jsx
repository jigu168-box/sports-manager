import React from 'react';
import { Table, Typography } from 'antd';
import { QRCodeCanvas } from 'qrcode.react';
import { aggregateSchedules, formatGrade } from '../../../utils/sportsMeetUtils';

const { Title } = Typography;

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

    // 生成跳转 URL 的辅助函数
    const getMobileUrl = (scheduleId) => {
        let host = window.location.host;
        // 如果是在本地访问，手机扫码没法识别 localhost，自动替换为探测到的局域网 IP
        if (host.includes('localhost') || host.includes('127.0.0.1')) {
            host = '192.168.32.187:5173'; // 探测到的本机局域网 IP
        }
        const protocol = window.location.protocol;
        return `${protocol}//${host}/sports-meet/referee-mobile/${scheduleId}`;
    };

    return (
        <div style={{ pageBreakAfter: 'always', marginBottom: 40, padding: '10px' }}>
            <div style={{ textAlign: 'center', marginBottom: '20px' }}>
                <Title level={3} style={{ margin: 0 }}>{headerInfo.sportsMeetName}</Title>
                <Title level={4} style={{ margin: '10px 0' }}>分项检录/成绩单</Title>
            </div>

            <div style={{ marginBottom: '15px', borderBottom: '1px solid #ccc', paddingBottom: '10px' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '15px', fontWeight: 'bold' }}>
                    {displayName && <span>{displayName}</span>}
                    <span>项目: {headerInfo.eventName}</span>
                    <span>轮次: {headerInfo.roundName}</span>
                    <span>录入口令: <span style={{ color: '#ff4d4f', fontWeight: 'bold', fontSize: '18px' }}>{headerInfo.refereeCode}</span></span>
                    <span>总组数: {heats.length} 组</span>
                </div>
            </div>

            {heats.map((heat, index) => (
                <div key={index} style={{ marginBottom: '40px', pageBreakInside: 'avoid' }}>
                    <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '10px', alignItems: 'flex-start' }}>
                        <div style={{ flex: 1 }}>
                            <div style={{ fontWeight: 'bold', fontSize: '18px', marginBottom: 4 }}>{heat.groupName}</div>
                            <div style={{ fontSize: '13px', color: '#666' }}>
                                <span>时间: {heat.time}</span>
                                <span style={{ marginLeft: 20 }}>场地: {heat.venue}</span>
                            </div>
                        </div>

                        {/* 扫码录入二维码 - 仅在有 ID 时显示 */}
                        {heat.id && (
                            <div style={{ textAlign: 'center', marginLeft: 20 }}>
                                <QRCodeCanvas
                                    value={getMobileUrl(heat.id)}
                                    size={64}
                                    style={{ border: '1px solid #eee', padding: 2 }}
                                />
                                <div style={{ fontSize: '10px', color: '#999', marginTop: 2 }}>扫码录入成绩</div>
                            </div>
                        )}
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

const StartListReport = ({ schedules, sportsMeetMap, eventMap, venueList, config }) => {

    // Determine if we should render anything
    if (!schedules || schedules.length === 0) {
        return <div style={{ textAlign: 'center', padding: 40 }}>暂无赛程数据</div>;
    }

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
                        refereeCode: eventObj?.referee_code || '8888',
                        sportsMeetId: groupItem.sports_meet_id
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
                    id: scheduleItem.id, // 核心：传递 Schedule ID 用于生成二维码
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
        <div className="print-area">
            {getPrintItems().map((item, index, arr) => (
                <div key={item.id}>
                    <HeatSheet
                        headerInfo={item.headerInfo}
                        heats={item.heats}
                        isTeamEvent={item.isTeamEvent}
                        teamSize={item.teamSize}
                    />
                    {/* No extra page break div needed here as HeatSheet has logic? existing logic uses page-break */}
                    {/* The HeatSheet has style={{ pageBreakAfter: 'always', ... }} which forces break after EACH sheet.
                         But the Loop might want to avoid the LAST one having a break?
                         HeatSheet has it unconditionally. This might produce a blank last page.
                         Let's keep it for now as per original.
                      */}
                </div>
            ))}
        </div>
    );
};

export default StartListReport;
