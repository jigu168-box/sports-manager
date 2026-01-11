#!/usr/bin/env python3
"""
修复班级名称不统一和民族代码显示问题
"""

import sqlite3
import sys
sys.path.append('backend')

def fix_consistency_issues():
    """修复班级名称和民族代码一致性问题"""
    
    print("=" * 80)
    print("修复班级名称不统一和民族代码显示问题")
    print("=" * 80)
    
    db_path = "backend/sports_teaching.db"
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # ===== 第一步：统一班级名称 =====
        print("\n【第一步：统一班级名称】")
        print("-" * 40)
        
        # 统一命名规则：所有班级都使用"主校区X班"格式，不包含年级名称
        # 这样更简洁，年级信息已经在年级字段中体现
        
        cursor.execute("SELECT class_code, class_name FROM classes ORDER BY class_code")
        classes = cursor.fetchall()
        
        updated_classes = 0
        for class_code, current_name in classes:
            if len(class_code) == 5:
                # 解析班级编码：AABCD -> AA(年级) + B(0) + C(校区) + D(班级号)
                grade_code = class_code[:2]
                campus_code = class_code[3:4]  # 第4位是校区编码
                class_number = class_code[4:5]  # 第5位是班级号
                
                # 统一命名：主校区X班
                new_name = f"主校区{class_number}班"
                
                if current_name != new_name:
                    cursor.execute(
                        "UPDATE classes SET class_name = ? WHERE class_code = ?",
                        (new_name, class_code)
                    )
                    updated_classes += 1
                    print(f"  更新 {class_code}: {current_name} -> {new_name}")
        
        print(f"成功更新 {updated_classes} 个班级名称")
        
        # ===== 第二步：修复民族代码 =====
        print("\n【第二步：修复民族代码】")
        print("-" * 40)
        
        # 民族代码映射表（根据国家标准）
        ethnicity_map = {
            '01': '汉族', '1': '汉族',
            '02': '蒙古族', '2': '蒙古族',
            '03': '回族', '3': '回族',
            '04': '藏族', '4': '藏族',
            '05': '维吾尔族', '5': '维吾尔族',
            '06': '苗族', '6': '苗族',
            '07': '彝族', '7': '彝族',
            '08': '壮族', '8': '壮族',
            '09': '布依族', '9': '布依族',
            '10': '朝鲜族',
            '11': '满族',
            '12': '侗族',
            '13': '瑶族',
            '14': '白族',
            '15': '土家族',
            '16': '哈尼族',
            '17': '哈萨克族',
            '18': '傣族',
            '19': '黎族',
            '20': '傈僳族',
            '21': '佤族',
            '22': '畲族',
            '23': '高山族',
            '24': '拉祜族',
            '25': '水族',
            '26': '东乡族',
            '27': '纳西族',
            '28': '景颇族',
            '29': '柯尔克孜族',
            '30': '土族',
            '31': '达斡尔族',
            '32': '仫佬族',
            '33': '羌族',
            '34': '布朗族',
            '35': '撒拉族',
            '36': '毛南族',
            '37': '仡佬族',
            '38': '锡伯族',
            '39': '阿昌族',
            '40': '普米族',
            '41': '塔吉克族',
            '42': '怒族',
            '43': '乌孜别克族',
            '44': '俄罗斯族',
            '45': '鄂温克族',
            '46': '德昂族',
            '47': '保安族',
            '48': '裕固族',
            '49': '京族',
            '50': '塔塔尔族',
            '51': '独龙族',
            '52': '鄂伦春族',
            '53': '赫哲族',
            '54': '门巴族',
            '55': '珞巴族',
            '56': '基诺族'
        }
        
        # 查找需要转换的民族代码
        cursor.execute("""
            SELECT DISTINCT ethnicity 
            FROM students 
            WHERE ethnicity GLOB '[0-9]*'
            ORDER BY ethnicity
        """)
        numeric_ethnicities = cursor.fetchall()
        
        updated_students = 0
        for (ethnicity_code,) in numeric_ethnicities:
            if ethnicity_code in ethnicity_map:
                ethnicity_name = ethnicity_map[ethnicity_code]
                
                # 更新学生的民族信息
                cursor.execute(
                    "UPDATE students SET ethnicity = ? WHERE ethnicity = ?",
                    (ethnicity_name, ethnicity_code)
                )
                
                affected_rows = cursor.rowcount
                updated_students += affected_rows
                print(f"  转换民族代码 {ethnicity_code} -> {ethnicity_name} ({affected_rows}人)")
            else:
                print(f"  ⚠️  未知民族代码: {ethnicity_code}")
        
        print(f"成功更新 {updated_students} 个学生的民族信息")
        
        # 提交所有更改
        conn.commit()
        
        # ===== 第三步：验证修复结果 =====
        print("\n【第三步：验证修复结果】")
        print("-" * 40)
        
        # 验证班级名称统一性
        cursor.execute("""
            SELECT class_code, class_name 
            FROM classes 
            ORDER BY class_code
        """)
        classes_after = cursor.fetchall()
        
        print("修复后的班级名称:")
        current_grade = None
        for class_code, class_name in classes_after:
            grade_code = class_code[:2]
            if grade_code != current_grade:
                print(f"\n  年级 {grade_code}:")
                current_grade = grade_code
            print(f"    {class_code}: {class_name}")
        
        # 验证民族代码转换
        cursor.execute("""
            SELECT ethnicity, COUNT(*) as count
            FROM students 
            GROUP BY ethnicity
            ORDER BY count DESC
        """)
        ethnicities_after = cursor.fetchall()
        
        print(f"\n修复后的民族分布:")
        for ethnicity, count in ethnicities_after:
            print(f"  {ethnicity}: {count}人")
        
        # 检查是否还有数字编码
        numeric_remaining = [e for e in ethnicities_after if e[0].isdigit()]
        if numeric_remaining:
            print(f"\n⚠️  仍有数字编码的民族:")
            for ethnicity, count in numeric_remaining:
                print(f"  {ethnicity}: {count}人")
        else:
            print(f"\n✅ 所有民族代码已成功转换为中文")
        
        conn.close()
        
        print(f"\n✅ 修复完成！")
        return True
        
    except Exception as e:
        print(f"❌ 修复失败: {e}")
        if 'conn' in locals():
            conn.rollback()
            conn.close()
        return False

if __name__ == "__main__":
    success = fix_consistency_issues()
    if success:
        print("\n" + "=" * 80)
        print("建议重启后端服务以应用更改")
        print("=" * 80)