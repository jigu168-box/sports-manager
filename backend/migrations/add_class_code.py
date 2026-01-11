#!/usr/bin/env python3
"""
数据库迁移脚本：为班级表添加班级编码字段
"""

import sys
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from sqlalchemy import text
from database import engine, SessionLocal
from models import Class
from utils.class_code_utils import ClassCodeUtils
import logging

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def add_class_code_column():
    """为班级表添加班级编码字段"""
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
            
            # 添加班级编码字段
            conn.execute(text("""
                ALTER TABLE classes 
                ADD COLUMN class_code VARCHAR(10) UNIQUE
            """))
            
            # 添加索引
            conn.execute(text("""
                CREATE INDEX IF NOT EXISTS idx_classes_class_code 
                ON classes(class_code)
            """))
            
            conn.commit()
            logger.info("✅ 成功添加 class_code 字段和索引")
            return True
            
    except Exception as e:
        logger.error(f"❌ 添加 class_code 字段失败: {e}")
        return False

def generate_class_codes_for_existing_classes():
    """为现有班级生成班级编码"""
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
        
        # 用于跟踪已使用的编码
        used_codes = set()
        
        # 获取已存在的编码
        existing_codes = db.query(Class.class_code).filter(
            Class.class_code != None,
            Class.class_code != ""
        ).all()
        
        for code_tuple in existing_codes:
            if code_tuple[0]:
                used_codes.add(code_tuple[0])
        
        updated_count = 0
        
        for class_obj in classes:
            try:
                # 根据班级信息生成编码
                code = generate_code_for_class(class_obj, used_codes)
                
                if code:
                    class_obj.class_code = code
                    used_codes.add(code)
                    updated_count += 1
                    logger.info(f"  ✅ {class_obj.class_name} -> {code}")
                else:
                    logger.warning(f"  ⚠️  无法为 {class_obj.class_name} 生成编码")
                    
            except Exception as e:
                logger.error(f"  ❌ 为班级 {class_obj.class_name} 生成编码失败: {e}")
        
        # 提交更改
        db.commit()
        logger.info(f"🎉 成功为 {updated_count} 个班级生成了编码")
        return True
        
    except Exception as e:
        logger.error(f"❌ 生成班级编码失败: {e}")
        db.rollback()
        return False
    finally:
        db.close()

def generate_code_for_class(class_obj: Class, used_codes: set) -> str:
    """
    为单个班级生成编码
    
    Args:
        class_obj: 班级对象
        used_codes: 已使用的编码集合
        
    Returns:
        str: 生成的编码，失败返回空字符串
    """
    try:
        # 从班级名称中提取年级和班级号
        grade_level = class_obj.grade_level
        
        # 尝试从班级名称中提取班级号
        class_number = extract_class_number(class_obj.class_name)
        
        if not class_number:
            # 如果无法提取，使用默认值
            class_number = 1
        
        # 默认使用主校区
        campus_id = 1
        
        # 生成编码，如果冲突则尝试其他班级号
        for attempt_class_num in range(class_number, 10):
            for attempt_campus in [campus_id, 2 if campus_id == 1 else 1]:  # 尝试两个校区
                try:
                    code = ClassCodeUtils.generate_class_code(
                        attempt_campus, 
                        grade_level, 
                        attempt_class_num
                    )
                    
                    if code not in used_codes:
                        return code
                        
                except ValueError:
                    continue
        
        # 如果还是冲突，尝试所有可能的组合
        for campus in [1, 2]:
            for class_num in range(1, 10):
                try:
                    code = ClassCodeUtils.generate_class_code(campus, grade_level, class_num)
                    if code not in used_codes:
                        return code
                except ValueError:
                    continue
        
        return ""
        
    except Exception as e:
        logger.error(f"为班级生成编码时出错: {e}")
        return ""

def extract_class_number(class_name: str) -> int:
    """
    从班级名称中提取班级号
    
    Args:
        class_name: 班级名称，如"一年级1班"、"二年级2班"
        
    Returns:
        int: 班级号，提取失败返回1
    """
    import re
    
    # 尝试匹配数字
    match = re.search(r'(\d+)班', class_name)
    if match:
        return int(match.group(1))
    
    # 尝试匹配中文数字
    chinese_numbers = {
        '一': 1, '二': 2, '三': 3, '四': 4, '五': 5,
        '六': 6, '七': 7, '八': 8, '九': 9
    }
    
    for chinese, number in chinese_numbers.items():
        if f'{chinese}班' in class_name:
            return number
    
    return 1

def verify_class_codes():
    """验证生成的班级编码"""
    db = SessionLocal()
    try:
        classes = db.query(Class).filter(
            Class.class_code != None,
            Class.class_code != ""
        ).all()
        
        logger.info(f"📋 验证 {len(classes)} 个班级的编码")
        
        valid_count = 0
        invalid_count = 0
        
        for class_obj in classes:
            if ClassCodeUtils.validate_class_code(class_obj.class_code):
                info = ClassCodeUtils.parse_class_code(class_obj.class_code)
                if info:
                    logger.info(f"  ✅ {class_obj.class_name} ({class_obj.class_code}) -> {info.full_name}")
                    valid_count += 1
                else:
                    logger.warning(f"  ⚠️  {class_obj.class_name} ({class_obj.class_code}) 解析失败")
                    invalid_count += 1
            else:
                logger.error(f"  ❌ {class_obj.class_name} ({class_obj.class_code}) 编码无效")
                invalid_count += 1
        
        logger.info(f"📊 验证结果: {valid_count} 个有效, {invalid_count} 个无效")
        return invalid_count == 0
        
    except Exception as e:
        logger.error(f"❌ 验证班级编码失败: {e}")
        return False
    finally:
        db.close()

def main():
    """主函数"""
    logger.info("🚀 开始班级编码迁移...")
    
    # 1. 添加班级编码字段
    if not add_class_code_column():
        logger.error("❌ 迁移失败：无法添加字段")
        return False
    
    # 2. 为现有班级生成编码
    if not generate_class_codes_for_existing_classes():
        logger.error("❌ 迁移失败：无法生成编码")
        return False
    
    # 3. 验证生成的编码
    if not verify_class_codes():
        logger.warning("⚠️  部分编码验证失败，请检查")
    
    logger.info("🎉 班级编码迁移完成！")
    return True

if __name__ == "__main__":
    success = main()
    if not success:
        sys.exit(1)