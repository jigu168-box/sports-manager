# 修复 "process is not defined" 错误

## 问题原因
浏览器缓存了旧版本的代码，该版本使用了 `process.env`。

## 解决方案

### 方案1：清除浏览器缓存（推荐）

1. **强制刷新页面**
   - Windows/Linux: `Ctrl + Shift + R` 或 `Ctrl + F5`
   - Mac: `Cmd + Shift + R`

2. **清除浏览器缓存**
   - 按 `Ctrl + Shift + Delete`
   - 选择"缓存的图片和文件"
   - 点击"清除数据"

3. **重新加载页面**
   - 访问 http://localhost:3000
   - 导航到测试项目配置页面

### 方案2：重启前端服务

1. **停止前端服务**
   - 在前端终端按 `Ctrl + C`

2. **清除构建缓存**
   ```bash
   cd sports-web
   rm -rf node_modules/.cache
   # Windows
   rmdir /s /q node_modules\.cache
   ```

3. **重新启动**
   ```bash
   npm start
   ```

### 方案3：使用无痕模式

1. 打开浏览器的无痕/隐私模式
   - Chrome: `Ctrl + Shift + N`
   - Firefox: `Ctrl + Shift + P`
   - Edge: `Ctrl + Shift + N`

2. 访问 http://localhost:3000

### 方案4：完全重建

如果以上方法都不行：

```bash
cd sports-web

# 停止服务
# Ctrl + C

# 清除所有缓存
rm -rf node_modules/.cache
rm -rf build

# Windows
rmdir /s /q node_modules\.cache
rmdir /s /q build

# 重新启动
npm start
```

## 验证修复

打开浏览器控制台（F12），应该看到：
- ✅ 没有 "process is not defined" 错误
- ✅ 可以看到 API 请求
- ✅ 页面正常加载

## 预防措施

为了避免将来出现类似问题，在开发时：

1. **使用环境变量时要检查**
   ```javascript
   // ❌ 错误 - 在某些构建配置中可能失败
   const apiUrl = process.env.REACT_APP_API_URL
   
   // ✅ 正确 - 提供默认值
   const apiUrl = process.env.REACT_APP_API_URL || 'http://localhost:8000'
   
   // ✅ 更好 - 直接使用常量
   const apiUrl = 'http://localhost:8000'
   ```

2. **修改代码后强制刷新**
   - 始终使用 `Ctrl + Shift + R` 而不是普通刷新

3. **定期清理缓存**
   ```bash
   cd sports-web
   rm -rf node_modules/.cache
   ```

## 当前代码状态

当前的 `TestItemConfig.jsx` 已经修复，使用的是：

```javascript
const api = axios.create({
  baseURL: 'http://localhost:8000',  // 直接使用常量，不依赖 process.env
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json'
  }
})
```

这个配置不会引起 "process is not defined" 错误。

## 如果问题仍然存在

请尝试：

1. **检查其他文件**
   ```bash
   # 搜索所有使用 process.env 的文件
   cd sports-web/src
   grep -r "process.env" .
   ```

2. **检查 package.json 的脚本**
   确保启动脚本正确

3. **检查 webpack 配置**
   如果有自定义 webpack 配置，确保正确处理环境变量

4. **使用开发者工具**
   - 打开 Sources 标签
   - 找到 TestItemConfig.jsx
   - 查看实际加载的代码
   - 确认是否是最新版本
