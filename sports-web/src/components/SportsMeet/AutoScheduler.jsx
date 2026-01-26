import React from 'react';
import { Modal, message } from 'antd';
import { updateSportsMeet, batchCreateSchedulesV2, fetchSchedulesV2, setSchedules } from '../../store/sportsMeetSlice';

/**
 * 执行自动编排逻辑
 * @param {Object} params - 编排所需的参数
 */
export const performAutoSchedule = ({
    sportsMeets,
    events,
    registrations,
    venues,
    referees,
    schedulingConfig,
    dispatch
}) => {
    // 检查运动会状态
    const sportsMeetsItems = sportsMeets?.items || [];
    const selectedSportsMeet = sportsMeetsItems[0];
    if (!selectedSportsMeet) {
        message.error('请先添加运动会信息');
        return;
    }

    // 状态检查与更新
    if (selectedSportsMeet.status !== '编排中' && selectedSportsMeet.status !== 'scheduling') {
        message.warning(`当前运动会状态为"${selectedSportsMeet.status}"，正在设置为"编排中"以便进行自动编排`);
        const updatedSportsMeet = { ...selectedSportsMeet, status: 'scheduling' };
        dispatch(updateSportsMeet(updatedSportsMeet));
        selectedSportsMeet.status = 'scheduling'; // Local update for immediate use
    }

    // 获取配置参数，使用默认值作为后备
    const config = schedulingConfig || {};
    const venueConfig = config.venues || {};
    const groupingConfig = config.grouping || {};
    const trackLanes = venueConfig.trackLanes || 8;
    const groupingMethod = groupingConfig.trackEvents?.groupingMethod === 'by_performance' ? '按报名成绩' : '随机/按班级';

    Modal.confirm({
        title: '确认自动编排参数',
        width: 600,
        content: (
            <div>
                <p>系统将根据当前配置进行编排，请确认以下关键参数：</p>
                <div style={{ background: '#f5f5f5', padding: '12px', borderRadius: '4px', marginBottom: '16px' }}>
                    <p><strong>• 跑道数量:</strong> {trackLanes} 道 (决定径赛每组最大人数)</p>
                    <p><strong>• 分组方式:</strong> {groupingMethod}</p>
                    <p><strong>• 预赛/决赛:</strong> {groupingConfig.trackEvents?.preliminaryRounds ? '设置预赛' : '直接决赛'}</p>
                    <p><strong>• 同时进行项目:</strong> {venueConfig.simultaneousEvents || 3} 个</p>
                </div>
                <p style={{ color: '#faad14' }}>注意：此操作将生成新的赛程记录，建议先清空旧数据以免混淆。</p>
            </div>
        ),
        okText: '开始编排',
        okType: 'primary',
        cancelText: '取消',
        onOk: () => {
            if ((events?.items || []).length === 0 || (registrations?.items || []).length === 0) {
                message.error('请先添加项目和报名信息');
                return;
            }

            // 获取配置参数，使用默认值作为后备
            const config = schedulingConfig || {};
            const venueConfig = config.venues || {};
            const groupingConfig = config.grouping || {};
            const timingConfig = config.timing || {};
            const basicConfig = config.basic || {};

            const autoSchedules = [];

            console.log('=== 开始自动编排 ===');

            // 1. 项目排序：田赛 -> 径赛 -> 其他，同类按名称
            const eventsItems = events?.items || [];
            const sortedEvents = [...eventsItems].sort((a, b) => {
                const typeOrder = { '田赛': 0, '径赛': 1, '其他': 2 };
                const typeA = typeOrder[a.type || '其他'];
                const typeB = typeOrder[b.type || '其他'];
                if (typeA !== typeB) return typeA - typeB;
                return a.name.localeCompare(b.name);
            });

            // 2. 统计所有参赛年级
            const allGrades = [...new Set((registrations?.items || []).map(reg => reg.grade))].sort();

            // 3. 初始化时间调度器
            const timeScheduler = {
                venues: {},
                referees: {},
                athletes: {}
            };

            // 4. 配置提取
            const physicalStrengthConfig = {
                minimumRestTime: timingConfig.athleteRest?.minimumRest || 60,
                maximumConsecutiveEvents: timingConfig.athleteRest?.maxEventsPerDay || 3,
                warmupTime: timingConfig.athleteRest?.warmupTime || 20
            };

            const eventDurationConfig = {
                sprint: timingConfig.eventDuration?.sprint || 30,
                middle_distance: timingConfig.eventDuration?.middle_distance || 45,
                field: timingConfig.eventDuration?.field || 90,
                relay: timingConfig.eventDuration?.relay || 45,
                team: timingConfig.eventDuration?.team || 60
            };

            const dailyStartTime = basicConfig.dailyStartTime || '09:00';
            const [startHour, startMinute] = dailyStartTime.split(':').map(Number);
            let currentMinutesCursor = startHour * 60 + startMinute;

            // 5. 核心循环：年级 -> 项目 -> 性别
            allGrades.forEach(grade => {
                sortedEvents.forEach(event => {
                    // 强制处理男、女两个性别（即使是混合项目，也尝试拆分，具体由报名数据决定）
                    // 如果报名数据里没有某个性别，filter后会为空，自然跳过
                    ['男', '女'].forEach(gender => {

                        // 筛选报名数据
                        const eventRegistrations = (registrations?.items || []).filter(reg => {
                            const regEventId = reg.event_id || reg.eventId;
                            const regMeetId = reg.sports_meet_id || reg.sportsMeetId;
                            // 宽松性别匹配
                            const g = reg.gender || reg.sex;
                            const isMale = ['男', 'M', 'Male', 'male', '1', 1].includes(g);
                            const isFemale = ['女', 'F', 'Female', 'female', '2', 2].includes(g);

                            const targetIsMale = gender === '男';
                            const isGenderMatch = targetIsMale ? isMale : isFemale;

                            return Number(regEventId) === Number(event.id) &&
                                Number(regMeetId) === Number(selectedSportsMeet.id) &&
                                reg.grade === grade &&
                                isGenderMatch &&
                                !['cancelled', 'rejected', 'disqualified'].includes(reg.status);
                        });

                        if (eventRegistrations.length === 0) return;

                        // Pool & Fill (随机打乱)
                        const pool = [...eventRegistrations].sort(() => 0.5 - Math.random());

                        // 确定每组人数
                        const rawTrackLanes = venueConfig?.trackLanes;
                        const trackLanes = parseInt(rawTrackLanes, 10) || 8; // 默认8道



                        // Robust check for Track Events (handle missing category or inference)
                        // Priority: 1. scheduling_rules.venue_type (Professional Config)
                        //           2. category/type (Legacy)
                        //           3. Name Inference (Smart Fallback)
                        const isTrackEvent =
                            event.scheduling_rules?.venue_type === 'track' ||
                            event.category === '径赛' ||
                            event.type === '径赛' ||
                            (event.name && (event.name.includes('米') || event.name.includes('跑') || event.name.includes('接力') || event.name.includes('Relay')));

                        // ★ 检测是否为团队项目（接力或团体）
                        const isTeamEvent = event.event_type === 'team' || event.event_type === 'relay';

                        // 对于团队项目，maxPerGroup 代表每组多少个"队"（班级），而非多少个人
                        const teamsPerHeat = isTrackEvent ? trackLanes : 4; // 径赛按跑道数，其他默认4队同时

                        const maxPerGroup = isTrackEvent
                            // Ensure we don't exceed track lanes even if maxAthletesPerGroup is higher
                            ? Math.min(groupingConfig.trackEvents?.maxAthletesPerGroup || 100, trackLanes)
                            : (groupingConfig.fieldEvents?.maxAthletesPerGroup || 12);

                        // 分组算法
                        const groupingMethod = event.scheduling_rules?.grouping_method || 'by_class';
                        const generatedHeats = [];

                        // ★ 团队项目特殊处理：按班级整体作为一个队伍
                        if (isTeamEvent) {
                            // 按班级分组，每个班级的所有学生作为一个"队伍"
                            const teamsByClass = {};
                            pool.forEach(s => {
                                const c = s.class_name || s.className || 'Unknown';
                                if (!teamsByClass[c]) teamsByClass[c] = [];
                                teamsByClass[c].push(s);
                            });

                            // 获取所有队伍（班级）并排序
                            const allTeams = Object.entries(teamsByClass).sort((a, b) => a[0].localeCompare(b[0]));

                            // 将队伍分成多个组，每组 teamsPerHeat 个队
                            for (let i = 0; i < allTeams.length; i += teamsPerHeat) {
                                const heatTeams = allTeams.slice(i, i + teamsPerHeat);
                                // 将该组的所有队伍成员合并，但保持队伍结构信息
                                const heatParticipants = [];
                                heatTeams.forEach(([className, members], laneIdx) => {
                                    // 给每个成员标记其所属道次（队伍）
                                    members.forEach(member => {
                                        heatParticipants.push({
                                            ...member,
                                            _teamLane: laneIdx + 1, // 队伍所在道次
                                            _teamName: className    // 队伍名称（班级）
                                        });
                                    });
                                });
                                generatedHeats.push(heatParticipants);
                            }

                            console.log(`[团队项目] ${event.name}: ${allTeams.length} 个队伍, 分成 ${generatedHeats.length} 组`);

                        } else if (groupingMethod === 'by_class') {
                            // 个人项目：按班级均衡分组，尽量让同班同学分开
                            const maxPerClass = event.scheduling_rules?.max_per_class || 1;

                            const studentsByClass = {};
                            pool.forEach(s => {
                                const c = s.class_name || s.className || 'Unknown';
                                if (!studentsByClass[c]) studentsByClass[c] = [];
                                studentsByClass[c].push(s);
                            });
                            const sortedClasses = Object.keys(studentsByClass).sort((a, b) => studentsByClass[b].length - studentsByClass[a].length);

                            sortedClasses.forEach(c => {
                                studentsByClass[c].forEach(student => {
                                    let placed = false;
                                    for (let i = 0; i < generatedHeats.length; i++) {
                                        if (generatedHeats[i].length < maxPerGroup) {
                                            // 检查该组是否已达到该班级人数上限
                                            const classCountInGroup = generatedHeats[i].filter(s => (s.class_name || s.className) === c).length;

                                            if (classCountInGroup < maxPerClass) {
                                                generatedHeats[i].push(student);
                                                placed = true;
                                                break;
                                            }
                                        }
                                    }
                                    if (!placed) generatedHeats.push([student]);
                                });
                            });
                        } else {
                            // 随机分组 / 按成绩分组(暂未实现，回退到随机) / 默认
                            // 直接按顺序切分 (pool 已经是随机打乱过的)
                            for (let i = 0; i < pool.length; i += maxPerGroup) {
                                generatedHeats.push(pool.slice(i, i + maxPerGroup));
                            }
                        }

                        const totalGroups = generatedHeats.length;
                        let totalMinutesPassed = 0; // 这里的简单逻辑：同一项目的不同组 sequential 进行

                        // 生成具体赛程对象
                        for (let groupIndex = 0; groupIndex < totalGroups; groupIndex++) {
                            const groupAthletes = generatedHeats[groupIndex];

                            // 道次分配
                            // ★ 对于团队项目，使用 _teamLane（队伍道次）
                            const laneAssignments = groupAthletes.map((athlete, idx) => ({
                                lane: athlete._teamLane || (idx + 1), // 团队项目用队伍道次，个人项目用索引
                                student_id: athlete.student_id || athlete.studentId || athlete.id,
                                student_name: athlete.student_name || athlete.studentName || athlete.name,
                                athlete_number: athlete.athlete_number || athlete.athleteNumber || '',
                                class_name: athlete._teamName || athlete.class_name || athlete.className || '',
                                gender: gender // Force normalized gender from the loop variable
                            }));

                            // 时间计算
                            // 优先级：
                            // 1. 编排配置中的分项目单独设置 (config.timing.perEventDuration) - 最高
                            // 2. 项目管理中的默认时长 (event.scoring_rules.estimated_duration) - 次高
                            // 3. 编排配置中的大类默认值 (config.timing.eventDuration) - 最低
                            const perEventDuration = timingConfig.perEventDuration || {};

                            // Check explicit per-event config first, then project default
                            const effectiveDuration = perEventDuration[event.id] || event.scoring_rules?.estimated_duration;

                            const eventDuration = effectiveDuration
                                ? Number(effectiveDuration)
                                : (eventDurationConfig[event.category] || eventDurationConfig[event.type === '田赛' ? 'field' : 'sprint'] || 30);

                            // TODO: 这里可以加入复杂的休息时间检查逻辑，暂且简化

                            const formatTime = (h, m) => `${h.toString().padStart(2, '0')}:${m.toString().padStart(2, '0')}`;

                            // --- Phase 7: Multi-Track Scheduling Logic ---
                            // 确定当前项目所需的资源类型 (Track / Field / Other)
                            let resourceType = 'other';
                            if (isTrackEvent) {
                                resourceType = 'track';
                            } else if (event.type === '田赛' || event.category === '田赛' || event.scheduling_rules?.venue_type === 'field') {
                                resourceType = 'field';
                            }

                            // 获取并发限制
                            const maxSimultaneous = venueConfig.simultaneousEvents || 3;
                            const maxConcurrentField = config.specialRules?.safetyRules?.maxConcurrentFieldEvents || 2;

                            // Initialize TimeSlotManager if not exists
                            if (!timeScheduler.trackCursor) timeScheduler.trackCursor = currentMinutesCursor;
                            if (!timeScheduler.fieldCursors) timeScheduler.fieldCursors = Array(maxConcurrentField).fill(currentMinutesCursor);
                            if (!timeScheduler.otherCursors) timeScheduler.otherCursors = Array(maxSimultaneous).fill(currentMinutesCursor);

                            // Find the earliest available "Slot" for this resource type
                            let startMins = currentMinutesCursor;
                            let chosenCursorIndex = -1; // applicable for array-based cursors

                            if (resourceType === 'track') {
                                // Track is sequential, single lane
                                startMins = Math.max(timeScheduler.trackCursor, currentMinutesCursor);
                            } else if (resourceType === 'field') {
                                // Field has multiple slots (e.g. 2 concurrent)
                                // Find the slot that finishes earliest
                                const earliestSlotVal = Math.min(...timeScheduler.fieldCursors);
                                chosenCursorIndex = timeScheduler.fieldCursors.indexOf(earliestSlotVal);
                                startMins = Math.max(earliestSlotVal, currentMinutesCursor);
                            } else {
                                // Other has multiple slots (simultaneousEvents)
                                const earliestSlotVal = Math.min(...timeScheduler.otherCursors);
                                chosenCursorIndex = timeScheduler.otherCursors.indexOf(earliestSlotVal);
                                startMins = Math.max(earliestSlotVal, currentMinutesCursor);
                            }

                            // Calculate End Time
                            const endMins = startMins + eventDuration;

                            // Update the specific cursor
                            if (resourceType === 'track') {
                                timeScheduler.trackCursor = endMins;
                            } else if (resourceType === 'field') {
                                timeScheduler.fieldCursors[chosenCursorIndex] = endMins;
                            } else {
                                timeScheduler.otherCursors[chosenCursorIndex] = endMins;
                            }

                            // Also update the global base cursor to avoid time traveling too far back?
                            // Actually, we shouldn't force global cursor to advance strictly, 
                            // but for Grade-based outer loop, we might want to keep some order.
                            // For true concurrency, we let cursors drift. 
                            // However, 'currentMinutesCursor' was used to sync Grades.
                            // If we want Grade Priority (Grade 1 finishes, then Grade 2 starts), 
                            // we should sync 'currentMinutesCursor' to the MAX of all cursors after Grade loop?
                            // But here we are inside Grade Loop. 
                            // Let's keep 'currentMinutesCursor' as the "baseline start for this Grade".

                            const finalStartHour = Math.floor(startMins / 60);
                            const finalStartMinute = startMins % 60;
                            const finalEndHour = Math.floor(endMins / 60);
                            const finalEndMinute = endMins % 60;

                            const startTime = formatTime(finalStartHour, finalStartMinute);
                            const endTime = formatTime(finalEndHour, finalEndMinute);

                            // 场馆分配
                            let assignedVenue = '未分配场馆';

                            let requiredType = event.scheduling_rules?.venue_type;
                            if (!requiredType || requiredType === 'other') {
                                // Fallback detection
                                requiredType = (event.type === '径赛') ? 'track' : ((event.type === '田赛') ? 'field' : null);
                            }

                            const suitableVenues = (venues?.items || []).filter(v => v.type === requiredType);
                            // (event.type === '径赛' && v.type === 'track') ||
                            // (event.type === '田赛' && v.type === 'field')
                            // );
                            if (suitableVenues.length > 0) assignedVenue = suitableVenues[groupIndex % suitableVenues.length].name;

                            // 裁判分配
                            let assignedReferee = '未分配裁判';
                            // ...

                            const schedule = {
                                id: Date.now().toString() + '_' + Math.random().toString(36).substr(2, 9),
                                sportsMeetId: selectedSportsMeet.id,
                                eventId: event.id,
                                eventName: event.name,
                                grade: grade,
                                gender: gender,
                                roundName: '决赛',
                                groupName: `第${groupIndex + 1}组`,
                                heatNumber: groupIndex + 1,
                                groupCount: totalGroups,
                                date: selectedSportsMeet.startDate || selectedSportsMeet.start_date,
                                startTime,
                                endTime,
                                venue: assignedVenue,
                                裁判: assignedReferee,
                                status: '待开始',
                                participants: groupAthletes.map(a => a.student_id || a.id),
                                laneAssignments,
                                estimatedDuration: eventDuration
                            };

                            autoSchedules.push(schedule);
                        }
                    });
                });

                // --- Sync Global Cursor ---
                // After finishing all events for ONE GRADE, we align the global cursor
                // to the LATEST resource time. This ensures the next Grade starts 
                // when the previous Grade is fully done (Simplest Grade logic).
                // Or we can let them parallel if we don't care about Grade order?
                // Usually schools want Grades to not overlap too much on Track.
                // But Field/Other can overlap. 
                // For safety, let's sync to Max.
                const trackTime = timeScheduler.trackCursor || 0;
                const fieldTime = timeScheduler.fieldCursors ? Math.max(...timeScheduler.fieldCursors) : 0;
                const otherTime = timeScheduler.otherCursors ? Math.max(...timeScheduler.otherCursors) : 0;

                currentMinutesCursor = Math.max(trackTime, fieldTime, otherTime, currentMinutesCursor);

            });

            // 6. 保存
            console.log(`自动编排生成 ${autoSchedules.length} 条记录`);

            if (autoSchedules.length === 0) {
                message.warning('未生成任何赛程，请检查报名数据');
                return;
            }

            const schedulesToSave = autoSchedules.map(s => ({
                sports_meet_id: Number(s.sportsMeetId),
                event_id: Number(s.eventId),
                round_name: String(s.roundName),
                group_name: String(s.groupName),
                heat_number: Number(s.heatNumber),
                lane_assignments: s.laneAssignments,
                scheduled_date: s.date,
                scheduled_time: s.startTime.length === 5 ? `${s.date}T${s.startTime}:00` : `${s.date}T${s.startTime}`, // ISO format roughly
                venue: String(s.venue),
                participants: s.participants,
                // Add explicit fields for frontend grouping reliability
                grade: s.grade,
                gender: s.gender,
                status: 'scheduled'
            }));

            message.loading({ content: '正在保存自动编排结果...', key: 'autoschedule' });

            dispatch(batchCreateSchedulesV2(schedulesToSave))
                .unwrap()
                .then(() => {
                    message.success({ content: `成功生成 ${autoSchedules.length} 条赛程`, key: 'autoschedule', duration: 2 });
                    dispatch(fetchSchedulesV2({ meetId: selectedSportsMeet.id, pageSize: 1000 }));
                })
                .catch(err => {
                    message.error({ content: `保存失败: ${err}`, key: 'autoschedule' });
                });
        }
    });
};
