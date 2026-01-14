# 故障排除工具集

## 🛠️ 工具列表

### 1. 自动诊断脚本
**文件：** `diagnose_api_issue.py`

**功能：**
- 检查数据库数据
- 检查后端模块
- 检查路由注册
- 检查前端配置

**使用：**
```bash
python diagnose_api_issue.py
```

### 2. API测试页面
**文件：** `debug_api_test.html`

**功能：**
- 浏览器中直接测试API
- 可视化显示响应数据
- 无需命令行

**使用：**
```bash
# 双击打开或
start debug_api_test.html
```

### 3. Python API测试
**文件：** `test_national_standards_api.py`

**功能：**
- 测试所有API端点
- 显示详细的请求和响应
- 验证数据正确性

**使用：**
```bash
python test_national_standards_api.py
```

### 4. 后端模块测试
**文件：** `test_backend_simple.py`

**功能：**
- 测试模块导入
- 测试数据库连接
- 测试数据查询

**使用：**
```bash
python test_backend_simple.py
```

### 5. 一键启动脚本
**文件：** `start_all_services.bat`

**功能：**
- 自动诊断
- 启动后端服务
- 启动前端服务
- 打开浏览器

**使用：**
```bash
start_all_services.bat
```

### 6. 快速测试脚本
**文件：** `quick_start_test_config.bat`

**功能：**
- 检查数据
- 测试API
- 显示启动说明

**使用：**
```bash
quick_start_test_config.bat
```

## 🔍 故障排除流程

### 问题：加载测试项目失败

#### 第一步：运行诊断
```bash
python diagnose_api_issue.py
```

查看输出，确认：
- ✓ 数据库中有 148 个测试项目
- ✓ 路由模块导入成功
- ✓ 路由已注册
- ✓ 前端配置正确

#### 第二步：测试后端
```bash
python test_backend_simple.py
```

确认：
- ✓ 模块导入成功
- ✓ 数据库连接成功
- ✓ 数据查询成功

#### 第三步：启动服务
```bash
# 方式1：一键启动
start_all_services.bat

# 方式2：手动启动
# 终端1
cd sports-api
python main.py

# 终端2
cd sports-web
npm start
```

#### 第四步：测试API
```bash
# 方式1：使用HTML页面
start debug_api_test.html

# 方式2：使用Python脚本
python test_national_standards_api.py

# 方式3：使用浏览器
# 访问 http://localhost:8000/api/national-standards/items
```

#### 第五步：检查前端
1. 打开 http://localhost:3000
2. 按 F12 打开开发者工具
3. 切换到 Console 标签
4. 导航到测试项目配置页面
5. 查看错误信息

## 📋 常见问题速查

| 问题 | 诊断工具 | 解决方案 |
|------|----------|----------|
| 数据库为空 | `diagnose_api_issue.py` | `python add_all_grades_complete.py` |
| 后端未运行 | 浏览器访问8000端口 | `cd sports-api && python main.py` |
| 路由未注册 | `diagnose_api_issue.py` | 检查 `main.py` |
| API返回404 | `debug_api_test.html` | 检查路由配置 |
| CORS错误 | 浏览器控制台 | 检查 `config.py` |
| 前端配置错误 | `diagnose_api_issue.py` | 检查组件代码 |

## 🎯 快速解决方案

### 问题1：后端启动失败
```bash
# 检查端口占用
netstat -ano | findstr :8000

# 杀死进程
taskkill /PID <进程ID> /F

# 重新启动
cd sports-api
python main.py
```

### 问题2：前端无法连接后端
```bash
# 检查后端是否运行
curl http://localhost:8000/health

# 检查CORS配置
# 编辑 sports-api/config.py
cors_origins = ["http://localhost:3000"]
```

### 问题3：数据加载失败
```bash
# 重新初始化数据
python add_all_grades_complete.py

# 验证数据
python check_all_grades.py
```

## 📚 相关文档

- [故障排除指南](TROUBLESHOOTING.md) - 详细的故障排除步骤
- [使用指南](TEST_ITEM_CONFIG_GUIDE.md) - 功能使用说明
- [实现总结](IMPLEMENTATION_SUMMARY.md) - 技术实现细节

## 💡 调试技巧

### 1. 查看后端日志
```bash
# 实时查看日志
tail -f sports-api/logs/app.log

# Windows
type sports-api\logs\app.log
```

### 2. 使用浏览器开发者工具
- Network 标签：查看API请求和响应
- Console 标签：查看JavaScript错误
- Application 标签：查看LocalStorage和Cookie

### 3. 使用Postman或curl
```bash
# 测试GET请求
curl http://localhost:8000/api/national-standards/items

# 测试带参数的请求
curl "http://localhost:8000/api/national-standards/items?grade=小学一年级"
```

### 4. 启用详细日志
在 `sports-api/config.py` 中：
```python
log_level = "DEBUG"  # 改为DEBUG级别
```

## 🔧 高级调试

### 使用Python调试器
```python
# 在代码中添加断点
import pdb; pdb.set_trace()

# 或使用ipdb
import ipdb; ipdb.set_trace()
```

### 使用React DevTools
1. 安装 React Developer Tools 浏览器扩展
2. 打开前端页面
3. 使用 Components 标签查看组件状态

### 检查网络请求
```javascript
// 在浏览器控制台中
// 查看所有fetch请求
performance.getEntriesByType('resource')
  .filter(r => r.name.includes('api'))
```

## 📞 获取帮助

如果以上工具都无法解决问题，请提供：

1. **诊断脚本输出**
   ```bash
   python diagnose_api_issue.py > diagnosis.txt
   ```

2. **后端日志**
   ```bash
   # 最后100行
   tail -n 100 sports-api/logs/app.log
   ```

3. **浏览器控制台截图**
   - Network 标签的失败请求
   - Console 标签的错误信息

4. **系统信息**
   - 操作系统版本
   - Python版本：`python --version`
   - Node版本：`node --version`
   - npm版本：`npm --version`

## ✅ 验证清单

使用此清单确认系统正常运行：

- [ ] 运行 `python diagnose_api_issue.py` 全部通过
- [ ] 运行 `python test_backend_simple.py` 全部通过
- [ ] 访问 http://localhost:8000/health 返回 healthy
- [ ] 访问 http://localhost:8000/api/national-standards/items 返回数据
- [ ] 打开 debug_api_test.html 所有测试通过
- [ ] 前端页面加载成功
- [ ] 可以查看年级分组概览
- [ ] 可以筛选和查看测试项目
- [ ] 可以编辑测试项目

---

**最后更新：** 2026-01-14  
**工具版本：** v1.0.0
