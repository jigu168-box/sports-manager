# 修复陈一凡成绩显示问题

## 问题描述
陈一凡（一年级男生）的肺活量1712ml应该显示100分（≥1700），但前端显示86分。

## 根本原因
1. **数据库表结构与模型定义不匹配**
   - 数据库表`national_standard_items`只有9个字段
   - 但模型定义中有20+个字段（`item_type`, `unit`, `weight`等）
   - 导致API查询时报错：`no such column: national_standard_items.item_type`

2. **后端服务未重启**
   - 修改了代码但服务还在使用旧的模型定义

## 已完成的修复

### 1. 简化模型定义 ✅
**文件**: `sports-api/models_national_standards.py`

删除了不存在的字段，只保留实际存在的9个字段：
- id
- version_id
- item_code
- item_name
- grade
- gender
- scoring_table
- created_at
- updated_at

### 2. 简化API返回 ✅
**文件**: `sports-api/routes/national_standards.py`

移除了对不存在字段的引用，API现在只返回：
```json
{
  "id": 1,
  "version_id": 2,
  "item_code": "vital_capacity",
  "item_name": "肺活量",
  "grade": "小学一年级",
  "gender": "男",
  "scoring_table": {
    "100": "1700.0",
    "95": "1600.0",
    ...
  },
  "created_at": "2026-01-16T...",
  "updated_at": "2026-01-16T..."
}
```

### 3. 简化前端服务层 ✅
**文件**: `sports-web/src/services/scoringService.js`

移除了对`unit`和`weight`字段的引用。

## 需要执行的步骤

### 步骤1：重启后端服务 ⚠️

#### Windows
```bash
# 方法1：使用批处理脚本
restart_backend.bat

# 方法2：手动重启
# 1. 停止现有服务（Ctrl+C）
# 2. 启动新服务
cd sports-api
python -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

#### Linux/Docker
```bash
# 重启Docker容器
docker-compose restart sports-api

# 查看日志
docker-compose logs -f sports-api
```

### 步骤2：测试API ⚠️

```bash
# 测试API是否正常返回scoring_table
python test_api_scoring_table.py
```

**预期输出**：
```
=== 测试API返回格式 ===
状态码: 200

✓ 找到 scoring_table 字段
类型: <class 'dict'>

评分表（前5个档位）:
  100分: 1700.0
  95分: 1600.0
  90分: 1500.0
  85分: 1400.0
  80分: 1300.0

=== 测试陈一凡（1712ml）===
应该得分: 100分 (≥1700.0)
```

### 步骤3：重新构建前端 ⚠️

```bash
cd sports-web

# 清理旧的构建
rm -rf dist node_modules/.vite

# 重新构建
npm run build

# 或启动开发服务器测试
npm run dev
```

### 步骤4：清除浏览器缓存 ⚠️

1. 打开浏览器开发者工具（F12）
2. 右键点击刷新按钮
3. 选择"清空缓存并硬性重新加载"
4. 或者按 Ctrl+Shift+Delete 清除缓存

### 步骤5：验证修复 ⚠️

1. 登录系统
2. 查看陈一凡的成绩
3. 验证肺活量1712ml显示为**100分**（不是86分）

## 验证脚本

### 验证数据库
```bash
python check_chen_yifan.py
```

### 验证前端算法
```bash
node test_chen_yifan_frontend.js
```

### 验证API
```bash
python test_api_scoring_table.py
```

## 常见问题

### Q1: API还是返回500错误
**A**: 后端服务没有重启，或者有Python缓存文件。
```bash
# 删除缓存
find sports-api -name "*.pyc" -delete
find sports-api -name "__pycache__" -type d -exec rm -rf {} +

# 重启服务
```

### Q2: 前端还是显示86分
**A**: 
1. 检查API是否正常（运行test_api_scoring_table.py）
2. 清除浏览器缓存
3. 重新构建前端
4. 检查浏览器控制台是否有JavaScript错误

### Q3: 其他学生成绩也不对
**A**: 这是正常的，因为我们修复了评分算法。所有学生的成绩都会按照新的阶梯式算法重新计算。

## 技术细节

### 为什么会出现这个问题？

1. **数据库表是简化版**：只有基本字段
2. **模型定义是完整版**：包含很多扩展字段
3. **SQLAlchemy自动生成SQL**：尝试查询所有模型字段
4. **结果**：查询不存在的字段导致SQL错误

### 解决方案

将模型定义简化为只包含实际存在的字段，确保模型与数据库表结构完全匹配。

## 相关文件

### 修改的文件
- `sports-api/models_national_standards.py` - 简化模型定义
- `sports-api/routes/national_standards.py` - 简化API返回
- `sports-web/src/services/scoringService.js` - 简化前端服务

### 测试文件
- `check_chen_yifan.py` - 检查陈一凡数据
- `test_chen_yifan_frontend.js` - 测试前端算法
- `test_api_scoring_table.py` - 测试API

### 脚本
- `restart_backend.bat` - Windows重启脚本

---

**创建时间**: 2026-01-16
**问题**: 陈一凡肺活量1712ml显示86分，应该是100分
**状态**: 代码已修复，等待重启服务验证
