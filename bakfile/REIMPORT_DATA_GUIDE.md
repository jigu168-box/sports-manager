# 重新导入数据指南

## 问题：清空数据库重新导入，会正确吗？

### ✅ 现在会正确！

我已经修复了导入脚本 `import_full_scoring_standards.py`：

**修改前**：
```python
version_id INTEGER NOT NULL DEFAULT 1,  # ❌ 错误
```

**修改后**：
```python
version_id INTEGER NOT NULL DEFAULT 2,  # ✅ 正确
```

## 重新导入步骤

### 1. 备份当前数据（可选）

```bash
# 备份数据库
cp sports-api/sports_teaching.db sports-api/sports_teaching.db.backup_$(date +%Y%m%d)
```

### 2. 清空并重新导入评分标准

```bash
# 运行导入脚本
python import_full_scoring_standards.py
```

**预期输出**：
```
导入完成！
共导入 169 条评分标准
version_id: 2
```

### 3. 验证导入结果

```bash
# 验证version_id
python check_current_versions.py
```

**预期结果**：
```
✓ 系统中只有一个版本
  - 评分数据使用: version_id=2
  - 版本表记录: id=2 (2014年修订版)

✓ 版本ID匹配，系统配置正确！
```

### 4. 测试API

```bash
# 测试API返回
python test_api_scoring_table.py
```

**预期结果**：
```
状态码: 200
返回项目数: 5
✓ 找到 scoring_table 字段
```

### 5. 重新导入学生数据

如果需要重新导入学生和体测数据：

```bash
# 使用你的学生数据导入脚本
# 例如：
python import_students.py
```

### 6. 重新计算成绩

```bash
# 使用新的阶梯式算法重新计算所有成绩
python recalculate_all_scores.py
```

## 验证清单

导入完成后，验证以下内容：

- [ ] version_id = 2（不是1）
- [ ] API返回正确的scoring_table
- [ ] 陈一凡1712ml显示100分
- [ ] 王哈图2428ml显示80分
- [ ] 前端显示正确的分数

## 相关脚本

### 导入脚本
- `import_full_scoring_standards.py` - 导入评分标准（已修复）
- `recalculate_all_scores.py` - 重新计算成绩

### 验证脚本
- `check_current_versions.py` - 检查版本配置
- `test_api_scoring_table.py` - 测试API
- `check_chen_yifan.py` - 验证陈一凡数据
- `verify_wang_hatu_frontend.py` - 验证王哈图数据

## 注意事项

### 1. 版本表必须存在

确保 `national_standard_versions` 表中有 id=2 的记录：

```sql
SELECT * FROM national_standard_versions WHERE id=2;
```

如果没有，需要创建：

```sql
INSERT INTO national_standard_versions (
    id, version_name, version_code, is_default, status,
    release_date, effective_date, authority
) VALUES (
    2, '2014年修订版', 'V2014', 1, 'active',
    '2014-07-01', '2014-09-01', '教育部'
);
```

### 2. 数据库路径

确认脚本使用正确的数据库路径：
```python
conn = sqlite3.connect('sports-api/sports_teaching.db')
```

### 3. CSV文件路径

确认CSV文件在正确的位置：
```
国家学生体质健康标准/评分表/*.csv
```

## 常见问题

### Q1: 导入后还是version_id=1怎么办？

**A**: 检查是否使用了旧的脚本。确保使用修复后的 `import_full_scoring_standards.py`。

### Q2: 如何确认使用的是新脚本？

**A**: 查看脚本第20行，应该是：
```python
version_id INTEGER NOT NULL DEFAULT 2,
```

### Q3: 已经导入了version_id=1的数据怎么办？

**A**: 运行更新命令：
```bash
python -c "import sqlite3; conn = sqlite3.connect('sports-api/sports_teaching.db'); cursor = conn.cursor(); cursor.execute('UPDATE national_standard_items SET version_id=2 WHERE version_id=1'); conn.commit(); print('已更新', cursor.rowcount, '条记录')"
```

## 总结

✅ **现在可以安全地重新导入数据**

修复后的导入脚本会：
1. 自动使用 `version_id=2`
2. 与版本表中的记录匹配
3. 与API的默认查询匹配
4. 不需要手动修改数据

---

**修复日期**: 2026-01-16
**状态**: ✅ 已修复，可以重新导入
