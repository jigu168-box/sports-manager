# API V2 快速迁移步骤

## 🚀 立即开始迁移

### 第1步：使用迁移工具 (5分钟)

```bash
# 1. 进入迁移工具目录
cd migration-tools

# 2. 安装依赖
npm install

# 3. 创建V2服务文件
npm run create-services

# 4. 检查当前状态
npm run check-migration

# 5. 测试V2 API
npm run test-compatibility
```

### 第2步：配置V2服务 (10分钟)

1. **修改API配置**
   编辑 `frontend/src/services/apiV2Config.js`:
   ```javascript
   const API_V2_CONFIG = {
     baseURL: 'http://localhost:8001/api/v2', // 确保端口正确
     timeout: 10000,
     headers: {
       'Content-Type': 'application/json',
     }
   };
   ```

2. **创建完整的服务文件**
   ```bash
   # 复制以下文件到 frontend/src/services/
   # - adminV2.js (管理员服务)
   # - academicV2.js (学术管理服务)  
   # - sportsV2.js (体育管理服务)
   ```

### 第3步：迁移第一个组件 (15分钟)

选择一个简单的组件开始迁移，比如登录组件：

```javascript
// 原来的V1代码
import { login } from '../services/api';

// 新的V2代码
import { authV2Service } from '../services';

// 在组件中使用
const handleLogin = async (formData) => {
  try {
    const response = await authV2Service.login(formData.username, formData.password);
    localStorage.setItem('token', response.access_token);
    // 处理登录成功
  } catch (error) {
    // 处理错误
  }
};
```

### 第4步：逐步迁移其他组件 (按需进行)

**推荐迁移顺序：**
1. 认证相关组件 (登录、注册)
2. 用户管理组件
3. 学生管理组件
4. 班级管理组件
5. 其他功能组件

### 第5步：验证和测试 (持续进行)

```bash
# 定期检查迁移进度
cd migration-tools
npm run check-migration

# 测试API兼容性
npm run test-compatibility

# 运行完整检查
npm run full-check
```

---

## 📋 每日迁移检查清单

### 开始工作前
- [ ] 运行 `npm run check-migration` 查看进度
- [ ] 运行 `npm run test-compatibility` 确保API正常

### 迁移组件时
- [ ] 备份原组件代码
- [ ] 更新API调用为V2版本
- [ ] 测试组件功能
- [ ] 提交代码更改

### 结束工作后
- [ ] 运行迁移检查工具
- [ ] 更新迁移进度文档
- [ ] 记录遇到的问题和解决方案

---

## 🛠️ 常用命令速查

```bash
# 创建V2服务文件
cd migration-tools && npm run create-services

# 检查迁移进度
cd migration-tools && npm run check-migration

# 测试V2 API
cd migration-tools && npm run test-compatibility

# 启动后端服务
cd backend && python main.py

# 启动前端服务
cd frontend && npm start

# 查看API文档
# 访问 http://localhost:8001/docs
```

---

## ⚡ 快速问题解决

### 问题1：API调用失败
```bash
# 检查后端服务是否运行
curl http://localhost:8001/api/v2/

# 检查认证token是否有效
# 在浏览器开发者工具中查看Network标签
```

### 问题2：迁移进度不更新
```bash
# 清除缓存重新检查
cd migration-tools
rm -f migration-report.json
npm run check-migration
```

### 问题3：组件报错
```javascript
// 检查导入路径是否正确
import { authV2Service } from '../services'; // ✅ 正确
import { authV2Service } from '../services/authV2'; // ❌ 错误

// 检查API响应格式是否匹配
console.log('API响应:', response.data);
```

---

## 🎯 迁移目标

- **第1周**：完成认证和用户管理模块迁移 (目标进度: 30%)
- **第2周**：完成学生和班级管理模块迁移 (目标进度: 70%)  
- **第3周**：完成所有模块迁移和测试 (目标进度: 100%)

---

## 📞 需要帮助？

1. **查看详细迁移计划**：`V2_MIGRATION_PLAN.md`
2. **查看工具文档**：`migration-tools/README.md`
3. **查看API对比**：`API_V2_MIGRATION_GUIDE.md`

**记住：迁移是渐进的过程，V1和V2可以并存，不用担心破坏现有功能！** 🚀