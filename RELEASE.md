# Sport Tools v1.0.0

## 发布日期
2026-01-19

## 功能概述
体育教学与体测管理系统，支持学生体质健康测试数据管理、统计分析、学年升级等功能。

## 主要功能

### 学生管理
- 学生信息维护
- 班级分配
- 批量导入导出

### 班级管理
- 班级信息维护
- 学年筛选
- 班级升级

### 体测成绩管理
- 成绩录入与查看
- 国家标准评分
- 统计分析仪表盘

### 学年升级功能 (新)
- 自动升级班级和学生
- 六年级毕业处理
- 自动创建新一年级班级
- 班级编码规则保持（11011→12011）

## 技术栈

### 前端
- Vite + React 18
- Ant Design 5
- @ant-design/charts

### 后端
- FastAPI
- SQLAlchemy
- SQLite (可扩展至PostgreSQL)

## 部署

### Docker部署
```bash
docker-compose up -d
```

### 开发环境
```bash
# 后端
cd sports-api && pip install -r requirements.txt && uvicorn main:app --reload

# 前端
cd sports-web && npm install && npm run dev
```

## 端口
- 前端: 80 (Docker) / 5173 (开发)
- 后端: 8000
- Redis: 6379

## 更新日志

### v1.0.0 (2026-01-19)
- 完成学年管理功能
- 完成学年升级功能
- 优化统计仪表盘
- 修复成绩计算问题
- 添加Docker支持
