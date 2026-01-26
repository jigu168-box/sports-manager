import api from './api';

export const resultService = {
    // 获取成绩列表 (按赛程或项目)
    getResults: async (params) => {
        // 后端是分页接口，返回 { items: [], total: ... }
        // 注意：URL 使用尾部斜杠，避免 FastAPI 重定向时丢失 Authorization 头部
        const response = await api.get('/sports/results/', { params });
        return response.data.items || [];
    },

    // 批量保存/更新成绩
    saveResults: async (payload) => {
        // payload: { sports_meet_id, event_id, schedule_id, results: [...] }
        // 注意：后端接受的 key 是 'results' 而不是 'items'
        const response = await api.post('/sports/results/batch/', payload);
        return response.data;
    },

    // 计算排名 (通常批量保存后会自动计算，但也可以手动触发)
    calculateRank: async (eventId) => {
        const response = await api.post('/sports/results/calculate-rankings/', { event_id: eventId });
        return response.data;
    }
};
