# 评分系统修复部署指南

## 快速部署步骤

### 1. 检查修改
```bash
# 查看修改的文件
git status

# 应该看到以下文件被修改：
# - sports-api/routes/national_standards.py
# - sports-api/models_national_standards.py
# - sports-web/src/utils/scoringCalculator.js
# - sports-web/src/services/scoringService.js
```

### 2. 重启后端服务

#### Windows
```bash
# 停止现有服务（如果正在运行）
# 按 Ctrl+C 停止

# 启动新服务
cd sports-api
python -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

#### Linux/Docker
```bash
# 重启Docker容器
docker-compose restart sports-api

# 或者重新构建
docker-compose up -d --build sports-api
```

### 3. 重新构建前端

```bash
cd sports-web

# 安装依赖（如果需要）
npm install

# 构建生产版本
npm run build

# 或者启动开发服务器测试
npm run dev
```

### 4. 验证修复

#### 4.1 测试API
```bash
# 测试评分标准API
curl "http://localhost:8000/api/national-standards/items?grade=小学五年级&gender=男"

# 检查返回的JSON中是否包含 scoring_table 字段（不是 scoring_criteria）
```

#### 4.2 测试前端计算
1. 打开浏览器，访问系统
2. 清除缓存（Ctrl+Shift+Delete 或 Ctrl+F5）
3. 登录系统
4. 查看王哈图的成绩：
   - 肺活量2428ml应该显示**80分**（不是83-84分）
   - 50米跑11.6秒应该显示**20分**
   - 坐位体前屈14.2cm应该显示**90分**
   - 跳绳131次应该显示**80分**
   - 标准分应该在**67-68分**左右

#### 4.3 运行测试脚本
```bash
# 测试阶梯式评分算法
node test_frontend_scoring.js

# 验证王哈图的成绩
python verify_wang_hatu_frontend.py
```

### 5. 常见问题

#### 问题1：前端还是显示旧的分数
**解决方案**：
- 清除浏览器缓存
- 强制刷新（Ctrl+F5）
- 检查前端是否重新构建

#### 问题2：API返回404或500错误
**解决方案**：
- 检查后端服务是否正常运行
- 查看后端日志
- 确认数据库中有`scoring_table`字段

#### 问题3：某些学生成绩显示为null
**解决方案**：
- 检查该学生的年级和性别是否有对应的评分标准
- 运行`python check_scoring_table.py`查看数据库中的评分表

## 回滚方案

如果出现问题需要回滚：

```bash
# 回滚代码
git checkout HEAD -- sports-api/routes/national_standards.py
git checkout HEAD -- sports-api/models_national_standards.py
git checkout HEAD -- sports-web/src/utils/scoringCalculator.js
git checkout HEAD -- sports-web/src/services/scoringService.js

# 重启服务
# 重新构建前端
```

## 监控指标

部署后需要监控：
1. API响应时间是否正常
2. 前端计算是否有JavaScript错误
3. 用户反馈的成绩是否合理
4. 统计数据是否正确（优秀率、良好率等）

## 联系方式

如有问题，请联系技术支持。

---

**部署日期**: 2026-01-16
**修复版本**: v2.0 - 阶梯式评分
