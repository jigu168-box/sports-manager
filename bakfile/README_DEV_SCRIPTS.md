# 开发环境启动脚本说明

## 脚本文件

| 文件名 | 平台 | 用途 |
|--------|------|------|
| `start_dev.bat` | Windows | 启动开发环境（批处理版本） |
| `start_dev.ps1` | Windows | 启动开发环境（PowerShell版本） |
| `start_dev.sh` | Linux/Mac | 启动开发环境 |
| `stop_dev.sh` | Linux/Mac | 停止开发环境 |
| `stop_dev.bat` | Windows | 停止开发环境 |
| `check_env.bat` | Windows | 检查开发环境 |

## 使用方法

### Windows 用户

1. **环境检查**（推荐先运行）
   ```cmd
   check_env.bat
   ```

2. **启动开发环境**
   ```cmd
   # 方式一：双击运行 start_dev.bat
   # 方式二：命令行运行
   start_dev.bat
   ```

3. **停止开发环境**
   ```cmd
   stop_dev.bat
   ```

### Linux/Mac 用户

1. **给脚本执行权限**
   ```bash
   chmod +x start_dev.sh stop_dev.sh
   ```

2. **启动开发环境**
   ```bash
   ./start_dev.sh
   ```

3. **停止开发环境**
   ```bash
   ./stop_dev.sh
   # 或者按 Ctrl+C
   ```

## 脚本功能

### 自动检查
- ✅ Python 3.8+ 安装检查
- ✅ Node.js 16+ 安装检查
- ✅ 项目目录结构检查
- ✅ 前端依赖自动安装

### 自动启动
- 🚀 后端服务 (FastAPI + Uvicorn)
- 🚀 前端服务 (React + Vite)
- 🌐 自动打开浏览器

### 端口配置
- 后端: `http://localhost:8000`
- 前端: `http://localhost:5173`
- API文档: `http://localhost:8000/docs`

## 环境要求

### 必需软件
- **Python 3.8+** (后端)
- **Node.js 16+** (前端)
- **npm** (包管理器)

### 依赖安装

**后端依赖**（需要手动安装）
```bash
cd sports-api
pip install -r requirements.txt
```

**前端依赖**（脚本会自动安装）
```bash
cd sports-web
npm install
```

## 故障排除

### 常见问题

1. **端口被占用**
   - 脚本会自动检测并提示
   - 手动释放端口或使用其他端口

2. **Python/Node.js 未找到**
   - 确保已安装并添加到 PATH 环境变量
   - 重启命令行窗口

3. **权限问题**
   - Windows: 以管理员身份运行
   - Linux/Mac: 使用 `chmod +x` 给脚本执行权限

4. **依赖安装失败**
   - 检查网络连接
   - 尝试使用国内镜像源

### 日志查看

**Windows**
- 后端和前端会在独立的命令行窗口中运行
- 直接查看对应窗口的输出

**Linux/Mac**
- 日志保存在 `logs/` 目录下
- 后端日志: `tail -f logs/backend.log`
- 前端日志: `tail -f logs/frontend.log`

## 开发工作流

1. **首次使用**
   ```bash
   # 1. 检查环境
   check_env.bat  # Windows
   
   # 2. 安装后端依赖
   cd sports-api
   pip install -r requirements.txt
   cd ..
   
   # 3. 启动开发环境
   start_dev.bat  # Windows
   ./start_dev.sh # Linux/Mac
   ```

2. **日常开发**
   ```bash
   # 启动
   start_dev.bat  # Windows
   ./start_dev.sh # Linux/Mac
   
   # 开发...
   
   # 停止
   stop_dev.bat   # Windows
   ./stop_dev.sh  # Linux/Mac
   ```

## 高级配置

### 自定义端口

如需修改端口，编辑对应脚本文件中的端口配置：

```bash
# 后端端口
--port 8000

# 前端端口在 sports-web/vite.config.js 中配置
```

### 环境变量

可以通过环境变量自定义配置：

```bash
# 设置后端端口
export BACKEND_PORT=8001

# 设置前端端口
export FRONTEND_PORT=3000
```

## 生产部署

开发完成后，使用以下命令构建生产版本：

```bash
# 构建前端
cd sports-web
npm run build

# 后端生产配置
cd sports-api
# 参考 PRODUCTION_DEPLOYMENT.md
```

## 技术支持

如遇问题，请查看：
1. `DEV_ENVIRONMENT_GUIDE.md` - 详细开发指南
2. `TROUBLESHOOTING.md` - 故障排除指南
3. 项目根目录下的其他文档文件