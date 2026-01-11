import apiV2 from './apiV2';

export const academicV2Service = {
  // 学年管理
  academicYear: {
    // 获取当前学年
    getCurrent: async () => {
      const response = await apiV2.get('/admin/system/academic-year');
      return response.data;
    },

    // 更新当前学年（管理员）
    updateCurrent: async (academicYear) => {
      const response = await apiV2.put('/admin/system/academic-year', { academic_year: academicYear });
      return response.data;
    }
  },

  // 学生管理
  students: {
    // 获取学生列表
    getList: async (params = {}) => {
      const response = await apiV2.get('/academic/students/', { params });
      return response.data;
    },

    // 获取学生详情
    getById: async (studentId) => {
      const response = await apiV2.get(`/academic/students/${studentId}`);
      return response.data;
    },

    // 创建学生
    create: async (studentData) => {
      const response = await apiV2.post('/academic/students/', studentData);
      return response.data;
    },

    // 更新学生
    update: async (studentId, studentData) => {
      const response = await apiV2.put(`/academic/students/${studentId}`, studentData);
      return response.data;
    },

    // 删除学生
    delete: async (studentId) => {
      const response = await apiV2.delete(`/academic/students/${studentId}`);
      return response.data;
    },

    // 清空所有学生（软删除）
    deleteAll: async () => {
      const response = await apiV2.delete('/academic/students/');
      return response.data;
    },

    // 永久删除所有学生
    permanentDeleteAll: async () => {
      const response = await apiV2.delete('/academic/students/all/permanent');
      return response.data;
    },

    // 批量导入学生（异步任务）
    batchImport: async (importData) => {
      const response = await apiV2.post('/academic/students/batch-import', importData);
      return response.data;
    },

    // 获取导入任务状态
    getImportStatus: async (taskId) => {
      const response = await apiV2.get(`/academic/students/import-status/${taskId}`);
      return response.data;
    },

    // 上传学生文件
    uploadFile: async (file) => {
      const formData = new FormData();
      formData.append('file', file);
      const response = await apiV2.post('/academic/students/upload-file', formData, {
        headers: {
          'Content-Type': 'multipart/form-data'
        }
      });
      return response.data;
    },

    // 导出学生数据
    export: async (format = 'excel') => {
      const response = await apiV2.get('/academic/students/export', {
        params: { format },
        responseType: 'blob'
      });
      return response;
    },

    // 获取学生班级历史
    getClasses: async (studentId) => {
      const response = await apiV2.get(`/academic/students/${studentId}/classes`);
      return response.data;
    },

    // 分配学生到班级
    assignToClass: async (studentId, assignmentData) => {
      const response = await apiV2.post(`/academic/students/${studentId}/classes`, assignmentData);
      return response.data;
    },

    // 从班级移除学生
    removeFromClass: async (studentId, classId, params) => {
      const response = await apiV2.delete(`/academic/students/${studentId}/classes/${classId}`, { params });
      return response.data;
    },

    // 获取学生统计信息
    getStatistics: async () => {
      const response = await apiV2.get('/academic/students/statistics');
      return response.data;
    }
  },

  // 班级管理
  classes: {
    // 获取班级列表
    getList: async (params = {}) => {
      const response = await apiV2.get('/academic/classes/', { params });
      return response.data;
    },

    // 获取班级详情
    getById: async (classId) => {
      const response = await apiV2.get(`/academic/classes/${classId}`);
      return response.data;
    },

    // 根据编码获取班级
    getByCode: async (classCode) => {
      const response = await apiV2.get(`/academic/classes/code/${classCode}`);
      return response.data;
    },

    // 创建班级
    create: async (classData) => {
      const response = await apiV2.post('/academic/classes/', classData);
      return response.data;
    },

    // 更新班级
    update: async (classId, classData) => {
      const response = await apiV2.put(`/academic/classes/${classId}`, classData);
      return response.data;
    },

    // 删除班级
    delete: async (classId) => {
      const response = await apiV2.delete(`/academic/classes/${classId}`);
      return response.data;
    },

    // 获取班级学生
    getStudents: async (classId, params = {}) => {
      const response = await apiV2.get(`/academic/classes/${classId}/students`, { params });
      return response.data;
    },

    // 清空所有班级
    deleteAll: async () => {
      const response = await apiV2.delete('/academic/classes/deleteAll');
      return response.data;
    },

    // 导出班级数据
    export: async (format = 'excel') => {
      const response = await apiV2.get('/academic/classes/export', {
        params: { format },
        responseType: 'blob'
      });
      return response;
    },

    // 班级编码工具
    codes: {
      // 生成班级编码
      generate: async (params) => {
        const response = await apiV2.get('/academic/classes/codes/generate', { params });
        return response.data;
      },

      // 解析班级编码
      parse: async (classCode) => {
        const response = await apiV2.get(`/academic/classes/codes/parse/${classCode}`);
        return response.data;
      },

      // 验证班级编码
      validate: async (classCode) => {
        const response = await apiV2.get(`/academic/classes/codes/validate/${classCode}`);
        return response.data;
      },

      // 搜索班级编码
      search: async (params) => {
        const response = await apiV2.get('/academic/classes/codes/search', { params });
        return response.data;
      },

      // 获取编码统计
      getStatistics: async () => {
        const response = await apiV2.get('/academic/classes/codes/statistics');
        return response.data;
      }
    }
  }
};