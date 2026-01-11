-- 数据库初始化脚本
-- 创建扩展
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pg_stat_statements";

-- 创建数据库用户权限
GRANT ALL PRIVILEGES ON DATABASE sports_db TO sports_user;

-- 设置时区
SET timezone = 'Asia/Shanghai';

-- 创建索引优化查询性能
-- 这些索引将在应用启动时由SQLAlchemy自动创建，这里仅作为参考

-- 用户表索引
-- CREATE INDEX IF NOT EXISTS idx_users_username ON users(username);
-- CREATE INDEX IF NOT EXISTS idx_users_email ON users(email);
-- CREATE INDEX IF NOT EXISTS idx_users_role ON users(role);
-- CREATE INDEX IF NOT EXISTS idx_users_is_active ON users(is_active);

-- 学生表索引
-- CREATE INDEX IF NOT EXISTS idx_students_student_id ON students(student_id);
-- CREATE INDEX IF NOT EXISTS idx_students_class_id ON students(class_id);
-- CREATE INDEX IF NOT EXISTS idx_students_name ON students(name);

-- 班级表索引
-- CREATE INDEX IF NOT EXISTS idx_classes_name ON classes(name);
-- CREATE INDEX IF NOT EXISTS idx_classes_grade ON classes(grade);

-- 创建数据库统计视图
CREATE OR REPLACE VIEW db_stats AS
SELECT 
    schemaname,
    tablename,
    attname,
    n_distinct,
    correlation
FROM pg_stats 
WHERE schemaname = 'public';

-- 设置数据库参数优化
ALTER SYSTEM SET shared_preload_libraries = 'pg_stat_statements';
ALTER SYSTEM SET log_statement = 'all';
ALTER SYSTEM SET log_duration = on;
ALTER SYSTEM SET log_min_duration_statement = 1000; -- 记录超过1秒的查询