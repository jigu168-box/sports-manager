#!/usr/bin/env python3
"""
为学生表添加独立的教育ID字段
"""

import sys
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from sqlalchemy import text
from database import engine, SessionLocal
from models import Student
import logging

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def add_education_id_field():
    """为学生表添加教育ID字段"""
    try:
        with engine.connect() as conn:
            # 检查字段是否已存在
            result = conn.execute(text("""
                SELECT COUNT(*) as count 
                FROM pragma_table_info('students') 
                WHERE name = 'education_id'
            """))
            
            if result.fetchone()[0] > 0:
                logger.info("✅ education_id 字段已存在，跳过添加")
                return True
            
            # 添加教育ID字段
            conn.execute(text("""
                ALTER TABLE students 
                ADD COLUMN education_id VARCHAR(50)
            """))
            
            logger.info("✅ 成功添加 education_id 字段")
            
            # 添加索引
            conn.execute(text("""
                CREATE INDEX IF NOT EXISTS idx_students_education_id 
                ON students(education_id)
            """))
            
            logger.info("✅ 成功添加索引")
            
            conn.commit()
            return True
            
    except Exception as e:
        logger.error(f"❌ 添加 education_id 字段失败: {e}")
        return False

def check_current_schema():
    """检查当前学生表结构"""
    try:
        with engine.connect() as conn:
            result = conn.execute(text("PRAGMA table_info(students)"))
            columns = result.fetchall()
            
            logger.info("📊 当前学生表结构:")
            for col in columns:
                logger.info(f"  - {col[1]} ({col[2]}) {'NOT NULL' if col[3] else 'NULL'} {'PRIMARY KEY' if col[5] else ''}")
            
            return True
            
    except Exception as e:
        logger.error(f"❌ 检查表结构失败: {e}")
        return False

def verify_field_addition():
    """验证字段添加结果"""
    try:
        with engine.connect() as conn:
            # 检查字段是否存在
            result = conn.execute(text("""
                SELECT COUNT(*) as count 
                FROM pragma_table_info('students') 
                WHERE name = 'education_id'
            """))
            
            if result.fetchone()[0] > 0:
                logger.info("✅ education_id 字段验证成功")
                return True
            else:
                logger.error("❌ education_id 字段不存在")
                return False
                
    except Exception as e:
        logger.error(f"❌ 验证失败: {e}")
        return False

def main():
    """主函数"""
    logger.info("🚀 开始添加教育ID字段...")
    
    # 1. 检查当前表结构
    logger.info("📋 检查当前表结构...")
    check_current_schema()
    
    # 2. 添加教育ID字段
    if not add_education_id_field():
        logger.error("❌ 添加字段失败")
        return False
    
    # 3. 验证添加结果
    if not verify_field_addition():
        logger.error("❌ 字段验证失败")
        return False
    
    # 4. 再次检查表结构
    logger.info("📋 检查更新后的表结构...")
    check_current_schema()
    
    logger.info("🎉 教育ID字段添加完成！")
    return True

if __name__ == "__main__":
    success = main()
    if not success:
        sys.exit(1)