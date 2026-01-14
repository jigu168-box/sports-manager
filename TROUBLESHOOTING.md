# 测试项目配置页面故障排除指南

## 问题：加载测试项目失败

### 快速诊断

运行诊断脚本：
```bash
python diagnose_api_issue.py
```

### 常见问题和解决方案

#### 1. 后端服务未运行

**症状：**
- 浏览器控制台显示 `ERR_CONNECTION_REFUSED` 或 `Network Error`
- 无法访问 http://localhost:8000

**解决方案：**
```bash
cd sports-api
python main.py
```

确保看到类似输出：
```
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Application startup complete.
```

#### 2. 数据库为空

**症状：**
- API返回空数组
- 诊断脚本显示 "数据库中有 0 个测试项目"

**解决方案：**
```bash
python add_all_grades_complete.py
```

#### 3. 端口冲突

**症状：**
- 后端启动失败
- 提示端口已被占用

**解决方案：**

检查端口占用：
```bash
# Windows
netstat -ano | findstr :8000

# 杀死进程
taskkill /PID <进程ID> /F
```

或修改端口：
```bash
# 在 sports-api/main.py 最后添加
if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8001)  # 改为8001
```

#### 4. CORS错误

**症状：**
- 浏览器控制台显示 CORS 错误
- `Access-Control-Allow-Origin` 相关错误

**解决方案：**

检查 `sports-api/config.py` 中的CORS配置：
```python
cors_origins = [
    "http://localhost:3000",
    "http://localhost:3001",
    "http://127.0.0.1:3000"
]
```

#### 5. 路由未注册

**症状：**
- API返回 404 Not Found
- 访问 http://localhost:8000/api/national-standards/items 返回404

**解决方案：**

检查 `sports-api/main.py` 是否包含：
```python
from routes import auth, users, students, classes, national_standards

# 注册国家标准路由
app.include_router(national_standards.router, tags=["国家标准"])
```

#### 6. 前端API配置错误

**症状：**
- 前端请求发送到错误的地址
- 浏览器控制台显示 404 或其他错误

**解决方案：**

检查前端组件中的API配置：
```javascript
const api = axios.create({
  baseURL: 'http://localhost:8000',  // 确保端口正确
  timeout: 10000
})
```

### 详细调试步骤

#### 步骤1: 验证后端API

使用浏览器或curl测试：
```bash
# 浏览器访问
http://localhost:8000/api/national-standards/items

# 或使用curl
curl http://localhost:8000/api/national-standards/items
```

预期响应：
```json
{
  "success": true,
  "message": "获取测试项目成功",
  "data": {
    "items": [...],
    "total": 148,
    "version_id": 2
  }
}
```

#### 步骤2: 使用HTML测试页面

打开 `debug_api_test.html` 在浏览器中测试API：
```bash
# 直接双击打开文件，或
start debug_api_test.html
```

#### 步骤3: 检查浏览器控制台

1. 打开前端页面
2. 按 F12 打开开发者工具
3. 切换到 Console 标签
4. 查看错误信息

常见错误信息：
- `Network Error`: 后端未运行
- `404 Not Found`: 路由未注册或路径错误
- `CORS Error`: CORS配置问题
- `500 Internal Server Error`: 后端代码错误

#### 步骤4: 检查后端日志

查看后端控制台输出，寻找错误信息：
```
ERROR:    Exception in ASGI application
...
```

#### 步骤5: 使用Python测试脚本

```bash
python test_national_standards_api.py
```

### 完整的启动流程

#### 1. 初始化数据（首次运行）
```bash
python add_all_grades_complete.py
```

#### 2. 启动后端
```bash
cd sports-api
python main.py
```

等待看到：
```
INFO:     Application startup complete.
```

#### 3. 启动前端（新终端）
```bash
cd sports-web
npm start
```

等待看到：
```
Compiled successfully!
```

#### 4. 访问页面
```
http://localhost:3000
```

导航到：测试项目 -> 测试项目配置

### 验证清单

- [ ] 数据库有148个测试项目
- [ ] 后端服务运行在 http://localhost:8000
- [ ] 前端服务运行在 http://localhost:3000
- [ ] 可以访问 http://localhost:8000/api/national-standards/items
- [ ] 浏览器控制台无错误
- [ ] 页面显示年级分组概览

### 如果问题仍然存在

1. **重启所有服务**
   ```bash
   # 停止所有服务（Ctrl+C）
   # 重新启动后端和前端
   ```

2. **清除浏览器缓存**
   - 按 Ctrl+Shift+Delete
   - 清除缓存和Cookie

3. **检查防火墙**
   - 确保防火墙允许8000和3000端口

4. **查看完整错误日志**
   ```bash
   # 后端日志
   cat sports-api/logs/app.log
   ```

5. **使用备用端口**
   ```bash
   # 后端使用8001
   # 前端使用3001
   ```

### 获取帮助

如果以上方法都无法解决问题，请提供：
1. 浏览器控制台的完整错误信息
2. 后端控制台的输出
3. 诊断脚本的输出
4. 操作系统和浏览器版本

### 相关文件

- `diagnose_api_issue.py` - 自动诊断脚本
- `debug_api_test.html` - API测试页面
- `test_national_standards_api.py` - Python API测试
- `test_backend_simple.py` - 后端模块测试
