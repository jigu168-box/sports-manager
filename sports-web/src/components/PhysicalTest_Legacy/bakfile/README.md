# 备份文件说明

## TestItemConfig.jsx.bak

**备份日期：** 2026-01-16

**备份原因：** 重构国家体质健康标准管理页面，旧组件数据结构不匹配

**原组件问题：**
- 期望的数据结构包含 `weight`、`unit`、`scoring_criteria` 等字段
- 后端实际只返回 `scoring_table` 字段
- 数据结构不匹配导致页面无法正常显示

**新组件位置：**
- `sports-web/src/components/NationalStandards/`

**是否可以删除：**
- 建议保留1-2个月，确认新组件稳定后再删除
- 如需参考旧代码，可以查看此备份

**相关文档：**
- 设计文档：`NATIONAL_STANDARDS_MANAGEMENT_REDESIGN.md`
- 任务清单：`NATIONAL_STANDARDS_MANAGEMENT_TASKS.md`
