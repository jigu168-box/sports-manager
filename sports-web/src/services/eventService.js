import api from './api';

export const eventService = {
    // 获取项目列表
    getEvents: async (meetId, params = {}) => {
        const response = await api.get(`/sports/meets/${meetId}/events/`, { params });
        return response.data;
    }
};
