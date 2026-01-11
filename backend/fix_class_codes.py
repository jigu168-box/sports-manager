#!/usr/bin/env python3
"""
修复班级编码
"""

import sqlite3

def fix_class_codes():
    """修复班级编码"""
    print("🔧 修复班级编码...")
    print("=" * 50)
    
    # 连接数据库
    conn = sqlite3.connect('sports_teaching.db')
    cursor = conn.cursor()
    
    try:
        # 检查当前班级数据
        cursor.execute("SELECT id, class_name, grade_level, class_code FROM classes")
        classes = cursor.fetchall()
        
        print("修复前的班级数据:")
        for cls in classes:
            print(f"  ID:{cls[0]} 名称:{cls[1]} 年级:{cls[2]} 编码:{cls[3]}")
        
        # 为每个班级生成编码
        for cls in classes:
            class_id, class_name, grade_level, current_code = cls
            
            if not current_code:  # 只修复没有编码的班级
                # 生成班级编码：年级(2位) + 学校代码(01) + 班级序号(2位)
                grade_str = str(grade_level).zfill(2)
                school_code = "01"
                
                # 使用班级ID作为唯一序号，确保不重复
                class_seq = str(class_id).zfill(2)
                
                new_code = f"{grade_str}{school_code}{class_seq}"
                
                # 更新班级编码
                cursor.execute(
                    "UPDATE classes SET class_code = ? WHERE id = ?",
                    (new_code, class_id)
                )
                
                print(f"  班级 {class_name} -> 编码: {new_code}")
        
        # 提交更改
        conn.commit()
        
        # 验证修复结果
        print("\n修复后的班级数据:")
        cursor.execute("SELECT id, class_name, grade_level, class_code FROM classes")
        classes = cursor.fetchall()
        
        for cls in classes:
            print(f"  ID:{cls[0]} 名称:{cls[1]} 年级:{cls[2]} 编码:{cls[3]}")
        
        print("\n✅ 班级编码修复完成！")
        
    except Exception as e:
        print(f"❌ 修复过程出错: {str(e)}")
        conn.rollback()
    finally:
        conn.close()
    
    print("=" * 50)
    print("🏁 班级编码修复结束")

if __name__ == "__main__":
    fix_class_codes()