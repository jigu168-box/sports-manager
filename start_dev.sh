#!/bin/bash
# ========================================
# 体测系统开发环境启动脚本 (Linux/Mac版本)
# 自动启动前端和后端服务
# ========================================

echo ""
echo "========================================"
echo "  体测系统开发环境启动"
echo "========================================"
echo ""

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

# 检查Python是否安装
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}[错误] 未找到Python3，请先安装Python 3.8+${NC}"
    exit 1
fi

PYTHON_VERSION=$(python3 --version)
echo -e "${GREEN}[✓] $PYTHON_VERSION${NC}"

# 检查Node.js是否安装
if ! command -v node &> /dev/null; then
    echo -e "${RED}[错误] 未找到Node.js，请先安装Node.js 16+${NC}"
    exit 1
fi

NODE_VERSION=$(node --version)
echo -e "${GREEN}[✓] Node.js $NODE_VERSION${NC}"
echo ""

# 检查项目目录
if [ ! -d "sports-api" ]; then
    echo -e "${RED}[错误] 未找到 sports-api 目录${NC}"
    exit 1
fi

if [ ! -d "sports-web" ]; then
    echo -e "${RED}[错误] 未找到 sports-web 目录${NC}"
    exit 1
fi

echo -e "${GREEN}[✓] 项目目录检查通过${NC}"
echo ""

# 检查前端依赖
if [ ! -d "sports-web/node_modules" ]; then
    echo -e "${YELLOW}[提示] 前端依赖未安装，正在安装...${NC}"
    cd sports-web
    npm install
    if [ $? -ne 0 ]; then
        echo -e "${RED}[错误] 前端依赖安装失败${NC}"
        cd ..
        exit 1
    fi
    cd ..
    echo -e "${GREEN}[✓] 前端依赖安装完成${NC}"
    echo ""
fi

# 提示后端依赖
echo -e "${YELLOW}[提示] 确保后端Python依赖已安装${NC}"
echo -e "       如需安装: cd sports-api && pip install -r requirements.txt"
echo ""

# 创建日志目录
mkdir -p logs

# 启动后端服务
echo "========================================"
echo "  启动后端服务 (端口 8000)"
echo "========================================"

cd sports-api
python3 -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload > ../logs/backend.log 2>&1 &
BACKEND_PID=$!
cd ..

echo -e "${GREEN}[✓] 后端服务启动中... (PID: $BACKEND_PID)${NC}"
echo "    访问地址: http://localhost:8000"
echo "    API文档: http://localhost:8000/docs"
echo "    日志文件: logs/backend.log"
echo ""

# 等待后端启动
echo -e "${YELLOW}[提示] 等待后端服务启动 (3秒)...${NC}"
sleep 3

# 启动前端服务
echo "========================================"
echo "  启动前端服务 (端口 5173)"
echo "========================================"

cd sports-web
npm run dev > ../logs/frontend.log 2>&1 &
FRONTEND_PID=$!
cd ..

echo -e "${GREEN}[✓] 前端服务启动中... (PID: $FRONTEND_PID)${NC}"
echo "    访问地址: http://localhost:5173"
echo "    日志文件: logs/frontend.log"
echo ""

# 等待前端启动
echo -e "${YELLOW}[提示] 等待前端服务启动 (5秒)...${NC}"
sleep 5

echo ""
echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}  开发环境启动完成！${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""
echo -e "${CYAN}  前端地址: http://localhost:5173${NC}"
echo -e "${CYAN}  后端地址: http://localhost:8000${NC}"
echo -e "${CYAN}  API文档:  http://localhost:8000/docs${NC}"
echo ""
echo -e "${YELLOW}  后端PID: $BACKEND_PID${NC}"
echo -e "${YELLOW}  前端PID: $FRONTEND_PID${NC}"
echo ""
echo -e "${GREEN}========================================${NC}"
echo ""

# 保存PID到文件
echo $BACKEND_PID > .backend.pid
echo $FRONTEND_PID > .frontend.pid

echo -e "${YELLOW}[提示] 服务正在后台运行${NC}"
echo "       查看后端日志: tail -f logs/backend.log"
echo "       查看前端日志: tail -f logs/frontend.log"
echo "       停止服务: ./stop_dev.sh 或 按 Ctrl+C"
echo ""

# 捕获Ctrl+C信号
trap "echo ''; echo -e '${YELLOW}[提示] 正在停止服务...${NC}'; kill $BACKEND_PID $FRONTEND_PID 2>/dev/null; rm -f .backend.pid .frontend.pid; echo -e '${GREEN}[✓] 服务已停止${NC}'; exit 0" INT

# 等待进程
wait
