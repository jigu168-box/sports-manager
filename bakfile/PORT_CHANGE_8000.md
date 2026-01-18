# 端口统一修改说明 - 8000端口

## 修改内容

已将前后端统一修改为使用8000端口，便于记忆和管理。

### 后端修改
**文件**: `sports-api/complete_server.py`
- **修改前**: 端口8001
- **修改后**: 端口8000

### 前端修改

#### 1. API配置文件
**文件**: `sports-web/src/services/apiConfig.js`
```javascript
// 修改前
baseURL: 'http://localhost:8002/api'

// 修改后
baseURL: 'http://localhost:8000/api'
```

#### 2. Redux Store
**文件**: `sports-web/src/store/physicalTestSlice.js`
```javascript
// 修改前
const API_BASE_URL = 'http://localhost:8002/api'

// 修改后
const API_BASE_URL = 'http://localhost:8000/api'
```

**文件**: `sports-web/src/store/sportsMeetSlice.js`
```javascript
// 修改前
const API_BASE_URL = 'http://localhost:8002/api/v2'

// 修改后
const API_BASE_URL = 'http://localhost:8000/api/v2'
```

#### 3. Vite代理配置
**文件**: `sports-web/vite.config.js`
```javascript
// 修改前
proxy: {
  '/api': {
    target: 'http://localhost:8002',
    ...
  }
}

// 修改后
proxy: {
  '/api': {
    target: 'http://localhost:8000',
    ...
  }
}
```

## 启动方式

### 方法1：使用启动脚本（推荐）
双击运行 `start_services_8000.bat`

这个脚本会：
1. 在新窗口启动后端服务（端口8000）
2. 在新窗口启动前端服务（端口5173）
3. 自动打开浏览器

### 方法2：手动启动

#### 启动后端（端口8000）
```bash
cd sports-api
python complete_server.py
```

#### 启动前端（端口5173）
```bash
cd sports-web
npm run dev
```

## 服务地址

| 服务 | 地址 | 说明 |
|------|------|------|
| 后端API | http://localhost:8000 | FastAPI后端服务 |
| API文档 | http://localhost:8000/docs | Swagger文档 |
| 前端界面 | http://localhost:5173 | React前端应用 |

## 工作原理

### 前端访问后端
前端通过Vite的代理功能访问后端：

```
浏览器请求: http://localhost:5173/api/auth/login
    ↓
Vite代理转发: http://localhost:8000/api/auth/login
    ↓
后端处理并返回
```

### 优点
1. **避免CORS问题**：前端和后端在开发时使用同一域名
2. **简化配置**：不需要在后端配置CORS
3. **生产环境友好**：生产环境可以使用Nginx反向代理

## 验证修改

### 1. 启动后端
```bash
cd sports-api
python complete_server.py
```

应该看到：
```
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
```

### 2. 启动前端
```bash
cd sports-web
npm run dev
```

应该看到：
```
VITE v5.x.x  ready in xxx ms

➜  Local:   http://localhost:5173/
➜  Network: http://192.168.x.x:5173/
```

### 3. 测试连接
打开浏览器访问 http://localhost:5173，尝试登录。

查看浏览器控制台Network标签：
- 请求URL应该是：`http://localhost:5173/api/auth/login`
- 实际转发到：`http://localhost:8000/api/auth/login`

## 常见问题

### Q: 为什么前端是5173端口？
A: 这是Vite的默认开发服务器端口。前端通过代理访问后端8000端口。

### Q: 如何修改前端端口？
A: 修改 `sports-web/vite.config.js` 中的 `server.port` 配置。

### Q: 后端启动失败，提示端口被占用
A: 检查8000端口是否被其他程序占用：
```bash
netstat -ano | findstr :8000
```
如果有进程占用，结束它：
```bash
taskkill /PID <PID> /F
```

### Q: 前端无法连接后端
A: 检查：
1. 后端是否正常启动（访问 http://localhost:8000/docs）
2. Vite代理配置是否正确
3. 浏览器控制台是否有错误信息

## 回滚方法

如果需要回滚到8002端口：

1. 修改 `sports-api/complete_server.py` 的端口为8002
2. 修改所有前端文件中的8000为8002
3. 修改 `vite.config.js` 的代理target为8002

## 相关文件

### 后端
- `sports-api/complete_server.py` - 主服务器文件

### 前端
- `sports-web/src/services/apiConfig.js` - API配置
- `sports-web/src/store/physicalTestSlice.js` - 体测Redux
- `sports-web/src/store/sportsMeetSlice.js` - 运动会Redux
- `sports-web/vite.config.js` - Vite配置

### 启动脚本
- `start_services_8000.bat` - 一键启动脚本
