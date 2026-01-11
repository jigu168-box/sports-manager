#!/usr/bin/env python3
"""
详细调试批量导入功能
"""

import sys
import os
import requests
import json

def test_batch_import_debug():
    """详细调试批量导入"""
    print("🔍 详细调试批量导入功能...")
    
    # 1. 获取token
    base_url = "http://localhost:8001"
    login_data = {"username": "admin", "password": "admin123"}
    
    try:
        response = requests.post(f"{base_url}/api/v1/auth/login", json=login_data)
        if response.status_code != 200:
            print(f"❌ 登录失败: {response.status_code}")
            return False
        
        token = response.json().get("access_token")
        headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
        print("✅ 登录成功")
        
    except Exception as e:
        print(f"❌ 登录失败: {e}")
        return False
    
    # 2. 准备测试数据
    test_students = [
        {
            "real_name": "测试学生1",
            "student_no": "11011",
            "gender": "male",
            "ethnicity": "汉族"
        }
    ]
    
    import_data = {
        "students": test_students,
        "mode": "incremental",
        "auto_create_classes": True
    }
    
    print(f"📋 准备导入数据: {json.dumps(import_data, ensure_ascii=False, indent=2)}")
    
    # 3. 执行批量导入
    try:
        print("📤 发送批量导入请求...")
        response = requests.post(
            f"{base_url}/api/v2/academic/students/batch-import",
            headers=headers,
            json=import_data,
            timeout=30
        )
        
        print(f"📊 响应状态码: {response.status_code}")
        print(f"📊 响应头: {dict(response.headers)}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ 批量导入响应成功")
            print(f"📋 响应内容: {json.dumps(result, ensure_ascii=False, indent=2)}")
            
            # 检查导入结果
            data = result.get('data', {})
            success_count = data.get('success', 0)
            error_count = len(data.get('errors', []))
            
            if success_count > 0:
                print(f"✅ 导入成功: {success_count} 个学生")
            else:
                print(f"❌ 导入失败，错误数: {error_count}")
                for error in data.get('errors', []):
                    print(f"  - {error}")
            
            return success_count > 0
            
        else:
            print(f"❌ 批量导入请求失败: {response.status_code}")
            try:
                error_detail = response.json()
                print(f"📋 错误详情: {json.dumps(error_detail, ensure_ascii=False, indent=2)}")
            except:
                print(f"📋 错误文本: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ 批量导入请求异常: {e}")
        return False

def test_student_create_crud():
    """测试学生创建CRUD"""
    print("\n🧪 测试学生创建CRUD...")
    
    # 添加后端路径
    sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))
    
    try:
        from backend.database import get_db, engine
        from backend.crud import student_crud
        from backend.schemas import StudentCreate
        from sqlalchemy.orm import sessionmaker
        
        # 创建数据库会话
        SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
        db = SessionLocal()
        
        # 测试数据
        student_data = StudentCreate(
            real_name="CRUD测试学生",
            student_no="11011",
            gender="male",
            ethnicity="汉族",
            status="active"
        )
        
        print(f"📋 测试数据: {student_data}")
        
        # 创建学生
        new_student = student_crud.create_student(db, student_data)
        print(f"✅ 学生创建成功: ID={new_student.id}, 姓名={new_student.real_name}")
        
        db.close()
        return True
        
    except Exception as e:
        print(f"❌ CRUD测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_import_service_direct():
    """直接测试导入服务"""
    print("\n🔧 直接测试导入服务...")
    
    # 添加后端路径
    sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))
    
    try:
        # 导入服务
        exec(open('backend/import_service_corrected.py', encoding='utf-8').read())
        exec(open('backend/database_manager.py', encoding='utf-8').read())
        
        # 创建服务实例
        db_manager = DatabaseManager()
        import_service = ImportService(db_manager)
        
        # 测试数据
        test_data = [
            {"姓名": "直接测试学生", "学籍号": "11011", "性别": "男", "民族": "汉族"}
        ]
        
        print(f"📋 测试数据: {test_data}")
        
        # 执行导入
        result = import_service.import_students_from_data(test_data)
        
        print(f"📊 导入结果:")
        print(f"  - 总学生数: {result.total_students}")
        print(f"  - 导入成功: {result.imported_students}")
        print(f"  - 创建班级: {result.created_classes}")
        print(f"  - 成功状态: {result.success}")
        
        if result.errors:
            print(f"  - 错误: {result.errors}")
        
        return result.success and result.imported_students > 0
        
    except Exception as e:
        print(f"❌ 导入服务测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """主测试函数"""
    print("=" * 60)
    print("批量导入详细调试")
    print("=" * 60)
    
    tests = [
        ("API批量导入", test_batch_import_debug),
        ("CRUD学生创建", test_student_create_crud),
        ("导入服务直接测试", test_import_service_direct),
    ]
    
    results = {}
    
    for test_name, test_func in tests:
        print(f"\n{'='*20} {test_name} {'='*20}")
        try:
            results[test_name] = test_func()
            status = "✅ 通过" if results[test_name] else "❌ 失败"
            print(f"{status} {test_name}")
        except Exception as e:
            results[test_name] = False
            print(f"❌ {test_name} 异常: {e}")
    
    # 总结
    print("\n" + "=" * 60)
    print("调试结果总结:")
    print("=" * 60)
    
    for test_name, success in results.items():
        status = "✅" if success else "❌"
        print(f"{status} {test_name}: {'通过' if success else '失败'}")
    
    all_success = all(results.values())
    
    if all_success:
        print("\n🎉 所有测试通过！")
    else:
        print("\n⚠️  部分测试失败，需要进一步调试")
    
    return all_success

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)