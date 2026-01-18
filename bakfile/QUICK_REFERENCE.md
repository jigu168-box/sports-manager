# 加权评分系统 - 快速参考

## 当前状态 ✅

- ✅ 后端加权计算已修复
- ✅ 前端加权计算已修复
- ✅ BMI评分逻辑已修复
- ✅ 数据库已更新（816条记录）
- ✅ 前端已重新构建

## 数据库统计

```
总记录数: 816
优秀(≥90分): 302人 (37.0%)
良好(80-89分): 403人 (49.4%)
及格(60-79分): 106人 (13.0%)
不及格(<60分): 5人 (0.6%)
```

## 验证命令

### 查看王哈图详细成绩
```bash
python check_wang_detailed.py
```

### 测试BMI评分逻辑
```bash
python test_bmi_scoring.py
```

### 重新计算所有成绩
```bash
python recalculate_all_scores.py
```

## 前端测试步骤

1. **清除浏览器缓存**
   - Chrome/Edge: `Ctrl+Shift+Delete`
   - 或使用硬刷新: `Ctrl+F5`

2. **访问成绩页面**
   - 查看学生成绩列表
   - 点击查看详细成绩

3. **验证计算结果**
   - 单项得分是否正确
   - 标准分是否使用加权计算
   - BMI评分是否正确

## 关键文件

### 配置文件
- `item_weights_config.py` - 权重配置

### 计算脚本
- `recalculate_all_scores.py` - 后端计算

### 前端代码
- `sports-web/src/utils/scoringCalculator.js` - 前端计算

### 测试工具
- `check_wang_detailed.py` - 详细检查
- `test_bmi_scoring.py` - BMI测试
- `verify_weight_calculation.py` - 权重验证

### 文档
- `WEIGHTED_SCORING_COMPLETE.md` - 完整说明
- `WEIGHT_CALCULATION_FIX.md` - 权重修复详情
- `BMI_SCORING_FIX.md` - BMI修复详情

## 常见问题

### Q: 为什么要使用加权平均？
A: 国家标准规定不同项目有不同权重，例如坐位体前屈在小学1-2年级占30%，而BMI只占15%。

### Q: 缺测项目如何处理？
A: 使用权重归一化，即 `标准分 = 加权和 / 实际权重总和`，这样不会因为缺测而改变其他项目的权重比例。

### Q: BMI间隙值如何评分？
A: 
- BMI在正常范围(14.4~21.4): 100分
- BMI ≤ 14.3: 80分（偏瘦）
- BMI ≥ 24.2: 60分（偏胖）
- BMI在21.4~24.2之间: 60分（接近偏胖）
- BMI在14.3~14.4之间: 80分（接近偏瘦）

### Q: 如何验证计算是否正确？
A: 运行 `python check_wang_detailed.py`，查看详细的计算过程和结果。

## 技术支持

如有问题，请查看详细文档：
- `WEIGHTED_SCORING_COMPLETE.md` - 完整说明
- `WEIGHT_CALCULATION_FIX.md` - 权重计算详情
- `BMI_SCORING_FIX.md` - BMI评分详情

---

**更新日期**: 2026-01-16
