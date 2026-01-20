---
description: 继续完善学年升级功能
---

# 学年升级功能完善工作流

## 背景

此工作流用于继续完善学年升级（方案一）功能。该功能已完成约80%，需要修复4个小问题。

## 恢复上下文

1. 首先阅读任务清单：
   ```
   查看文件: C:\Users\jigu\.gemini\antigravity\brain\a2834f56-f415-4968-88f7-4a9bf9297105\task.md
   ```

2. 阅读实施计划：
   ```
   查看文件: C:\Users\jigu\.gemini\antigravity\brain\a2834f56-f415-4968-88f7-4a9bf9297105\implementation_plan.md
   ```

3. 查看进度，找到第一个未完成 `[ ]` 的任务项

## 主要任务

### 任务1：修复班级编码唯一性约束
- 文件：`sports-api/models.py` 第119行
- 将 `class_code` 的 unique=True 改为联合唯一约束 `(class_code, academic_year)`

### 任务2：改进学生-班级匹配逻辑
- 文件：`sports-api/services/academic_year_promotion_service.py`
- 在创建班级时记录映射关系，升级学生时使用映射

### 任务3：调整一年级班级命名
- 文件：`sports-api/services/academic_year_promotion_service.py` 第326行
- 确保新一年级班级名称正确

### 任务4：验证打印功能
- 文件：`sports-api/routes/v2/sports/tests.py` (print-data API)
- 确保升级后打印数据正确

## 验证

// turbo
1. 启动后端服务：
   ```
   cd d:\github\20260114\sport-tools\sports-api
   uvicorn main:app --reload
   ```

2. 调用升级分析API测试：
   ```
   curl http://localhost:8000/api/academic-year-promotion/analyze
   ```

## 相关文件

- 数据模型：`d:/github/20260114/sport-tools/sports-api/models.py`
- 升级服务：`d:/github/20260114/sport-tools/sports-api/services/academic_year_promotion_service.py`
- 升级API：`d:/github/20260114/sport-tools/sports-api/routes/v2/academic_year_promotion.py`
- 前端页面：`d:/github/20260114/sport-tools/sports-web/src/pages/SchoolYearManagement.jsx`
