# 数据库路径问题修复说明

## 问题描述

项目中存在两个 `sports_teaching.db` 数据库文件：
- **根目录**: `./sports_teaching.db` （旧的、不应该存在）
- **后端目录**: `./sports-api/sports_teaching.db` （正确的位置）

这导致在排查问题时容易选错数据库，造成数据不一致。

## 问题根源

### 1. config.py 中的默认路径
```python
# 旧代码（错误）
if not os.getenv("DATABASE_URL"):
    self.database_url = "sqlite:///./sports_teaching.db"  # 相对路径，会在根目录创建
```

当从根目录运行应用时，SQLite 会在根目录创建数据库。

### 2. .env 文件没有设置 DATABASE_URL
```
# 旧的 .env
ENVIRONMENT=development
DEBUG=true
SECRET_KEY=dev-secret-key-change-in-production
# 缺少 DATABASE_URL 配置
```

## 解决方案

### 1. 更新 .env 文件
```
ENVIRONMENT=development
DEBUG=true
SECRET_KEY=dev-secret-key-change-in-production
DATABASE_URL=sqlite:///./sports-api/sports_teaching.db
```

### 2. 修改 config.py 中的默认路径
```python
if not os.getenv("DATABASE_URL"):
    # 使用绝对路径，确保数据库在sports-api目录下
    import pathlib
    db_path = pathlib.Path(__file__).parent / "sports_teaching.db"
    self.database_url = f"sqlite:///{db_path}"
```

这样即使没有设置环境变量，也会使用正确的路径。

### 3. 修复其他硬编码路径
- `routes/v2/admin/system.py` 中的备份功能已更新，使用 config 中的数据库路径

### 4. 清理旧数据库
运行清理脚本删除根目录的旧数据库：
```bash
python cleanup_root_database.py
```

## 验证修复

### 检查数据库位置
```bash
# 应该只有后端目录下的数据库
ls -la sports-api/sports_teaching.db
ls -la sports_teaching.db  # 应该不存在
```

### 检查配置
```bash
# 查看 .env 文件
cat .env | grep DATABASE_URL

# 应该输出：
# DATABASE_URL=sqlite:///./sports-api/sports_teaching.db
```

## 最佳实践

1. **始终在 .env 中明确设置 DATABASE_URL**
   - 避免依赖默认值
   - 便于不同环境配置

2. **使用绝对路径或相对于配置文件的路径**
   - 避免相对于工作目录的路径
   - 确保无论从哪里运行都能找到数据库

3. **定期检查数据库位置**
   - 确保只有一个活跃的数据库
   - 避免数据分散在多个位置

## 相关文件修改

- ✅ `.env` - 添加 DATABASE_URL 配置
- ✅ `sports-api/config.py` - 修改默认数据库路径为绝对路径
- ✅ `sports-api/routes/v2/admin/system.py` - 修复备份功能的数据库路径
- ✅ `cleanup_root_database.py` - 新增清理脚本

## 后续维护

如果发现其他地方硬编码了数据库路径，应该：
1. 使用 `settings.database_url` 从配置中获取
2. 或使用 `Path(__file__).parent / "sports_teaching.db"` 的相对路径方式
3. 避免使用 `"./sports_teaching.db"` 这样的相对路径
