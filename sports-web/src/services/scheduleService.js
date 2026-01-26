import api from './api';

export const scheduleService = {
    // 获取赛程列表
    getSchedules: async (params = {}) => {
        const response = await api.get('/sports/schedules/', { params });
        return response.data;
    },

    // 创建赛程
    createSchedule: async (data) => {
        const response = await api.post('/sports/schedules/', data);
        return response.data;
    },

    // 更新赛程
    updateSchedule: async (id, data) => {
        const response = await api.put(`/sports/schedules/${id}/`, data);
        return response.data;
    },

    // 删除赛程
    deleteSchedule: async (id) => {
        const response = await api.delete(`/sports/schedules/${id}/`);
        return response.data;
    },

    // 生成下一轮（决赛）
    generateNextRound: async (data) => {
        // data: { sports_meet_id, event_id, ... }
        const response = await api.post('/sports/progression/generate-next-round', data);
        return response.data;
    },

    // 批量更新状态 (可选)
    batchUpdateStatus: async (ids, status) => {
        // 需要后端支持，或者前端循环调用
        // 暂且保留
    }
};
