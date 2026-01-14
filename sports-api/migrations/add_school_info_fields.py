#!/usr/bin/env python3
"""
添加学校信息扩展字段
为学校信息表添加更多字段以支持完整的学校信息管理
"""

import sys
import os
from pathlib import Path

# 添加backend目录到路径
backend_path = os.path.dirname(__file__).replace('migrations', '')
sys.path.insert(0, backend_path)

from sqlalchemy import text
from database import engine, SessionLocal
from models import Base

def add_school_info_fields():
    """添加学校信息扩展字段"""
    try:
        with engine.connect() as connection:
            # 检查表是否存在
            result = connection.execute(text("""
                SELECT name FROM sqlite_master 
                WHERE type='table' AND name='schools'
            """))
            
            if not result.fetchone():
                print("学校信息表不存在，创建表...")
                Base.metadata.create_all(bind=engine)
                print("✅ 学校信息表创建成功")
            
            # 检查并添加新字段
            fields_to_add = [
                ('school_level', 'VARCHAR(50)', 'primary'),
                ('principal', 'VARCHAR(100)', ''),
                ('established_year', 'INTEGER', '1990'),
                ('email', 'VARCHAR(100)', ''),
                ('description', 'TEXT', ''),
                ('total_students', 'INTEGER', '0'),
                ('total_teachers', 'INTEGER', '0'),
                ('campus_area', 'VARCHAR(50)', ''),
                ('building_area', 'VARCHAR(50)', ''),
                ('school_image_url', 'VARCHAR(500)', 'NULL')
            ]
            
            for field_name, field_type, default_value in fields_to_add:
                try:
                    # 检查字段是否已存在
                    result = connection.execute(text(f"""
                        PRAGMA table_info(schools)
                    """))
                    
                    existing_columns = [row[1] for row in result.fetchall()]
                    
                    if field_name not in existing_columns:
                        # 添加字段
                        if default_value == 'NULL':
                            connection.execute(text(f"""
                                ALTER TABLE schools 
                                ADD COLUMN {field_name} {field_type}
                            """))
                        else:
                            connection.execute(text(f"""
                                ALTER TABLE schools 
                                ADD COLUMN {field_name} {field_type} DEFAULT '{default_value}'
                            """))
                        print(f"✅ 添加字段 {field_name}")
                    else:
                        print(f"ℹ️  字段 {field_name} 已存在")
                        
                except Exception as e:
                    print(f"⚠️  添加字段 {field_name} 失败: {e}")
            
            connection.commit()
            
        # 初始化默认学校信息
        db = SessionLocal()
        try:
            from models import School
            
            # 检查是否已有学校记录
            existing_school = db.query(School).first()
            
            if not existing_school:
                # 创建默认学校记录
                default_school = School(
                    school_name="示例小学",
                    school_code="DEFAULT001",
                    address="",
                    contact_info="",
                    logo_url=None,
                    website=""
                )
                db.add(default_school)
                db.commit()
                print("✅ 创建默认学校信息记录")
            else:
                print("ℹ️  学校信息记录已存在")
                
        except Exception as e:
            print(f"⚠️  初始化学校信息失败: {e}")
            db.rollback()
        finally:
            db.close()
            
        print("✅ 学校信息字段迁移完成")
        
    except Exception as e:
        print(f"❌ 迁移失败: {e}")
        raise

if __name__ == "__main__":
    print("🔧 开始添加学校信息扩展字段...")
    add_school_info_fields()
    print("🎉 迁移完成！")