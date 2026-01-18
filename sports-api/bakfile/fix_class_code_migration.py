#!/usr/bin/env python3
"""
修复班级编码迁移脚本：分步添加字段和约束
"""

import sys
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from sqlalchemy import text
from database import engine, SessionLocal
from models import Class
import logging

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def add_class_code_column():
    """为班级表添加班级编码字段（分步进行）"""
    try:
        with engine.connect() as conn:
            # 检查字段是否已存在
            result = conn.execute(text("""
                SELECT COUNT(*) as count 
                FROM pragma_table_info('classes') 
                WHERE name = 'class_code'
            """))
            
            if result.fetchone()[0] > 0:
                logger.info("✅ class_code 字段已存在，跳过添加")
                return True
            
            # 第一步：添加字段（不带UNIQUE约束）
            conn.execute(text("""
                ALTER TABLE classes 
                ADD COLUMN class_code VARCHAR(10)
            """))
            
            logger.info("✅ 成功添加 class_code 字段")
            
            # 第二步：添加索引（稍后可以添加UNIQUE约束）
            conn.execute(text("""
                CREATE INDEX IF NOT EXISTS idx_classes_class_code 
                ON classes(class_code)
            """))
            
            logger.info("✅ 成功添加索引")
            
            conn.commit()
            return True
            
    except Exception as e:
        logger.error(f"❌ 添加 class_code 字段失败: {e}")
        return False

def generate_sample_class_codes():
    """为现有班级生成示例编码"""
    db = SessionLocal()
    try:
        # 获取所有没有编码的班级
        classes = db.query(Class).filter(
            (Class.class_code == None) | (Class.class_code == "")
        ).all()
        
        if not classes:
            logger.info("✅ 所有班级都已有编码")
            return True
        
        logger.info(f"📋 找到 {len(classes)} 个需要生成编码的班级")
        
        # 简单的编码生成逻辑
        for i, class_obj in enumerate(classes, 1):
            try:
                # 生成简单的编码：校区1 + 年级 + 班级号
                campus_id = 1  # 主校区
                grade_level = class_obj.grade_level or 1
                class_number = i  # 使用序号作为班级号
                
                # 格式：1位校区 + 2位年级 + 1位班级号
                code = f"{campus_id}{grade_level:02d}{class_number}"
                
                class_obj.class_code = code
                logger.info(f"  ✅ {class_obj.class_name} -> {code}")
                    
            except Exception as e:
                logger.error(f"  ❌ 为班级 {class_obj.class_name} 生成编码失败: {e}")
        
        # 提交更改
        db.commit()
        logger.info(f"🎉 成功为 {len(classes)} 个班级生成了编码")
        return True
        
    except Exception as e:
        logger.error(f"❌ 生成班级编码失败: {e}")
        db.rollback()
        return False
    finally:
        db.close()

def verify_migration():
    """验证迁移结果"""
    db = SessionLocal()
    try:
        # 检查字段是否存在
        with engine.connect() as conn:
            result = conn.execute(text("""
                SELECT COUNT(*) as count 
                FROM pragma_table_info('classes') 
                WHERE name = 'class_code'
            """))
            
            if result.fetchone()[0] == 0:
                logger.error("❌ class_code 字段不存在")
                return False
        
        # 检查班级编码
        classes = db.query(Class).all()
        coded_classes = db.query(Class).filter(
            Class.class_code != None,
            Class.class_code != ""
        ).all()
        
        logger.info(f"📊 总班级数: {len(classes)}, 已编码: {len(coded_classes)}")
        
        for class_obj in coded_classes:
            logger.info(f"  ✅ {class_obj.class_name} -> {class_obj.class_code}")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ 验证失败: {e}")
        return False
    finally:
        db.close()

def main():
    """主函数"""
    logger.info("🚀 开始修复班级编码迁移...")
    
    # 1. 添加班级编码字段
    if not add_class_code_column():
        logger.error("❌ 迁移失败：无法添加字段")
        return False
    
    # 2. 为现有班级生成编码
    if not generate_sample_class_codes():
        logger.error("❌ 迁移失败：无法生成编码")
        return False
    
    # 3. 验证迁移结果
    if not verify_migration():
        logger.warning("⚠️  迁移验证失败")
        return False
    
    logger.info("🎉 班级编码迁移修复完成！")
    return True

if __name__ == "__main__":
    success = main()
    if not success:
        sys.exit(1)