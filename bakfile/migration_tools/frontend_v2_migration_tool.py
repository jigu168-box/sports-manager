#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
前端V2迁移工具
自动化前端API调用从V1迁移到V2
"""

import os
import re
import json
from pathlib import Path
import shutil
from datetime import datetime

class FrontendV2MigrationTool:
    """前端V2迁移工具"""
    
    def __init__(self):
        self.frontend_src = Path("sports-web/src")
        self.backup_dir = Path("frontend_v2_migration_backup")
        self.backup_dir.mkdir(exist_ok=True)
        
        # V1到V2的端点映射
        self.endpoint_mapping = {
            # 认证端点
            '/api/v1/auth/login': '/api/v2/auth/login',
            '/api/v1/auth/register': '/api/v2/auth/register',
            '/api/v1/auth/me': '/api/v2/auth/me',
            '/api/v1/auth/refresh': '/api/v2/auth/refresh',
            '/api/v1/auth/change-password': '/api/v2/auth/change-password',
            
            # 用户管理端点
            '/api/v1/users': '/api/v2/admin/users/',
            '/api/v1/users/': '/api/v2/admin/users/',
            
            # 学生管理端点
            '/api/v1/students': '/api/v2/academic/students/',
            '/api/v1/students/': '/api/v2/academic/students/',
            '/api/v1/students/import': '/api/v2/academic/students/batch-import',
            '/api/v1/students/export': '/api/v2/academic/students/export',
            
            # 班级管理端点
            '/api/v1/classes': '/api/v2/academic/classes/',
            '/api/v1/classes/': '/api/v2/academic/classes/',
            '/api/v1/classes/codes/generate': '/api/v2/academic/classes/codes/generate',
            '/api/v1/classes/codes/parse': '/api/v2/academic/classes/codes/parse',
            '/api/v1/classes/codes/validate': '/api/v2/academic/classes/codes/validate',
            '/api/v1/classes/codes/search': '/api/v2/academic/classes/codes/search',
            '/api/v1/classes/codes/statistics': '/api/v2/academic/classes/codes/statistics',
            
            # 体测管理端点
            '/api/v1/physical-tests': '/api/v2/sports/tests/',
            '/api/v1/physical-tests/': '/api/v2/sports/tests/',
            '/api/v1/physical-tests/statistics': '/api/v2/sports/tests/statistics/summary',
            '/api/v1/physical-tests/import': '/api/v2/sports/tests/batch-import',
        }
        
        # API基础URL更新
        self.base_url_mapping = {
            'http://localhost:8002': 'http://localhost:8001',
            'localhost:8002': 'localhost:8001',
            ':8002': ':8001'
        }
    
    def backup_files(self, files_to_backup):
        """备份文件"""
        print("🔄 创建文件备份...")
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        for file_path in files_to_backup:
            if os.path.exists(file_path):
                relative_path = Path(file_path).relative_to(Path("."))
                backup_path = self.backup_dir / f"{timestamp}_{relative_path.name}"
                
                try:
                    shutil.copy2(file_path, backup_path)
                    print(f"  ✅ 备份: {file_path} -> {backup_path}")
                except Exception as e:
                    print(f"  ❌ 备份失败: {file_path} - {e}")
    
    def update_api_service_file(self):
        """更新API服务文件"""
        print("🔧 更新API服务文件...")
        
        api_file = self.frontend_src / "services" / "api.js"
        
        if not api_file.exists():
            print(f"  ❌ API服务文件不存在: {api_file}")
            return False
        
        try:
            content = api_file.read_text(encoding='utf-8')
            original_content = content
            
            # 更新基础URL
            for old_url, new_url in self.base_url_mapping.items():
                content = content.replace(old_url, new_url)
            
            # 更新API端点
            for old_endpoint, new_endpoint in self.endpoint_mapping.items():
                # 处理字符串中的端点
                content = re.sub(
                    rf"['\"]({re.escape(old_endpoint)})['\"]",
                    f"'{new_endpoint}'",
                    content
                )
                
                # 处理模板字符串中的端点
                content = re.sub(
                    rf"`({re.escape(old_endpoint)})",
                    f"`{new_endpoint}",
                    content
                )
            
            # 添加V2标识注释
            if content != original_content:
                header_comment = "// API 服务配置 - V2迁移版本\n"
                if not content.startswith(header_comment):
                    content = header_comment + content
                
                api_file.write_text(content, encoding='utf-8')
                print(f"  ✅ 更新API服务文件: {api_file}")
                return True
            else:
                print(f"  ℹ️ API服务文件无需更新: {api_file}")
                return True
                
        except Exception as e:
            print(f"  ❌ 更新API服务文件失败: {e}")
            return False
    
    def update_auth_slice(self):
        """更新认证状态管理"""
        print("🔧 更新认证状态管理...")
        
        auth_slice_file = self.frontend_src / "store" / "authSlice.js"
        
        if not auth_slice_file.exists():
            print(f"  ❌ 认证状态文件不存在: {auth_slice_file}")
            return False
        
        try:
            content = auth_slice_file.read_text(encoding='utf-8')
            original_content = content
            
            # 更新基础URL
            for old_url, new_url in self.base_url_mapping.items():
                content = content.replace(old_url, new_url)
            
            # 更新认证端点
            auth_endpoints = {
                '/api/v1/auth/login': '/api/v2/auth/login',
                '/api/v1/auth/register': '/api/v2/auth/register',
                '/api/v1/auth/me': '/api/v2/auth/me',
                '/api/v1/auth/change-password': '/api/v2/auth/change-password'
            }
            
            for old_endpoint, new_endpoint in auth_endpoints.items():
                content = re.sub(
                    rf"['\"]({re.escape(old_endpoint)})['\"]",
                    f"'{new_endpoint}'",
                    content
                )
            
            # 添加V2标识注释
            if content != original_content:
                header_comment = "// 认证状态管理 - V2迁移版本\n"
                if not content.startswith(header_comment):
                    content = header_comment + content
                
                auth_slice_file.write_text(content, encoding='utf-8')
                print(f"  ✅ 更新认证状态管理: {auth_slice_file}")
                return True
            else:
                print(f"  ℹ️ 认证状态管理无需更新: {auth_slice_file}")
                return True
                
        except Exception as e:
            print(f"  ❌ 更新认证状态管理失败: {e}")
            return False
    
    def update_component_imports(self):
        """更新组件中的API导入"""
        print("🔧 更新组件API导入...")
        
        components_to_update = [
            "pages/ClassCodeManagement.jsx",
            "components/ClassCode/ClassCodeSearch.jsx",
            "components/ClassCode/ClassCodeInput.jsx"
        ]
        
        updated_count = 0
        
        for component_path in components_to_update:
            file_path = self.frontend_src / component_path
            
            if not file_path.exists():
                print(f"  ⚠️ 组件文件不存在: {file_path}")
                continue
            
            try:
                content = file_path.read_text(encoding='utf-8')
                original_content = content
                
                # 更新导入语句中的API调用
                # 这里主要是确保组件使用更新后的API服务
                # 实际的端点更新已经在API服务文件中完成
                
                if content != original_content:
                    file_path.write_text(content, encoding='utf-8')
                    print(f"  ✅ 更新组件: {file_path}")
                    updated_count += 1
                else:
                    print(f"  ℹ️ 组件无需更新: {file_path}")
                    
            except Exception as e:
                print(f"  ❌ 更新组件失败: {file_path} - {e}")
        
        print(f"  📊 更新组件数量: {updated_count}")
        return updated_count > 0
    
    def create_v2_api_service(self):
        """创建V2 API服务文件"""
        print("🔧 创建V2 API服务文件...")
        
        v2_api_content = '''// V2 API 服务 - 完全迁移版本
import axios from 'axios'
import { API_CONFIG, API_ENDPOINTS, getApiUrl } from '../config/api'

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8001'

// 创建 axios 实例
const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json'
  },
  timeout: 60000
})

// 请求拦截器
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('access_token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => Promise.reject(error)
)

// 响应拦截器
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('access_token')
      localStorage.removeItem('user_info')
      window.location.href = '/login'
    }
    return Promise.reject(error)
  }
)

// 认证API (V2)
export const authAPI = {
  login: async (username, password) => {
    const response = await api.post(getApiUrl(API_ENDPOINTS.AUTH.LOGIN), {
      username, password
    })
    return response.data
  },
  
  register: async (userData) => {
    const response = await api.post(getApiUrl(API_ENDPOINTS.AUTH.REGISTER), userData)
    return response.data
  },
  
  getCurrentUser: async () => {
    const response = await api.get(getApiUrl(API_ENDPOINTS.AUTH.ME))
    return response.data
  },
  
  changePassword: async (passwordData) => {
    const response = await api.put(getApiUrl(API_ENDPOINTS.AUTH.CHANGE_PASSWORD), passwordData)
    return response.data
  }
}

// 学生管理API (V2)
export const studentAPI = {
  getStudents: async (params = {}) => {
    const response = await api.get(getApiUrl(API_ENDPOINTS.STUDENTS.LIST), { params })
    return response.data
  },
  
  getStudent: async (studentId) => {
    const url = getApiUrl(API_ENDPOINTS.STUDENTS.UPDATE).replace('{id}', studentId)
    const response = await api.get(url)
    return response.data
  },
  
  createStudent: async (studentData) => {
    const response = await api.post(getApiUrl(API_ENDPOINTS.STUDENTS.CREATE), studentData)
    return response.data
  },
  
  updateStudent: async (studentId, studentData) => {
    const url = getApiUrl(API_ENDPOINTS.STUDENTS.UPDATE).replace('{id}', studentId)
    const response = await api.put(url, studentData)
    return response.data
  },
  
  deleteStudent: async (studentId) => {
    const url = getApiUrl(API_ENDPOINTS.STUDENTS.DELETE).replace('{id}', studentId)
    const response = await api.delete(url)
    return response.data
  },
  
  importStudents: async (fileData) => {
    const formData = new FormData()
    formData.append('file', fileData)
    const response = await api.post(getApiUrl(API_ENDPOINTS.STUDENTS.BATCH_IMPORT), formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })
    return response.data
  }
}

// 班级管理API (V2)
export const classAPI = {
  getClasses: async (params = {}) => {
    const response = await api.get(getApiUrl(API_ENDPOINTS.CLASSES.LIST), { params })
    return response.data
  },
  
  getClass: async (classId) => {
    const url = getApiUrl(API_ENDPOINTS.CLASSES.UPDATE).replace('{id}', classId)
    const response = await api.get(url)
    return response.data
  },
  
  createClass: async (classData) => {
    const response = await api.post(getApiUrl(API_ENDPOINTS.CLASSES.CREATE), classData)
    return response.data
  },
  
  updateClass: async (classId, classData) => {
    const url = getApiUrl(API_ENDPOINTS.CLASSES.UPDATE).replace('{id}', classId)
    const response = await api.put(url, classData)
    return response.data
  },
  
  deleteClass: async (classId) => {
    const url = getApiUrl(API_ENDPOINTS.CLASSES.DELETE).replace('{id}', classId)
    const response = await api.delete(url)
    return response.data
  },
  
  getClassByCode: async (classCode) => {
    const url = getApiUrl(API_ENDPOINTS.CLASSES.BY_CODE).replace('{code}', classCode)
    const response = await api.get(url)
    return response.data
  }
}

// 体测管理API (V2)
export const physicalTestAPI = {
  getPhysicalTests: async (params = {}) => {
    const response = await api.get(getApiUrl(API_ENDPOINTS.SPORTS_TESTS.LIST), { params })
    return response.data
  },
  
  createPhysicalTest: async (testData) => {
    const response = await api.post(getApiUrl(API_ENDPOINTS.SPORTS_TESTS.CREATE), testData)
    return response.data
  },
  
  getPhysicalTestStatistics: async (params = {}) => {
    const response = await api.get(getApiUrl(API_ENDPOINTS.SPORTS_TESTS.STATISTICS), { params })
    return response.data
  }
}

// 管理员API (V2)
export const adminAPI = {
  getUsers: async (params = {}) => {
    const response = await api.get(getApiUrl(API_ENDPOINTS.ADMIN_USERS.LIST), { params })
    return response.data
  },
  
  getSystemInfo: async () => {
    const response = await api.get(getApiUrl(API_ENDPOINTS.ADMIN_SYSTEM.INFO))
    return response.data
  },
  
  getSystemHealth: async () => {
    const response = await api.get(getApiUrl(API_ENDPOINTS.ADMIN_SYSTEM.HEALTH))
    return response.data
  }
}

export default api
'''
        
        v2_api_file = self.frontend_src / "services" / "apiV2.js"
        
        try:
            v2_api_file.write_text(v2_api_content, encoding='utf-8')
            print(f"  ✅ 创建V2 API服务文件: {v2_api_file}")
            return True
        except Exception as e:
            print(f"  ❌ 创建V2 API服务文件失败: {e}")
            return False
    
    def generate_migration_report(self, results):
        """生成迁移报告"""
        report = {
            "timestamp": datetime.now().isoformat(),
            "migration_type": "frontend_v2_api_migration",
            "results": results,
            "endpoint_mappings": self.endpoint_mapping,
            "base_url_mappings": self.base_url_mapping,
            "files_processed": [],
            "success": all(results.values()),
            "recommendations": []
        }
        
        # 添加建议
        if report["success"]:
            report["recommendations"].extend([
                "✅ API迁移完成，建议进行功能测试",
                "🔄 建议更新前端组件逐步使用V2 API",
                "📊 建议监控V2 API性能表现",
                "🧪 建议进行端到端测试验证"
            ])
        else:
            report["recommendations"].extend([
                "⚠️ 部分迁移失败，请检查错误日志",
                "🔧 建议手动检查失败的文件",
                "💾 可以从备份恢复失败的文件",
                "🔄 建议重新运行迁移工具"
            ])
        
        return report
    
    def run_migration(self):
        """运行完整迁移"""
        print("🚀 开始前端V2迁移")
        print("=" * 60)
        
        # 需要备份的文件
        files_to_backup = [
            "sports-web/src/services/api.js",
            "sports-web/src/store/authSlice.js",
            "sports-web/src/pages/ClassCodeManagement.jsx",
            "sports-web/src/components/ClassCode/ClassCodeSearch.jsx",
            "sports-web/src/components/ClassCode/ClassCodeInput.jsx"
        ]
        
        # 备份文件
        self.backup_files(files_to_backup)
        
        # 执行迁移步骤
        results = {
            "api_service_updated": self.update_api_service_file(),
            "auth_slice_updated": self.update_auth_slice(),
            "components_updated": self.update_component_imports(),
            "v2_service_created": self.create_v2_api_service()
        }
        
        # 生成报告
        report = self.generate_migration_report(results)
        
        print("\n" + "=" * 60)
        print("📊 迁移结果总结")
        print("=" * 60)
        
        print(f"🔧 API服务文件更新: {'✅ 成功' if results['api_service_updated'] else '❌ 失败'}")
        print(f"🔐 认证状态管理更新: {'✅ 成功' if results['auth_slice_updated'] else '❌ 失败'}")
        print(f"📱 组件更新: {'✅ 成功' if results['components_updated'] else '❌ 失败'}")
        print(f"🆕 V2服务文件创建: {'✅ 成功' if results['v2_service_created'] else '❌ 失败'}")
        
        print(f"\n🎯 整体迁移状态: {'🎉 成功' if report['success'] else '⚠️ 部分失败'}")
        
        if report["recommendations"]:
            print(f"\n💡 建议:")
            for rec in report["recommendations"]:
                print(f"  {rec}")
        
        print(f"\n💾 备份位置: {self.backup_dir}")
        
        # 保存报告
        with open("frontend_v2_migration_report.json", "w", encoding="utf-8") as f:
            json.dump(report, f, indent=2, ensure_ascii=False)
        
        print(f"📄 详细报告: frontend_v2_migration_report.json")
        
        return report["success"]

def main():
    """主函数"""
    tool = FrontendV2MigrationTool()
    
    print("⚠️ 前端V2迁移工具")
    print("此工具将自动更新前端API调用从V1迁移到V2")
    print("=" * 60)
    
    # 确认操作
    confirm = input("是否继续执行迁移？(y/N): ").strip().lower()
    if confirm != 'y':
        print("操作已取消")
        return 0
    
    # 执行迁移
    success = tool.run_migration()
    
    return 0 if success else 1

if __name__ == "__main__":
    exit(main())