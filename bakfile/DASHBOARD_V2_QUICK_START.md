# 体测数据驾驶舱V2 - 快速启动指南

## 🚀 立即开始

### 步骤1：安装依赖（可选）

```bash
cd sports-web
npm install jspdf --save
```

> 💡 如果不安装jsPDF，PDF导出功能会自动使用浏览器打印作为备用方案

### 步骤2：配置路由

有两种方式：

#### 方式A：添加新路由（推荐，保留原页面）

编辑 `sports-web/src/App.jsx`，添加新路由：

```jsx
import DashboardV2 from './components/PhysicalTestV2/Dashboard/DashboardV2'

// 在路由配置中添加
<Route path="/physical-test-v2" element={<DashboardV2 />} />
```

访问地址：`http://localhost:5173/physical-test-v2`

#### 方式B：替换原路由（直接替换）

编辑 `sports-web/src/App.jsx`，替换原有路由：

```jsx
import DashboardV2 from './components/PhysicalTestV2/Dashboard/DashboardV2'

// 替换原有的 /physical-test 路由
<Route path="/physical-test" element={<DashboardV2 />} />
```

访问地址：`http://localhost:5173/physical-test`

### 步骤3：启动服务

```bash
# 确保后端服务运行在8000端口
cd sports-api
python main.py

# 启动前端服务
cd sports-web
npm run dev
```

### 步骤4：访问页面

打开浏览器访问：
- 新路由：http://localhost:5173/physical-test-v2
- 或替换后：http://localhost:5173/physical-test

## 🎨 页面功能

### 1. 关键指标卡片
- 6个渐变色卡片，展示核心数据
- 数字滚动动画效果
- 悬停时卡片上浮

### 2. 图表分析
- **成绩分布雷达图**：直观展示各分数段分布
- **年级趋势图**：查看各年级平均分趋势
- **项目分析图**：了解各项目达标情况
- **性别对比图**：对比男女生成绩差异

### 3. 详细数据表
- 年级详细统计数据
- 点击列头可排序
- 前三名显示奖牌

### 4. 筛选和导出
- 顶部筛选栏：按年级筛选
- 刷新按钮：重新加载数据
- 导出PDF：生成完整报告

## 📱 使用技巧

### 筛选数据
1. 点击顶部"选择年级"下拉框
2. 选择要查看的年级
3. 数据自动更新

### 导出PDF报告
1. 点击右上角"导出PDF"按钮
2. 等待生成（约2-3秒）
3. 自动下载PDF文件

### 查看详细数据
1. 滚动到页面底部
2. 查看年级详细数据表
3. 点击列头可以排序

## 🎯 快速测试

### 测试数据是否正常
1. 打开浏览器开发者工具（F12）
2. 切换到Network标签
3. 刷新页面
4. 查看是否有以下请求：
   - `/api/sports/tests/statistics` - 应返回200
   - `/api/sports/tests/statistics/table` - 应返回200

### 测试图表显示
1. 检查4个图表是否都正常显示
2. 如果显示"暂无数据"，检查接口返回的数据格式
3. 查看浏览器控制台是否有错误

### 测试PDF导出
1. 点击"导出PDF"按钮
2. 如果提示"jsPDF未安装"，会自动打开打印窗口
3. 在打印窗口选择"另存为PDF"

## 🐛 常见问题

### Q1: 页面显示空白
**A**: 检查路由配置是否正确，确认组件路径正确

### Q2: 图表不显示
**A**: 
1. 检查 `@ant-design/plots` 是否已安装
2. 查看浏览器控制台错误信息
3. 确认接口返回的数据格式正确

### Q3: PDF导出没反应
**A**:
1. 检查浏览器是否允许弹出窗口
2. 如果jsPDF未安装，会使用浏览器打印
3. 查看浏览器控制台是否有错误

### Q4: 数据不更新
**A**:
1. 点击"刷新"按钮
2. 检查后端服务是否正常运行
3. 清除浏览器缓存后重试

### Q5: 样式显示异常
**A**:
1. 确认CSS Modules文件名为 `.module.css`
2. 重启开发服务器
3. 清除浏览器缓存

## 📊 数据说明

### 当前数据概况
- 学生总数：827人
- 已测试：817人
- 平均分：87.4分
- 优秀率：37.3%
- 良好率：51.3%

### 年级分布
- 一年级：148人
- 二年级：147人
- 三年级：138人
- 四年级：138人
- 五年级：138人
- 六年级：118人

## 🎨 自定义配置

### 修改卡片颜色
编辑 `KeyMetricsPanel/index.jsx`，修改 `metrics` 数组中的 `gradient` 属性

### 修改图表样式
编辑各个图表组件，修改 `config` 对象中的配置项

### 修改PDF标题
编辑 `utils/pdfExporter.js`，修改 `addTitlePage` 函数

## 📞 需要帮助？

如果遇到问题：
1. 查看浏览器控制台错误信息
2. 检查 `DASHBOARD_V2_IMPLEMENTATION_COMPLETE.md` 文档
3. 查看各组件的注释说明

## 🎉 开始使用

现在你可以：
1. 启动服务
2. 访问页面
3. 查看华丽的数据驾驶舱
4. 导出PDF报告

祝使用愉快！📊✨
