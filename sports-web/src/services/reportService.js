import api from './api';

export const reportService = {
    // 获取积分/奖牌榜 (V2新报表接口)
    getStandings: async (sportsMeetId) => {
        const response = await api.get('/sports/reports/standings/', {
            params: { sports_meet_id: sportsMeetId }
        });
        return response.data;
    },

    // 旧接口保留兼容性，但推荐使用 getStandings
    getMedalTable: async (sportsMeetId) => {
        const response = await api.get('/sports/reports/standings/', {
            params: { sports_meet_id: sportsMeetId }
        });
        return response.data;
    },

    // 获取全量成绩册数据
    getResultsBook: async (sportsMeetId) => {
        const response = await api.get('/sports/reports/results-book/', {
            params: { sports_meet_id: sportsMeetId }
        });
        return response.data;
    },

    // 获取秩序册所需的全量赛程与报名信息
    getProgramData: async (sportsMeetId) => {
        // 这里可以直接获取所有赛程，MasterSchedulePrintView 和 StartListPrintView 需要这些数据
        const scheduleRes = await api.get('/sports/schedules/', {
            params: { sports_meet_id: sportsMeetId, limit: 1000, sort: 'scheduled_time' }
        });

        return {
            schedules: scheduleRes.data.items || []
        };
    },

    // 获取某项目完整成绩单 (单项打印使用)
    getEventResultSheet: async (eventId, scheduleId) => {
        const params = {};
        if (eventId) params.event_id = eventId;
        if (scheduleId) params.schedule_id = scheduleId;

        const response = await api.get('/sports/results/list', { params });
        return response.data;
    }
};
