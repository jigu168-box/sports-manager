#!/usr/bin/env python3
"""
分析原始班级编码规则并修复
"""

import sqlite3

def analyze_and_fix_class_codes():
    """分析并修复班级编码"""
    print("🔧 分析原始班级编码规则...")
    print("=" * 60)
    
    # 连接数据库
    conn = sqlite3.connect('sports_teaching.db')
    cursor = conn.cursor()
    
    try:
        # 获取当前班级数据
        cursor.execute("SELECT id, class_name, grade_level, class_code FROM classes ORDER BY id")
        classes = cursor.fetchall()
        
        print("📋 当前班级数据:")
        for cls in classes:
            print(f"  ID:{cls[0]} 名称:{cls[1]} 年级:{cls[2]} 编码:{cls[3]}")
        
        print(f"\n🔍 分析班级名称规律:")
        
        # 分析班级名称，提取年级和班级信息
        class_analysis = []
        for cls in classes:
            class_id, class_name, grade_level, current_code = cls
            
            # 从班级名称解析信息
            # 11013 -> 11年级 + 013班 -> 应该是 11 + 01 + 3
            # 11014 -> 11年级 + 014班 -> 应该是 11 + 01 + 4  
            # 12011 -> 12年级 + 011班 -> 应该是 12 + 01 + 1
            
            if len(class_name) == 5:
                grade_part = class_name[:2]  # 前两位是年级
                class_part = class_name[2:]  # 后三位包含校区和班级
                
                # 解析后三位：01X 表示主校区X班
                if class_part.startswith('01'):
                    campus_code = '01'  # 主校区
                    class_number = class_part[2:]  # 班级号
                elif class_part.startswith('02'):
                    campus_code = '02'  # 分校区
                    class_number = class_part[2:]
                else:
                    # 其他情况，默认主校区
                    campus_code = '01'
                    class_number = class_part[-1]  # 取最后一位作为班级号
                
                # 生成正确的编码
                correct_code = f"{grade_part}{campus_code}{class_number}"
                
                analysis = {
                    'id': class_id,
                    'name': class_name,
                    'grade_part': grade_part,
                    'campus_code': campus_code,
                    'class_number': class_number,
                    'correct_code': correct_code,
                    'current_code': current_code
                }
                class_analysis.append(analysis)
                
                print(f"  {class_name} -> 年级:{grade_part} 校区:{campus_code} 班级:{class_number} -> 编码:{correct_code}")
        
        print(f"\n🔄 修复班级编码:")
        
        # 应用修复
        for analysis in class_analysis:
            if analysis['current_code'] != analysis['correct_code']:
                cursor.execute(
                    "UPDATE classes SET class_code = ? WHERE id = ?",
                    (analysis['correct_code'], analysis['id'])
                )
                print(f"  班级 {analysis['name']}: {analysis['current_code']} -> {analysis['correct_code']}")
            else:
                print(f"  班级 {analysis['name']}: {analysis['correct_code']} (无需修改)")
        
        # 同时修复年级字段，使其与编码一致
        print(f"\n🔄 修复年级字段:")
        for analysis in class_analysis:
            # 将年级编码转换为实际年级
            grade_code = analysis['grade_part']
            if grade_code == '11':
                actual_grade = 1  # 一年级
                grade_name = "一年级"
            elif grade_code == '12':
                actual_grade = 2  # 二年级  
                grade_name = "二年级"
            elif grade_code == '21':
                actual_grade = 7  # 初一
                grade_name = "初一"
            elif grade_code == '22':
                actual_grade = 8  # 初二
                grade_name = "初二"
            elif grade_code == '31':
                actual_grade = 10  # 高一
                grade_name = "高一"
            elif grade_code == '32':
                actual_grade = 11  # 高二
                grade_name = "高二"
            else:
                actual_grade = int(grade_code)  # 默认使用编码值
                grade_name = f"{grade_code}年级"
            
            # 更新年级字段
            cursor.execute(
                "UPDATE classes SET grade_level = ?, grade = ? WHERE id = ?",
                (actual_grade, grade_name, analysis['id'])
            )
            print(f"  班级 {analysis['name']}: 年级 -> {actual_grade} ({grade_name})")
        
        # 提交更改
        conn.commit()
        
        # 验证修复结果
        print(f"\n✅ 修复后的班级数据:")
        cursor.execute("SELECT id, class_name, grade, grade_level, class_code FROM classes ORDER BY class_code")
        fixed_classes = cursor.fetchall()
        
        for cls in fixed_classes:
            print(f"  ID:{cls[0]} 名称:{cls[1]} 年级:{cls[2]}({cls[3]}) 编码:{cls[4]}")
        
        print(f"\n📊 编码规则验证:")
        print(f"  格式: XXYYZ (XX=年级, YY=校区, Z=班级)")
        print(f"  年级: 11=一年级, 12=二年级, 21=初一, 22=初二...")
        print(f"  校区: 01=主校区, 02=分校区")
        print(f"  班级: 1,2,3,4...")
        
        print("\n✅ 班级编码修复完成！")
        
    except Exception as e:
        print(f"❌ 修复过程出错: {str(e)}")
        conn.rollback()
    finally:
        conn.close()
    
    print("=" * 60)
    print("🏁 编码分析和修复结束")

if __name__ == "__main__":
    analyze_and_fix_class_codes()