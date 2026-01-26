# 团体积分系统完善实施计划

## 项目概述

**目标**：实现运动会管理中的积分规则设置与实际积分计算的完整闭环，支持灵活的积分配置和多维度的积分统计。

**设计决策**：积分规则作为运动会核心规则，放在**运动会管理设置**中配置（而非赛程编排设置）

**预计工期**：3-4天

---

## 实施步骤清单

### 阶段一：配置持久化与同步 (Day 1)

- [ ] **1.1 创建积分配置Schema**
  - 文件：`sports-api/schemas_sports_meet.py`
  - 新增 `TeamScoringConfig` Pydantic模型
  - 包含字段：enabled, pointSystem, individualPoints, relayMultiplier, participationPoints

- [ ] **1.2 更新运动会Schema支持rules字段**
  - 文件：`sports-api/schemas_sports_meet.py`
  - 确保 SportsMeetCreate/Update 包含 rules 字段

- [ ] **1.3 更新运动会API**
  - 文件：`sports-api/routes/v2/sports/sports_meets.py`
  - 确保创建/更新运动会时能保存rules配置

- [ ] **1.4 前端运动会编辑界面增加积分规则Tab**
  - 文件：`sports-web/src/components/SportsMeetV2/MeetManagement/SportsMeetList.jsx`
  - 在Modal中增加Tabs，添加"比赛规则"Tab
  - 实现积分规则配置表单

- [ ] **1.5 赛程编排中改为只读预览**
  - 文件：`sports-web/src/components/SportsMeet/SchedulingConfiguration.jsx`
  - 团体计分规则改为只读显示
  - 添加跳转到运动会设置的入口

---

### 阶段二：积分计算核心改造 (Day 1-2)

- [ ] **2.1 重构排名计算方法**
  - 文件：`sports-api/crud_sports_meet.py`
  - 修改 `ResultCRUD.calculate_rankings()` 方法
  - 从运动会配置读取积分规则，替代硬编码

- [ ] **2.2 实现接力项目倍数**
  - 文件：`sports-api/crud_sports_meet.py`
  - 在积分计算时检查项目类型
  - 如果是 relay 类型，应用 relayMultiplier 倍数

- [ ] **2.3 实现参与分功能**
  - 文件：`sports-api/crud_sports_meet.py`
  - 为所有有效参赛（非DQ）的选手添加基础参与分

- [ ] **2.4 支持项目级别积分覆盖**
  - 文件：`sports-api/crud_sports_meet.py`
  - 检查 `Event.scoring_rules` 是否有自定义积分
  - 项目配置优先于全局配置

---

### 阶段三：前端界面增强 (Day 2-3)

- [ ] **3.1 积分规则预设模板**
  - 文件：运动会编辑组件
  - 提供小学/中学/专业预设模板
  - 支持自定义各名次积分

- [ ] **3.2 项目级积分设置**
  - 文件：项目管理组件
  - 可选择使用全局规则或自定义

- [ ] **3.3 积分预览功能**
  - 在配置界面添加预览效果展示

---

### 阶段四：报表与统计增强 (Day 3)

- [ ] **4.1 团体积分榜增强**
  - 文件：`sports-api/routes/v2/sports/reports.py`
  - 增加积分明细返回

- [ ] **4.2 前端积分榜升级**
  - 文件：`sports-web/src/pages/ReportCenterV2.jsx`
  - 显示积分构成详情

---

### 阶段五：数据迁移与测试 (Day 3-4)

- [ ] **5.1 创建积分重算脚本**
- [ ] **5.2 默认配置兜底**
- [ ] **5.3 端到端测试**

---

## 技术规范

### 配置数据结构

```json
{
  "teamScoring": {
    "enabled": true,
    "pointSystem": "custom",
    "individualPoints": [9, 7, 6, 5, 4, 3, 2, 1],
    "relayMultiplier": 1.5,
    "participationPoints": 1,
    "teamEventMultiplier": 2.0
  }
}
```

### 预设积分模板

| 模板名 | 积分数组 | 适用场景 |
|--------|----------|----------|
| 小学6人制 | [7, 5, 4, 3, 2, 1] | 小学运动会 |
| 标准8人制 | [9, 7, 6, 5, 4, 3, 2, 1] | 中学运动会 |
| 专业10人制 | [10, 8, 6, 5, 4, 3, 2, 1.5, 1, 0.5] | 专业比赛 |

---

## 进度追踪

| 阶段 | 状态 | 开始时间 | 完成时间 | 备注 |
|------|------|----------|----------|------|
| 阶段一：配置持久化 | � 进行中 | 2026-01-24 20:58 | - | - |
| 阶段二：积分计算改造 | 🔲 未开始 | - | - | - |
| 阶段三：前端界面增强 | 🔲 未开始 | - | - | - |
| 阶段四：报表统计增强 | 🔲 未开始 | - | - | - |
| 阶段五：数据迁移测试 | 🔲 未开始 | - | - | - |

---

*创建日期：2026-01-24*
*最后更新：2026-01-24 20:58*
