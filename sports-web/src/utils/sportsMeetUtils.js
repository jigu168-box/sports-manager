/**
 * 运动会数据通用处理工具集
 * 用于统一处理赛程分组、年级提取、数据清洗等逻辑
 */

// 年级映射表
const GRADE_MAP_CN = { '一': '1', '二': '2', '三': '3', '四': '4', '五': '5', '六': '6' };
const GRADE_MAP_VAL = { '1': '一年级', '2': '二年级', '3': '三年级', '4': '四年级', '5': '五年级', '6': '六年级' };

/**
 * 提取年级信息
 * 优先使用后端存储的 grade 字段，支持中文格式（如"二年级"）和数字格式（如"2"）
 * 仅在 grade 字段缺失时，才从运动员编号首位提取年级
 * 
 * @param {Object} scheduleItem - 赛程单项数据
 * @returns {string} 标准化的年级字符 (1-6) 或 ''
 */
export const detectGrade = (scheduleItem) => {
    if (!scheduleItem) return '';

    // 1. 优先使用赛程记录的 grade 字段（后端已正确存储）
    if (scheduleItem.grade) {
        // 支持中文格式："二年级" -> "2"
        const matchChinese = scheduleItem.grade.match(/([一二三四五六])年级/);
        if (matchChinese) return GRADE_MAP_CN[matchChinese[1]];

        // 支持数字格式："2" 或 "2年级"
        const matchDigit = scheduleItem.grade.match(/^([1-6])/);
        if (matchDigit) return matchDigit[1];
    }

    // 2. 尝试从项目名称提取（如果项目名包含年级信息）
    const contextSources = [
        scheduleItem.eventName,
        scheduleItem.round_name,
        scheduleItem.groupDetails?.title
    ].filter(Boolean);

    for (const text of contextSources) {
        const matchChinese = text.match(/([一二三四五六])年级/);
        if (matchChinese) return GRADE_MAP_CN[matchChinese[1]];
        const matchDigit = text.match(/([1-6])年级/);
        if (matchDigit) return matchDigit[1];
    }

    // 3. 从道次/参与者信息中提取（仅使用运动员编号，不使用班级名称）
    let assignments = scheduleItem.laneAssignments || scheduleItem.lane_assignments || [];
    if (assignments.length === 0 && scheduleItem.participants) {
        try {
            assignments = typeof scheduleItem.participants === 'string'
                ? JSON.parse(scheduleItem.participants)
                : scheduleItem.participants;
        } catch (e) {
            assignments = [];
        }
    }

    if (!Array.isArray(assignments) || assignments.length === 0) return '';

    // 从道次中提取年级（优先使用 grade 字段，其次使用运动员编号首位）
    for (const p of assignments) {
        // 3a. 道次记录中的 grade 字段
        if (p.grade) {
            const matchChinese = p.grade.match(/([一二三四五六])年级/);
            if (matchChinese) return GRADE_MAP_CN[matchChinese[1]];
            const matchDigit = p.grade.match(/^([1-6])/);
            if (matchDigit) return matchDigit[1];
        }

        // 3b. 运动员编号首位（如 "21A01" -> "2" 表示二年级）
        const studentNo = p.athlete_number || p.athleteNumber || p.number || '';
        if (studentNo) {
            const matchFirstDigit = studentNo.match(/^([1-6])/);
            if (matchFirstDigit) return matchFirstDigit[1];
        }
    }

    return '';
};

/**
 * 智能提取性别信息
 * @param {Object} scheduleItem
 * @returns {'男'|'女'|'混合'}
 */
export const detectGender = (scheduleItem) => {
    // 0. 优先尝试从高层级信息提取 (Title/EventName)
    const contextSources = [
        scheduleItem.eventName,
        scheduleItem.gender,
        scheduleItem.sex
    ].filter(Boolean);

    for (const text of contextSources) {
        if (['男', 'M', 'Male', 'male'].includes(text) || (typeof text === 'string' && (text.includes('男') || text.includes('男子')))) return '男';
        if (['女', 'F', 'Female', 'female'].includes(text) || (typeof text === 'string' && (text.includes('女') || text.includes('女子')))) return '女';
        if (typeof text === 'string' && text.includes('混合')) return '混合';
    }

    // 1. 如果未明确，从参与者推断
    let assignments = scheduleItem.laneAssignments || scheduleItem.lane_assignments || [];
    if (assignments.length === 0 && scheduleItem.participants) {
        try {
            assignments = typeof scheduleItem.participants === 'string'
                ? JSON.parse(scheduleItem.participants)
                : scheduleItem.participants;
        } catch (e) {
            assignments = [];
        }
    }

    if (!Array.isArray(assignments) || assignments.length === 0) return '混合'; // 无法推断，默认为混合

    const votes = { '男': 0, '女': 0 };
    assignments.forEach(p => {
        const g = p.gender || p.sex;
        if (['M', 'Male', 'male', '男', '1', 1].includes(g)) votes['男']++;
        else if (['F', 'Female', 'female', '女', '2', 2].includes(g)) votes['女']++;
    });

    if (votes['男'] > 0 && votes['女'] === 0) return '男';
    if (votes['女'] > 0 && votes['男'] === 0) return '女';
    return '混合';
};

/**
 * 格式化年级显示
 * @param {string} gradeVal - 年级值 '1'
 * @returns {string} '一年级'
 */
export const formatGrade = (gradeVal) => {
    if (!gradeVal) return '';
    return GRADE_MAP_VAL[gradeVal] || (gradeVal.includes('年级') ? gradeVal : `${gradeVal}年级`);
};

/**
 * 核心分组逻辑
 * 将碎片化的赛程记录聚合成逻辑上的“一组比赛”
 * 解决 duplicate records 问题
 * 
 * @param {Array} rawItems - 原始赛程列表
 * @returns {Array} 聚合后的赛程列表 (每个item包含 childrenSchedules)
 */
export const aggregateSchedules = (rawItems) => {
    if (!rawItems || !Array.isArray(rawItems)) return [];

    const groupedMap = {};

    rawItems.forEach(item => {
        // 提取关键特征
        const grade = detectGrade(item);
        const eventId = item.event_id || item.eventId;
        const gender = detectGender(item);
        // round 默认为决赛
        const round = item.round_name || item.roundName || '决赛';

        // 生成聚合Key：项目 + 年级 + 性别 + 轮次
        // 只有这四个要素都相同，才会被归为“同一场竞技”进行管理
        // 使用 'unknown' 处理缺失值，避免 null 导致的分裂
        const groupKey = `${eventId}_${grade || 'unknown'}_${gender || 'unknown'}_${round}`;

        if (!groupedMap[groupKey]) {
            // 深度克隆第一个元素作为主记录
            groupedMap[groupKey] = {
                ...item,
                // 覆盖/标准化关键字段
                grade: grade, // 固化提取出的年级
                gender: gender, // 固化提取出的性别
                _generatedKey: groupKey,
                // 初始化聚合容器
                childrenSchedules: [item],
                // 统计信息
                aggregatedGroupCount: 1, // 记录实际包含了几个 Group/Heat
                totalAthletes: countAthletes(item)
            };
        } else {
            // 合并后续记录
            const group = groupedMap[groupKey];

            // 检查是否是完全重复的 Heat (ID不同但 heat_number 相同)
            // 如果 heat_number 相同，说明是脏数据重复，或者是同一组的数据碎片
            const existingHeatNumbers = new Set(group.childrenSchedules.map(c => c.heat_number || c.heatNumber));
            const currentHeatNum = item.heat_number || item.heatNumber;

            // 只有当这是一个新的 Heat (或者是第一条) 时，组数才+1
            // 如果 heat_number 已经存在，我们认为这是数据碎片，不增加组数计数，但仍收集 ID 以便删除
            if (!existingHeatNumbers.has(currentHeatNum)) {
                group.aggregatedGroupCount += 1;
            }

            group.childrenSchedules.push(item);
            group.totalAthletes += countAthletes(item);

            // 更新时间范围 (取最早开始和最晚结束)
            if (item.startTime < group.startTime) group.startTime = item.startTime;
            if (item.endTime > group.endTime) group.endTime = item.endTime;
        }
    });

    // 转换回数组并排序 (按时间)
    return Object.values(groupedMap).sort((a, b) => {
        const tA = new Date(`${a.date}T${a.startTime}`).getTime();
        const tB = new Date(`${b.date}T${b.startTime}`).getTime();
        return tA - tB;
    });
};

/**
 * 辅助：计算单条记录的运动员数
 */
function countAthletes(item) {
    const list = item.laneAssignments || item.lane_assignments || item.participants;
    if (Array.isArray(list)) return list.length;
    // 简单处理 JSON string 情况
    if (typeof list === 'string') {
        try { return JSON.parse(list).length; } catch (e) { }
    }
    return 0;
}
/**
 * 智能班级格式化显示工具
 * 集成年级检测、编号解析和名称美化
 * 
 * @param {Object} params
 * @param {string} params.className - 原始班级名称 (如 "主校区1班")
 * @param {string} params.grade - 年级信息 (如 "一年级", "1")
 * @param {string} params.classCode - 5位班级代码 (如 "11011")
 * @param {string} params.athleteNumber - 运动员编号 (如 "43A02")
 * @returns {string} 格式化后的班级名称 (如 "一年级1班")
 */
export const smartFormatClassName = ({ className, grade, classCode, athleteNumber }) => {
    let displayGrade = '';
    let displayClass = '';

    // 1. 标准化提取年级中文名 ('1' -> '一')
    const getGradeCn = (g) => {
        if (!g) return '';
        const match = String(g).match(/([一二三四五六])年级/);
        if (match) return match[1];
        const num = parseInt(g);
        if (!isNaN(num)) return ['一', '二', '三', '四', '五', '六'][(num % 10) - 1] || '';
        if (/^[一二三四五六]$/.test(g)) return g;
        return '';
    };

    // 2. 优先级 A: 5位班级代码解析 (11011)
    const targetCode = classCode || (typeof className === 'string' && /^\d{5}$/.test(className) ? className : null);
    if (targetCode && /^\d{5}$/.test(targetCode)) {
        const gradePart = targetCode.substring(0, 2);
        const classPart = targetCode.substring(2, 4);
        const gradeNum = parseInt(gradePart) % 10 || parseInt(gradePart);
        displayGrade = ['一', '二', '三', '四', '五', '六'][gradeNum - 1] || '';
        displayClass = parseInt(classPart);
    }

    // 3. 优先级 B: 运动员编号解析 (43A02 -> 4代表四年级，3代表3班)
    if (!displayGrade && athleteNumber && /^[1-6][1-9]/.test(athleteNumber)) {
        displayGrade = ['一', '二', '三', '四', '五', '六'][parseInt(athleteNumber[0]) - 1];
        displayClass = parseInt(athleteNumber[1]);
    }

    // 4. 优先级 C: 原始数据补全
    if (!displayGrade) displayGrade = getGradeCn(grade);

    if (!displayClass && className && typeof className === 'string') {
        const match = className.match(/(\d+)班/);
        if (match) displayClass = match[1];
    }

    // 5. 组合最终文本
    if (displayGrade && displayClass) {
        return `${displayGrade}年级${displayClass}班`;
    }

    // 兜底：如果解析失败，尽量利用已知信息
    if (displayGrade && className && !className.includes(displayGrade)) {
        return `${displayGrade}年级${className.replace(/.*校区/, '')}`;
    }

    return className || '未知班级';
};
