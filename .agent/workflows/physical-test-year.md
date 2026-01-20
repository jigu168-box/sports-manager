---
description: 继续处理体测系统的学年筛选问题
---

# 体测系统学年问题修复工作流

## 背景

学年升级功能已基本完成，但统计仪表盘仍有一个问题：旧学年总人数显示不正确。

## 恢复上下文

1. 阅读之前的工作总结：
   ```
   查看文件: C:\Users\jigu\.gemini\antigravity\brain\a2834f56-f415-4968-88f7-4a9bf9297105\walkthrough.md
   ```

2. 查看任务清单：
   ```
   查看文件: C:\Users\jigu\.gemini\antigravity\brain\a2834f56-f415-4968-88f7-4a9bf9297105\task.md
   ```

## 当前问题

**统计仪表盘旧学年总人数错误**
- 新学年 (2026-2027): 672总人数, 0已测 ✅
- 旧学年 (2025-2026): 672总人数 (应为816), 816已测 ❌

**可能原因**:
- `crud.py` 中 `get_overview_statistics` 的 `total_students` 查询未正确使用 `academic_year`
- 前端缓存问题

## 调试步骤

// turbo
1. 调用API测试：
   ```
   curl "http://localhost:8000/api/sports/tests/statistics/overview?academic_year=2025-2026"
   ```

2. 检查返回的 `totalStudents` 值

3. 如果后端返回正确，检查前端缓存问题

## 相关代码位置

- 后端CRUD: `sports-api/crud.py` 第793-875行 (`get_overview_statistics`)
- 后端API: `sports-api/routes/v2/sports/tests.py` 第1547行 
- 前端组件: `sports-web/src/components/PhysicalTest/StatisticsDashboard.jsx`
