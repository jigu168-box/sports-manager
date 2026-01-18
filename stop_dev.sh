#!/bin/bash
# ========================================
# 体测系统开发环境停止脚本 (Linux/Mac版本)
# 停止前端和后端服务
# ========================================

echo ""
echo "========================================"
echo "  停止体测系统开发环境"
echo "========================================"
echo ""

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# 读取PID文件
if [ -f ".backend.pid" ]; then
    BACKEND_PID=$(cat .backend.pid)
    echo -e "${YELLOW}[提示] 停止后端服务 (PID: $BACKEND_PID)...${NC}"
    kill $BACKEND_PID 2>/dev/null
    if [ $? -eq 0 ]; then
        echo -e "${GREEN}[✓] 后端服务已停止${NC}"
    else
        echo -e "${YELLOW}[提示] 后端服务可能已经停止${NC}"
    fi
    rm -f .backend.pid
else
    echo -e "${YELLOW}[提示] 未找到后端服务PID文件${NC}"
fi

if [ -f ".frontend.pid" ]; then
    FRONTEND_PID=$(cat .frontend.pid)
    echo -e "${YELLOW}[提示] 停止前端服务 (PID: $FRONTEND_PID)...${NC}"
    kill $FRONTEND_PID 2>/dev/null
    if [ $? -eq 0 ]; then
        echo -e "${GREEN}[✓] 前端服务已停止${NC}"
    else
        echo -e "${YELLOW}[提示] 前端服务可能已经停止${NC}"
    fi
    rm -f .frontend.pid
else
    echo -e "${YELLOW}[提示] 未找到前端服务PID文件${NC}"
fi

# 强制杀死可能残留的进程
echo -e "${YELLOW}[提示] 检查残留进程...${NC}"

# 杀死可能的uvicorn进程
pkill -f "uvicorn.*main:app" 2>/dev/null && echo -e "${GREEN}[✓] 清理uvicorn进程${NC}"

# 杀死可能的vite进程
pkill -f "vite" 2>/dev/null && echo -e "${GREEN}[✓] 清理vite进程${NC}"

echo ""
echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}  开发环境已停止${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""