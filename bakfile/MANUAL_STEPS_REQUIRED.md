# 需要手动完成的步骤

## 当前状态
✅ 代码已全部修复完成
✅ 数据库中有正确的评分数据
⚠️ 后端服务需要手动重启

## 问题
后端服务的自动重载(--reload)没有正确加载修改后的代码，version_id仍然默认为2，但数据库中的数据是version_id=1。

## 解决方案

### 方法1：手动重启后端服务（推荐）

1. **停止现有服务**
   - 如果有uvicorn进程在运行，按 Ctrl+C 停止
   - 或者在任务管理器中结束python.exe进程

2. **启动新服务**
   ```bash
   cd sports-api
   python -m uvicorn main:app --host 0.0.0.0 --port 8000
   ```

3. **测试API**
   ```bash
   # 在另一个终端窗口
   cd ..
   python test_api_scoring_table.py
   ```

   **预期输出**：
   ```
   状态码: 200
   返回项目数: 5
   
   ✓ 找到 scoring_table 字段
   评分表（前5个档位）:
     100分: 1700.0
     95分: 1600.0
     90分: 1500.0
     85分: 1400.0
     80分: 1300.0
   
   === 测试陈一凡（1712ml）===
   应该得分: 100分 (≥1700.0)
   ```

### 方法2：使用8001端口

如果8000端口有问题，可以使用8001端口：

```bash
cd sports-api
python -m uvicorn main:app --host 0.0.0.0 --port 8001
```

然后修改前端API配置指向8001端口。

### 方法3：修改数据库version_id

将数据库中的version_id从1改为2：

```bash
python -c "import sqlite3; conn = sqlite3.connect('sports-api/sports_teaching.db'); cursor = conn.cursor(); cursor.execute('UPDATE national_standard_items SET version_id=2 WHERE version_id=1'); conn.commit(); print('已更新', cursor.rowcount, '条记录')"
```

然后重启服务。

## 验证步骤

### 1. 验证API
```bash
python test_api_scoring_table.py
```

应该看到：
- 状态码: 200
- 返回项目数: 5（或更多）
- 找到肺活量项目
- 陈一凡1712ml应该得100分

### 2. 验证前端
1. 重新构建前端：
   ```bash
   cd sports-web
   npm run build
   ```

2. 清除浏览器缓存（Ctrl+Shift+Delete）

3. 登录系统，查看陈一凡的成绩
   - 肺活量1712ml应该显示**100分**

### 3. 验证其他学生
查看王哈图的成绩：
- 肺活量2428ml应该显示**80分**（不是83-84分）

## 已完成的修复

### 后端修复
1. ✅ 简化了`models_national_standards.py`模型定义
2. ✅ 简化了`routes/national_standards.py`API返回
3. ✅ 移除了对不存在字段的引用
4. ✅ 修改了默认version_id为1
5. ✅ 移除了sort_order排序

### 前端修复
1. ✅ 实现了阶梯式评分算法`getScoreFromTable()`
2. ✅ 删除了线性插值算法
3. ✅ 修改了`calculateItemScore()`使用新算法
4. ✅ 修改了`calculateBonusScore()`使用scoring_table
5. ✅ 简化了`scoringService.js`数据处理

## 测试脚本

- `test_api_scoring_table.py` - 测试API返回
- `check_chen_yifan.py` - 检查陈一凡数据
- `test_chen_yifan_frontend.js` - 测试前端算法
- `verify_wang_hatu_frontend.py` - 验证王哈图成绩

## 文档

- `FIX_CHEN_YIFAN_ISSUE.md` - 详细修复文档
- `FRONTEND_SCORING_FIX_COMPLETE.md` - 前端修复总结
- `DEPLOY_SCORING_FIX.md` - 部署指南

## 如果还有问题

1. 检查Python缓存：
   ```bash
   find sports-api -name "*.pyc" -delete
   find sports-api -name "__pycache__" -type d -exec rm -rf {} +
   ```

2. 检查数据库：
   ```bash
   python check_chen_yifan.py
   ```

3. 查看服务器日志，确认version_id

---

**创建时间**: 2026-01-16
**状态**: 代码已修复，等待手动重启服务
