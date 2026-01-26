import api from './api';

export const sportsService = {
  // 体测管理
  tests: {
    // 获取体测记录列表
    getList: async (params = {}) => {
      const response = await api.get('/sports/tests/', { params });
      return response.data;
    },

    // 获取体测记录详情
    getById: async (testId) => {
      const response = await api.get(`/sports/tests/${testId}/`);
      return response.data;
    },

    // 创建体测记录
    create: async (testData) => {
      const response = await api.post('/sports/tests/', testData);
      return response.data;
    },

    // 更新体测记录
    update: async (testId, testData) => {
      const response = await api.put(`/sports/tests/${testId}/`, testData);
      return response.data;
    },

    // 删除体测记录
    delete: async (testId) => {
      const response = await api.delete(`/sports/tests/${testId}/`);
      return response.data;
    },

    // 批量导入体测成绩
    batchImport: async (importData) => {
      const response = await api.post('/sports/tests/batch-import/', importData);
      return response.data;
    },

    // 获取体测统计
    getStatistics: async (params = {}) => {
      const response = await api.get('/sports/tests/statistics/summary/', { params });
      return response.data;
    },

    // 获取国家标准
    getNationalStandards: async (params = {}) => {
      const response = await api.get('/sports/tests/standards/national/', { params });
      return response.data;
    }
  }
};