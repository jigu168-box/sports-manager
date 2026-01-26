import api from './api';

export const registrationService = {
    // 获取报名列表
    getRegistrations: async (params = {}) => {
        // params: { sports_meet_id, event_id, status }
        const response = await api.get('/sports/registrations/', { params });
        // Backend returns PaginatedRegistrationResponse { items: [], ... }
        return response.data;
    },

    // 自动通过所有报名 (Dev utility)
    approveAll: async (meetId) => {
        // This might need a specific backend endpoint or loop
        // Placeholder for now
    }
};
