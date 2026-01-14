#!/usr/bin/env python3
"""
为学生表添加缺少的字段：民族、家庭住址
"""

import sys
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from sqlalchemy import text
from database import engine, SessionLocal
import logging

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def check_current_schema():
    """检查当前学生表结构"""
    try:
        with engine.connect() as conn:
            result = conn.execute(text("PRAGMA table_info(students)"))
            columns = result.fetchall()
            
            logger.info("📊 当前学生表结构:")
            existing_fields = []
            for col in columns:
                field_info = f"{col[1]} ({col[2]}) {'NOT NULL' if col[3] else 'NULL'}"
                logger.info(f"  - {field_info}")
                existing_fields.append(col[1])
            
            return existing_fields
            
    except Exception as e:
        logger.error(f"❌ 检查表结构失败: {e}")
        return []

def add_missing_fields():
    """添加缺少的字段"""
    try:
        existing_fields = check_current_schema()
        
        fields_to_add = []
        
        # 检查民族字段
        if 'ethnicity' not in existing_fields:
            fields_to_add.append(('ethnicity', 'VARCHAR(50)', '民族'))
        
        # 检查家庭住址字段（可能已经存在但名称不同）
        address_fields = ['home_address', 'family_address', 'address']
        has_address = any(field in existing_fields for field in address_fields)
        
        if not has_address:
            fields_to_add.append(('home_address', 'TEXT', '家庭住址'))
        
        if not fields_to_add:
            logger.info("✅ 所有必需字段都已存在")
            return True
        
        # 添加字段
        with engine.connect() as conn:
            for field_name, field_type, field_desc in fields_to_add:
                logger.info(f"📝 添加字段: {field_name} ({field_desc})")
                
                conn.execute(text(f"""
                    ALTER TABLE students 
                    ADD COLUMN {field_name} {field_type}
                """))
                
                logger.info(f"✅ 成功添加 {field_name} 字段")
            
            conn.commit()
            
        return True
        
    except Exception as e:
        logger.error(f"❌ 添加字段失败: {e}")
        return False

def verify_fields():
    """验证字段添加结果"""
    logger.info("🔍 验证字段添加结果...")
    updated_fields = check_current_schema()
    
    required_fields = ['ethnicity', 'home_address', 'birth_date', 'education_id']
    missing_fields = []
    
    for field in required_fields:
        if field not in updated_fields:
            # 检查可能的替代字段名
            if field == 'home_address':
                if not any(addr_field in updated_fields for addr_field in ['home_address', 'family_address', 'address']):
                    missing_fields.append(field)
            else:
                missing_fields.append(field)
    
    if missing_fields:
        logger.warning(f"⚠️  仍缺少字段: {missing_fields}")
        return False
    else:
        logger.info("✅ 所有必需字段都已存在")
        return True

def main():
    """主函数"""
    logger.info("🚀 开始添加学生字段...")
    
    # 1. 检查当前表结构
    logger.info("📋 检查当前表结构...")
    check_current_schema()
    
    # 2. 添加缺少的字段
    if not add_missing_fields():
        logger.error("❌ 添加字段失败")
        return False
    
    # 3. 验证添加结果
    if not verify_fields():
        logger.error("❌ 字段验证失败")
        return False
    
    logger.info("🎉 学生字段添加完成！")
    return True

if __name__ == "__main__":
    success = main()
    if not success:
        sys.exit(1)