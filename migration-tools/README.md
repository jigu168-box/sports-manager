# API V2 迁移工具集

这个工具集帮助你从API V1平滑迁移到V2版本。

## 工具列表

### 1. 服务文件创建工具 (`create-v2-services.js`)
自动创建V2 API服务文件的脚手架工具。

```bash
node create-v2-services.js
```

**功能：**
- 创建基础的V2 API配置文件
- 生成认证服务模板
- 设置axios拦截器和错误处理

### 2. 迁移检查工具 (`migration-checker.js`)
分析代码库中的API使用情况，跟踪迁移进度。

```bash
node migration-checker.js
```

**功能：**
- 扫描前端代码中的V1/V2 API调用
- 检查缺失的V2服务文件
- 识别潜在的迁移问题
- 计算迁移完成度
- 生成详细的迁移报告

### 3. 兼容性测试工具 (`test-v2-compatibility.js`)
自动测试V2 API的各个端点，确保功能正常。

```bash
node test-v2-compatibility.js [API_BASE_URL]
```

**功能：**
- 测试认证功能
- 测试管理员功能
- 测试学术管理功能
- 测试体育管理功能
- 测试错误处理
- 性能测试
- 生成兼容性报告

## 快速开始

1. **安装依赖**
   ```bash
   cd migration-tools
   npm install
   ```

2. **创建V2服务文件**
   ```bash
   npm run create-services
   ```

3. **检查迁移状态**
   ```bash
   npm run check-migration
   ```

4. **测试V2 API兼容性**
   ```bash
   npm run test-compatibility
   ```

5. **运行完整检查**
   ```bash
   npm run full-check
   ```

## 迁移工作流

### 阶段1：准备
1. 运行 `npm run create-services` 创建基础服务文件
2. 根据项目需求修改配置文件

### 阶段2：迁移
1. 逐步将组件从V1 API迁移到V2
2. 定期运行 `npm run check-migration` 跟踪进度

### 阶段3：测试
1. 运行 `npm run test-compatibility` 验证功能
2. 修复发现的问题

### 阶段4：完成
1. 确保迁移进度达到100%
2. 移除V1 API依赖

## 报告文件

工具会生成以下报告文件：

- `migration-report.json` - 迁移状态详细报告
- `v2-compatibility-report.json` - API兼容性测试报告

## 配置选项

### API基础URL
默认使用 `http://localhost:8001/api/v2`，可以通过参数修改：

```bash
node test-v2-compatibility.js http://your-api-server.com/api/v2
```

### 扫描目录
默认扫描 `frontend/src` 目录，可以在代码中修改。

## 故障排除

### 常见问题

1. **"Cannot find module 'axios'"**
   ```bash
   npm install
   ```

2. **"目录不存在: frontend/src"**
   - 确保在项目根目录运行工具
   - 或修改工具中的路径配置

3. **API测试失败**
   - 确保后端服务正在运行
   - 检查API基础URL是否正确
   - 验证认证凭据

### 调试模式

在环境变量中设置 `DEBUG=1` 启用详细日志：

```bash
DEBUG=1 node migration-checker.js
```

## 自定义扩展

### 添加新的API测试
在 `test-v2-compatibility.js` 中添加新的测试方法：

```javascript
async testCustomFeature() {
  console.log('\n🔧 测试自定义功能...');
  
  await this.testApi('自定义功能测试', async () => {
    // 你的测试逻辑
  });
}
```

### 添加新的检查规则
在 `migration-checker.js` 中扩展检查逻辑：

```javascript
checkCustomIssues() {
  // 你的检查逻辑
}
```

## 贡献

欢迎提交问题和改进建议！

## 许可证

MIT License