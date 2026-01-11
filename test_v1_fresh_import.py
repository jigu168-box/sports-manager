#!/usr/bin/env python3
"""
全新V1编码导入测试
"""

import sys
import os
import pandas as pd
import requests
import json

def clear_all_data():
    """清空所有数据"""
    print("🧹 清空所有数据...")
    
    # 获取token
    base_url = "http://localhost:8001"
    login_data = {"username": "admin", "password": "admin123"}
    
    try:
        response = requests.post(f"{base_url}/api/v1/auth/login", json=login_data)
        if response.status_code != 200:
            print(f"❌ 登录失败: {response.status_code}")
            return False
        
        token = response.json().get("access_token")
        headers = {"Authorization": f"Bearer {token}"}
        
        # 清空学生数据
        response = requests.delete(
            f"{base_url}/api/v2/academic/students/all/permanent",
            headers=headers
        )
        
        if response.status_code == 200:
            print("✅ 学生数据清空成功")
        else:
            print(f"⚠️  学生数据清空失败: {response.status_code}")
        
        # 清空班级数据
        try:
            response = requests.delete(
                f"{base_url}/api/v2/academic/classes/all/permanent",
                headers=headers
            )
            
            if response.status_code == 200:
                print("✅ 班级数据清空成功")
            else:
                print(f"⚠️  班级数据清空失败: {response.status_code}")
        except:
            print("ℹ️  班级清空API不存在，跳过")
        
        return token
        
    except Exception as e:
        print(f"❌ 清空数据失败: {e}")
        return False

def test_fresh_v1_import():
    """测试全新V1编码导入"""
    print("=" * 60)
    print("全新V1编码导入测试")
    print("=" * 60)
    
    # 1. 清空数据
    token = clear_all_data()
    if not token:
        return False
    
    base_url = "http://localhost:8001"
    headers = {"Authorization": f"Bearer {token}"}
    
    # 2. 创建测试数据
    test_data = [
        {
            "姓名": "新学生A",
            "学籍号": "11011",  # 一年级主校区1班
            "性别": "男",
            "民族": "汉族"
        }
    ]
    
    # 3. 创建Excel文件
    df = pd.DataFrame(test_data)
    excel_file = "test_fresh_v1.xlsx"
    df.to_excel(excel_file, index=False)
    
    print(f"📝 创建测试文件: {excel_file}")
    
    # 4. 上传文件
    try:
        with open(excel_file, 'rb') as f:
            files = {'file': (excel_file, f, 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')}
            response = requests.post(
                f"{base_url}/api/v2/academic/students/upload-file",
                headers=headers,
                files=files
            )
        
        if response.status_code != 200:
            print(f"❌ 文件上传失败: {response.status_code} - {response.text}")
            return False
        
        result = response.json()
        students_data = result.get('students', [])
        print(f"✅ 文件上传成功，解析到 {len(students_data)} 个学生")
        
    except Exception as e:
        print(f"❌ 文件上传失败: {e}")
        return False
    
    # 5. 批量导入
    try:
        import_data = {
            "students": students_data,
            "mode": "incremental",
            "auto_create_classes": True
        }
        
        print(f"📥 开始批量导入...")
        response = requests.post(
            f"{base_url}/api/v2/academic/students/batch-import",
            headers=headers,
            json=import_data
        )
        
        if response.status_code != 200:
            print(f"❌ 批量导入失败: {response.status_code} - {response.text}")
            return False
        
        result = response.json()
        print(f"✅ 批量导入成功: {result.get('message', 'Unknown')}")
        
    except Exception as e:
        print(f"❌ 批量导入失败: {e}")
        return False
    
    # 6. 检查结果
    print(f"\n🔍 检查导入结果...")
    
    # 检查班级
    try:
        response = requests.get(f"{base_url}/api/v2/academic/classes/", headers=headers)
        
        if response.status_code == 200:
            classes = response.json().get('items', [])
            print(f"📋 创建的班级 ({len(classes)} 个):")
            for cls in classes:
                print(f"  - 班级名称: {cls.get('class_name', 'Unknown')}")
                print(f"    班级编号: {cls.get('class_code', 'Unknown')}")
                print(f"    年级编号: {cls.get('grade_code', 'Unknown')}")
                print(f"    年级名称: {cls.get('grade', 'Unknown')}")
                print(f"    学生数量: {cls.get('current_student_count', 0)}")
        else:
            print(f"❌ 获取班级列表失败: {response.status_code}")
    except Exception as e:
        print(f"❌ 获取班级列表失败: {e}")
    
    # 检查学生
    try:
        response = requests.get(f"{base_url}/api/v2/academic/students/", headers=headers)
        
        if response.status_code == 200:
            students = response.json().get('items', [])
            print(f"\n👥 导入的学生 ({len(students)} 个):")
            for student in students:
                print(f"  - 姓名: {student.get('name', 'Unknown')}")
                print(f"    学籍号: {student.get('student_no', 'Unknown')}")
                print(f"    班级名称: {student.get('class_name', 'None')}")
                print(f"    年级: {student.get('grade', 'None')}")
                
                # 验证V1编码解析
                if student.get('student_no') == '11011':
                    class_name = student.get('class_name')
                    if class_name and '一年级主校区1班' in class_name:
                        print(f"    ✅ V1编码解析正确")
                        return True
                    else:
                        print(f"    ❌ V1编码解析失败 (期望包含: 一年级主校区1班)")
                        return False
        else:
            print(f"❌ 获取学生列表失败: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ 获取学生列表失败: {e}")
        return False
    
    # 清理测试文件
    try:
        os.remove(excel_file)
    except:
        pass
    
    return False

if __name__ == "__main__":
    success = test_fresh_v1_import()
    if success:
        print("\n🎉 V1编码导入测试成功！")
    else:
        print("\n❌ V1编码导入测试失败")
    
    sys.exit(0 if success else 1)