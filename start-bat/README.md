# 启动脚本集合 (Start-Bat Scripts)

这个文件夹包含了经过测试和修复的可用启动脚本，专门为Windows 11系统优化。

## 📁 文件说明

### 主要脚本
- **`main_menu.bat`** - 主菜单，推荐使用的入口点
- **`start_frontend_basic.bat`** - 前端服务启动脚本（完整版）
- **`start_frontend_fast.bat`** - 前端服务启动脚本（快速版）
- **`start_frontend_simple.bat`** - 前端服务启动脚本（简单版）
- **`start_backend_basic.bat`** - 后端服务启动脚本（完整版）
- **`start_backend_fast.bat`** - 后端服务启动脚本（快速版）
- **`start_backend_simple.bat`** - 后端服务启动脚本（简单版）

### 工具脚本
- **`quick_fix.bat`** - 快速修复前端问题
- **`check_status.bat`** - 系统状态检查
- **`stop_all.bat`** - 停止所有服务

### 文档
- **`README.md`** - 本说明文件

## 🚀 快速开始

### 方法一：使用主菜单（推荐）
```bash
# 双击运行或在命令行执行
main_menu.bat
```

### 方法二：直接启动服务
```bash
# 启动前端服务
start_frontend_basic.bat

# 启动后端服务  
start_backend_basic.bat
```

## 📋 功能特点

### ✅ 已修复的问题
- 编码问题（无乱码）
- 端口占用自动释放
- 依赖检查和自动安装
- 环境验证
- 错误处理和用户友好提示

### ✅ 支持的功能
- 前端服务启动 (Vite + React)
- 后端服务启动 (FastAPI + Python)
- 系统状态检查
- 快速问题修复
- 服务停止和清理

## 🛠️ 系统要求

### 必需软件
- **Node.js 18+** - 前端开发环境
- **Python 3.8+** - 后端开发环境
- **npm** - 包管理器（随Node.js安装）

### 验证安装
```bash
node --version    # 应显示 v18.x.x 或更高
npm --version     # 应显示版本号
python --version  # 应显示 3.8.x 或更高
```

## 📖 使用说明

### 主菜单选项
```
[1] Start Frontend Service (Basic)   - 前端完整启动
[2] Start Frontend Service (Fast)    - 前端快速启动
[3] Start Frontend Service (Simple)  - 前端简单启动
[4] Start Backend Service (Basic)    - 后端完整启动
[5] Start Backend Service (Fast)     - 后端快速启动
[6] Start Backend Service (Simple)   - 后端简单启动
[7] Start Both Services              - 同时启动前后端
[8] Check System Status              - 检查系统状态
[9] Quick Fix Frontend               - 快速修复前端问题
[A] Stop All Services                - 停止所有服务
[H] Help and Instructions            - 帮助说明
[0] Exit                             - 退出
```

### 服务地址
- **前端**: http://localhost:5173
- **后端**: http://localhost:8001

## 🔧 故障排除

### 常见问题及解决方案

#### 1. 前端启动失败
```bash
# 解决方案：使用简单版本
选择菜单选项 [3] Start Frontend Service (Simple)
# 或运行快速修复
选择菜单选项 [9] Quick Fix Frontend
```

#### 2. 后端启动失败
```bash
# 解决方案：使用简单版本
选择菜单选项 [6] Start Backend Service (Simple)
# 或检查Python环境
python --version  # 确保Python 3.8+
```

#### 2. 端口被占用
```bash
# 解决方案：停止所有服务
stop_all.bat
# 或使用主菜单选项6
```

#### 3. 依赖问题
```bash
# 解决方案：快速修复会自动重装依赖
quick_fix.bat
```

#### 4. 环境检查
```bash
# 解决方案：检查系统状态
check_status.bat
# 或使用主菜单选项4
```

### 错误代码说明
- **错误1**: Node.js未安装 → 安装Node.js 18+
- **错误2**: Python未安装 → 安装Python 3.8+
- **错误3**: 项目目录不存在 → 确保在正确目录运行
- **错误4**: 依赖安装失败 → 检查网络连接，运行快速修复

## 📁 目录结构

```
start-bat/
├── main_menu.bat              # 主菜单
├── start_frontend_basic.bat   # 前端启动
├── start_backend_basic.bat    # 后端启动
├── quick_fix.bat              # 快速修复
├── check_status.bat           # 状态检查
├── stop_all.bat               # 停止服务
└── README.md                  # 说明文档
```

## 🔄 工作流程

### 首次使用
1. 运行 `main_menu.bat`
2. 选择 `[4] Check System Status` 检查环境
3. 如有问题，选择 `[5] Quick Fix Frontend`
4. 选择 `[1] Start Frontend Service` 启动前端

### 日常使用
1. 运行 `main_menu.bat`
2. 选择需要的服务启动选项
3. 完成后选择 `[6] Stop All Services` 清理

### 遇到问题
1. 选择 `[6] Stop All Services` 停止所有服务
2. 选择 `[5] Quick Fix Frontend` 修复问题
3. 重新启动需要的服务

## ⚠️ 注意事项

1. **运行位置**: 脚本设计为在 `start-bat` 目录中运行
2. **管理员权限**: 某些操作可能需要管理员权限
3. **防火墙**: 首次运行可能需要允许防火墙访问
4. **端口占用**: 确保5173和8001端口未被其他程序占用

## 🆘 获取帮助

如果遇到问题：
1. 运行主菜单选择 `[7] Help and Instructions`
2. 检查系统状态 `[4] Check System Status`
3. 尝试快速修复 `[5] Quick Fix Frontend`
4. 查看本README文件

## 📝 更新日志

### v1.0 (当前版本)
- ✅ 修复编码问题
- ✅ 添加环境检查
- ✅ 自动端口释放
- ✅ 依赖自动安装
- ✅ 用户友好界面
- ✅ 完整错误处理

---

**推荐使用 `main_menu.bat` 作为主要入口点，它提供了最完整和用户友好的体验。**