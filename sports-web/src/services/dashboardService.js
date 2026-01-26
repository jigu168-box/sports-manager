import api from './api';

export const dashboardService = {
    // 获取赛事总览数据
    getOverview: async (sportsMeetId) => {
        const response = await api.get('/sports/dashboard/overview/', {
            params: { sports_meet_id: sportsMeetId }
        });
        return response.data;
    },

    // 获取当前和即将开始的赛程
    getCurrentSchedule: async (sportsMeetId) => {
        const response = await api.get('/sports/dashboard/current-schedule/', {
            params: { sports_meet_id: sportsMeetId }
        });
        return response.data;
    },

    // 获取最新战报
    getRecentResults: async (sportsMeetId) => {
        const response = await api.get('/sports/dashboard/recent-results/', {
            params: { sports_meet_id: sportsMeetId }
        });
        return response.data;
    },

    // 获取积分榜
    getStandings: async (sportsMeetId, groupBy = 'class') => {
        const response = await api.get('/sports/dashboard/standings/', {
            params: {
                sports_meet_id: sportsMeetId,
                group_by: groupBy
            }
        });
        return response.data;
    }
};
