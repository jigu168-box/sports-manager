#!/usr/bin/env python3
"""
调试班级学生数量查询
"""

import requests
import json
import sqlite3

def test_database_directly():
    """直接测试数据库查询"""
    print("=== 直接数据库查询测试 ===")
    
    conn = sqlite3.connect('sports_teaching.db')
    cursor = conn.cursor()
    
    # 测试各种查询方式
    print("1. 原始StudentClassRelation查询:")
    cursor.execute('SELECT class_id, COUNT(*) FROM student_class_relations WHERE is_current = 1 GROUP BY class_id ORDER BY class_id')
    results = cursor.fetchall()
    for result in results:
        print(f'  class_id {result[0]}: {result[1]} 条关系')
    
    print("\n2. JOIN查询（应该返回0）:")
    cursor.execute('''
    SELECT scr.class_id, COUNT(*) 
    FROM student_class_relations scr
    JOIN students s ON scr.student_id = s.id
    WHERE scr.is_current = 1 AND s.status = 'active'
    GROUP BY scr.class_id
    ORDER BY scr.class_id
    ''')
    join_results = cursor.fetchall()
    if join_results:
        for result in join_results:
            print(f'  class_id {result[0]}: {result[1]} 个有效学生')
    else:
        print('  无结果（正确，因为students表为空）')
    
    print("\n3. 检查classes表:")
    cursor.execute('SELECT id, class_name FROM classes WHERE status = "active" ORDER BY id')
    classes = cursor.fetchall()
    for cls in classes:
        print(f'  班级ID {cls[0]}: {cls[1]}')
    
    conn.close()

def test_api_with_debug():
    """测试API并添加调试信息"""
    print("\n=== API测试 ===")
    
    # 登录
    login_data = {"username": "admin", "password": "admin123"}
    response = requests.post("http://localhost:8001/api/v2/auth/login", json=login_data)
    
    if response.status_code == 200:
        token = response.json().get("access_token")
        headers = {"Authorization": f"Bearer {token}"}
        
        # 获取班级数据
        classes_response = requests.get("http://localhost:8001/api/v2/academic/classes?page_size=3", headers=headers)
        
        if classes_response.status_code == 200:
            classes_data = classes_response.json()
            print(f"API返回班级数: {len(classes_data.get('items', []))}")
            
            for cls in classes_data.get('items', [])[:3]:
                print(f"班级 {cls.get('class_name')} (ID: {cls.get('id')}):")
                print(f"  student_count: {cls.get('student_count')}")
                print(f"  current_student_count: {cls.get('current_student_count')}")
        else:
            print(f"API请求失败: {classes_response.text}")
    else:
        print(f"登录失败: {response.text}")

def main():
    print("班级学生数量查询调试")
    print("=" * 50)
    
    test_database_directly()
    test_api_with_debug()
    
    print("\n" + "=" * 50)
    print("结论:")
    print("- 数据库中students表为空，JOIN查询应该返回0")
    print("- 如果API仍然返回大数字，说明代码修改没有生效")
    print("- 需要重启后端服务或检查代码是否正确部署")

if __name__ == "__main__":
    main()