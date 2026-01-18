# 加分显示修复

## 修复日期
2026-01-15

## 问题描述
加分显示为 "--" 而不是 "0"

## 原因分析
在 `SplitScoreManagement.jsx` 中，加分的显示逻辑有问题：

```javascript
// 修复前（错误）
{scoreResults.bonusScore > 0 ? `+${scoreResults.bonusScore}` : scoreResults.bonusScore || '--'}
```

当 `bonusScore` 为 `0` 时：
- `scoreResults.bonusScore > 0` 为 `false`
- 执行 `scoreResults.bonusScore || '--'`
- 因为 `0` 在 JavaScript 中是 falsy 值，所以结果是 `'--'`

## 修复方案
明确判断 `bonusScore === 0` 的情况：

```javascript
// 修复后（正确）
{scoreResults.bonusScore > 0 ? `+${scoreResults.bonusScore}` : (scoreResults.bonusScore === 0 ? '0' : '--')}
```

现在的逻辑：
- 如果 `bonusScore > 0`：显示 `+数字`（如 `+10`）
- 如果 `bonusScore === 0`：显示 `0`
- 如果 `bonusScore` 为 `null` 或 `undefined`：显示 `--`

## 修改文件
- `sports-web/src/components/PhysicalTest/SplitScoreManagement.jsx` (第 476 行)

## 测试验证
修复后，加分显示应该正确：
- 有加分时：显示 `+10`、`+20` 等
- 无加分时：显示 `0`
- 未测试时：显示 `--`

## 总结
✅ 修复了加分显示逻辑
✅ 现在 0 分会正确显示为 "0" 而不是 "--"
✅ 保持了其他情况的正确显示
