# 快速修复：加载测试项目失败

## 🔧 已修复的问题

### 问题1: Vite代理端口错误
**修复：** `sports-web/vite.config.js` 中的代理端口已从8001改为8000

### 问题2: 前端硬编码baseURL
**修复：** 移除了硬编码的baseURL，使用Vite代理

## ✅ 立即执行的步骤

### 1. 重启前端服务（重要！）
```bash
# 在前端终端按 Ctrl+C 停止服务
# 然后重新启动
cd sports-web
npm run dev
```

**注意：** Vite配置修改后必须重启才能生效！

### 2. 确保后端运行在8000端口
```bash
cd sports-api
python main.py
```

应该看到：
```
INFO:     Uvicorn running on http://0.0.0.0:8000
```

### 3. 清除浏览器缓存并刷新
- 按 `Ctrl + Shift + Delete`
- 或直接按 `Ctrl + F5` 强制刷新

### 4. 检查前端运行端口
前端应该运行在：`http://localhost:5173`（不是3000）

## 🎯 验证步骤

### 1. 检查后端API
在浏览器中访问：
```
http://localhost:8000/api/national-standards/items
```

应该看到JSON数据。

### 2. 检查前端代理
在浏览器控制台（F12）的Network标签中：
- 请求URL应该是：`http://localhost:5173/api/national-standards/items`
- 实际请求会被代理到：`http://localhost:8000/api/national-standards/items`

### 3. 测试页面
访问：`http://localhost:5173`
导航到：测试项目 -> 测试项目配置

## 📋 完整的启动流程

### 终端1 - 后端
```bash
cd sports-api
python main.py
```

### 终端2 - 前端
```bash
cd sports-web
npm run dev
```

### 浏览器
```
http://localhost:5173
```

## 🐛 如果还是失败

### 检查1: 端口是否正确
```bash
# 检查8000端口
netstat -ano | findstr :8000

# 检查5173端口
netstat -ano | findstr :5173
```

### 检查2: 查看浏览器控制台
按F12，查看：
- Console标签：JavaScript错误
- Network标签：API请求状态

### 检查3: 查看后端日志
后端终端应该显示API请求：
```
INFO:     127.0.0.1:xxxxx - "GET /api/national-standards/items HTTP/1.1" 200 OK
```

## 💡 常见错误和解决方案

### 错误1: ERR_CONNECTION_REFUSED
**原因：** 后端未运行
**解决：** 启动后端服务

### 错误2: 404 Not Found
**原因：** 路由未注册或路径错误
**解决：** 检查后端路由配置

### 错误3: CORS Error
**原因：** CORS配置问题
**解决：** 使用Vite代理（已配置）

### 错误4: 502 Bad Gateway
**原因：** 代理配置错误
**解决：** 检查vite.config.js中的target端口

## 🎉 成功标志

当一切正常时，你应该看到：

1. **后端终端：**
   ```
   INFO:     Application startup complete.
   INFO:     127.0.0.1:xxxxx - "GET /api/national-standards/items HTTP/1.1" 200 OK
   ```

2. **前端页面：**
   - 显示年级分组概览
   - 显示"总项目数: 148项"
   - 可以选择年级和性别
   - 表格显示测试项目

3. **浏览器控制台：**
   - 无红色错误
   - Network标签显示API请求成功（状态200）

## 📞 仍需帮助？

如果按照以上步骤操作后仍然失败，请提供：

1. 浏览器控制台的完整错误信息（截图）
2. 后端终端的输出
3. 前端终端的输出
4. 访问的URL地址

---

**重要提示：** 修改Vite配置后，必须重启前端服务才能生效！
