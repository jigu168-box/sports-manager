# 体测系统开发环境指南

## 快速启动

### Windows 用户

**方式一：批处理脚本（推荐）**
```bash
# 双击运行或在命令行执行
start_dev.bat
```

**方式二：PowerShell脚本**
```powershell
# 在PowerShell中执行
.\start_dev.ps1
```

### Linux/Mac 用户

```bash
# 给脚本执行权限
chmod +x start_dev.sh stop_dev.sh

# 启动开发环境
./start_dev.sh

# 停止开发环境
./stop_dev.sh
```

## 服务地址

启动成功后，可以访问以下地址：

- **前端应用**: http://localhost:5173
- **后端API**: http://localhost:8000
- **API文档**: http://localhost:8000/docs
- **API调试**: http://localhost:8000/redoc

## 环境要求

### 必需软件

1. **Python 3.8+**
   - 用于运行后端服务
   - 检查: `python --version` 或 `python3 --version`

2. **Node.js 16+**
   - 用于运行前端服务
   - 检查: `node --version`

3. **npm 或 yarn**
   - 用于管理前端依赖
   - 检查: `npm --version`

### 依赖安装

**后端依赖**
```bash
cd sports-api
pip install -r requirements.txt
```

**前端依赖**
```bash
cd sports-web
npm install
```

## 手动启动（高级用户）

如果自动脚本有问题，可以手动启动：

### 启动后端
```bash
cd sports-api
python -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

### 启动前端
```bash
cd sports-web
npm run dev
```

## 常见问题

### 1. 端口被占用

**问题**: `Error: listen EADDRINUSE: address already in use :::8000`

**解决方案**:
- Windows: `netstat -ano | findstr :8000` 然后 `taskkill /PID <PID> /F`
- Linux/Mac: `lsof -ti:8000 | xargs kill -9`

### 2. Python模块未找到

**问题**: `ModuleNotFoundError: No module named 'xxx'`

**解决方案**:
```bash
cd sports-api
pip install -r requirements.txt
```

### 3. 前端依赖问题

**问题**: 前端启动失败或模块未找到

**解决方案**:
```bash
cd sports-web
rm -rf node_modules package-lock.json
npm install
```

### 4. 数据库连接问题

**问题**: 后端启动时数据库连接失败

**解决方案**:
- 检查 `sports_teaching.db` 文件是否存在
- 检查数据库文件权限
- 查看后端日志了解具体错误

## 开发工具推荐

### 代码编辑器
- **VS Code** (推荐)
  - 安装Python扩展
  - 安装ES7+ React/Redux/React-Native snippets
  - 安装Prettier - Code formatter

### 浏览器开发工具
- **Chrome DevTools**
- **React Developer Tools** 扩展
- **Redux DevTools** 扩展

### API测试工具
- **Postman**
- **Insomnia**
- 或直接使用 http://localhost:8000/docs

## 项目结构

```
体测系统/
├── sports-api/          # 后端API服务
│   ├── main.py         # FastAPI应用入口
│   ├── models/         # 数据模型
│   ├── routes/         # API路由
│   └── requirements.txt # Python依赖
├── sports-web/         # 前端React应用
│   ├── src/           # 源代码
│   ├── public/        # 静态资源
│   └── package.json   # Node.js依赖
├── start_dev.bat      # Windows启动脚本
├── start_dev.ps1      # PowerShell启动脚本
├── start_dev.sh       # Linux/Mac启动脚本
└── stop_dev.sh        # Linux/Mac停止脚本
```

## 开发流程

1. **启动开发环境**
   ```bash
   ./start_dev.sh  # 或 start_dev.bat
   ```

2. **访问应用**
   - 打开浏览器访问 http://localhost:5173
   - 使用默认账号登录: admin/admin123

3. **开发调试**
   - 前端代码修改会自动热重载
   - 后端代码修改会自动重启服务
   - 查看浏览器控制台和网络面板

4. **API测试**
   - 访问 http://localhost:8000/docs 查看API文档
   - 使用Postman或其他工具测试API

5. **停止服务**
   ```bash
   ./stop_dev.sh  # 或关闭命令行窗口
   ```

## 日志查看

### Windows
- 后端日志: 查看后端服务窗口
- 前端日志: 查看前端服务窗口

### Linux/Mac
- 后端日志: `tail -f logs/backend.log`
- 前端日志: `tail -f logs/frontend.log`

## 生产部署

开发完成后，参考以下文档进行生产部署：
- `PRODUCTION_DEPLOYMENT.md`
- `docker-compose.production.yml`

## 技术栈

### 后端
- **FastAPI** - Python Web框架
- **SQLAlchemy** - ORM
- **SQLite** - 数据库
- **Uvicorn** - ASGI服务器

### 前端
- **React 19** - UI框架
- **Vite** - 构建工具
- **Ant Design** - UI组件库
- **Redux Toolkit** - 状态管理
- **React Router** - 路由管理

## 支持

如有问题，请查看：
1. 项目文档目录中的相关MD文件
2. 后端API文档: http://localhost:8000/docs
3. 浏览器开发者工具的控制台输出
4. 服务日志文件