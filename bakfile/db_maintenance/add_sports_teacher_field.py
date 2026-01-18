#!/usr/bin/env python3
"""
为班级表添加体育教师字段并修复相关问题
"""

import sqlite3
from datetime import datetime

def check_current_structure():
    """检查当前班级表结构"""
    print("=== 检查当前班级表结构 ===")
    
    try:
        conn = sqlite3.connect('sports_teaching.db')
        cursor = conn.cursor()
        
        # 检查classes表结构
        cursor.execute("PRAGMA table_info(classes)")
        columns = cursor.fetchall()
        
        print("当前classes表字段:")
        for column in columns:
            print(f"  {column[1]} - {column[2]} - {'NOT NULL' if column[3] else 'NULL'}")
        
        # 检查是否已有sports_teacher_name字段
        sports_teacher_exists = any(col[1] == 'sports_teacher_name' for col in columns)
        
        conn.close()
        return sports_teacher_exists
        
    except Exception as e:
        print(f"✗ 检查失败: {e}")
        return False

def add_sports_teacher_field():
    """添加体育教师字段"""
    print("\n=== 添加体育教师字段 ===")
    
    try:
        conn = sqlite3.connect('sports_teaching.db')
        cursor = conn.cursor()
        
        # 添加sports_teacher_name字段
        cursor.execute("""
            ALTER TABLE classes 
            ADD COLUMN sports_teacher_name VARCHAR(100) COMMENT '体育教师姓名'
        """)
        
        conn.commit()
        print("✓ 成功添加sports_teacher_name字段")
        
        # 验证字段添加
        cursor.execute("PRAGMA table_info(classes)")
        columns = cursor.fetchall()
        
        sports_teacher_exists = any(col[1] == 'sports_teacher_name' for col in columns)
        if sports_teacher_exists:
            print("✓ 字段添加验证成功")
        else:
            print("✗ 字段添加验证失败")
        
        conn.close()
        return True
        
    except Exception as e:
        print(f"✗ 添加字段失败: {e}")
        return False

def update_test_data():
    """更新测试数据，添加体育教师信息"""
    print("\n=== 更新测试数据 ===")
    
    try:
        conn = sqlite3.connect('sports_teaching.db')
        cursor = conn.cursor()
        
        # 为现有班级添加体育教师信息
        test_sports_teachers = [
            ("体育老师A", "11011"),
            ("体育老师B", "11012"), 
            ("体育老师C", "12011"),
            ("体育老师D", "13021")
        ]
        
        updated_count = 0
        for sports_teacher, class_code in test_sports_teachers:
            cursor.execute("""
                UPDATE classes 
                SET sports_teacher_name = ?, updated_at = ?
                WHERE class_code = ? AND status = 'active'
            """, (sports_teacher, datetime.now().isoformat(), class_code))
            
            if cursor.rowcount > 0:
                updated_count += 1
                print(f"  ✓ 班级 {class_code} 分配体育教师: {sports_teacher}")
        
        conn.commit()
        print(f"✓ 成功为 {updated_count} 个班级分配体育教师")
        
        # 验证更新结果
        cursor.execute("""
            SELECT class_code, class_name, class_teacher_name, 
                   assistant_teacher_name, sports_teacher_name
            FROM classes 
            WHERE status = 'active'
            ORDER BY class_code
        """)
        
        classes = cursor.fetchall()
        print("\n更新后的班级教师信息:")
        print("班级编码 | 班级名称 | 班主任 | 副班主任 | 体育教师")
        print("-" * 70)
        
        for class_data in classes:
            class_code, class_name, teacher, assistant, sports = class_data
            teacher_display = teacher or "未分配"
            assistant_display = assistant or "未分配"
            sports_display = sports or "未分配"
            print(f"{class_code} | {class_name:12s} | {teacher_display:8s} | {assistant_display:8s} | {sports_display}")
        
        conn.close()
        return True
        
    except Exception as e:
        print(f"✗ 更新测试数据失败: {e}")
        return False

def check_api_compatibility():
    """检查API兼容性问题"""
    print("\n=== API兼容性检查 ===")
    
    print("需要更新的文件:")
    print("1. sports-api/models.py - 添加sports_teacher_name字段")
    print("2. sports-api/schemas.py - 更新ClassCreate和ClassUpdate模式")
    print("3. sports-api/routes/v2/academic/classes.py - 处理新字段")
    print("4. sports-web/src/pages/ClassesV2.jsx - 添加体育教师列和表单字段")
    
    print("\n可能的422错误原因:")
    print("- 前端提交的字段与后端模式不匹配")
    print("- 缺少必需字段或字段类型错误")
    print("- 数据验证规则不匹配")

if __name__ == "__main__":
    # 1. 检查当前结构
    sports_teacher_exists = check_current_structure()
    
    # 2. 添加体育教师字段（如果不存在）
    if not sports_teacher_exists:
        if add_sports_teacher_field():
            # 3. 更新测试数据
            update_test_data()
    else:
        print("\n✓ sports_teacher_name字段已存在")
        # 仍然更新测试数据
        update_test_data()
    
    # 4. 检查API兼容性
    check_api_compatibility()
    
    print("\n📋 下一步操作:")
    print("1. 更新后端模型和API")
    print("2. 更新前端表格和表单")
    print("3. 测试班级编辑功能")
    print("4. 验证体育教师字段显示")