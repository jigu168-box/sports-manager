#!/usr/bin/env python3
"""
测试异步导入系统
验证任务管理器、进度跟踪和异步导入功能
"""

import sys
import os
import time
import requests
import json
from pathlib import Path

# 添加backend目录到路径
backend_dir = Path(__file__).parent / "backend"
sys.path.insert(0, str(backend_dir))

def test_task_manager():
    """测试任务管理器"""
    print("🧪 测试任务管理器")
    print("=" * 40)
    
    try:
        from task_manager import TaskManager, ImportStage, create_import_task, get_task_status, update_import_progress
        
        # 创建任务
        task_id = create_import_task()
        print(f"✅ 创建任务成功: {task_id}")
        
        # 更新进度
        stages = [
            (ImportStage.PARSING, 100, 100, "解析完成"),
            (ImportStage.VALIDATING, 50, 100, "验证中..."),
            (ImportStage.PROCESSING_STUDENTS, 30, 100, "处理学生信息"),
            (ImportStage.CREATING_CLASSES, 5, 10, "创建班级"),
            (ImportStage.BUILDING_RELATIONS, 80, 100, "建立关联"),
            (ImportStage.FINALIZING, 1, 1, "完成导入")
        ]
        
        for stage, current, total, message in stages:
            update_import_progress(task_id, stage, current, total, message)
            time.sleep(0.5)  # 模拟处理时间
        
        # 获取最终状态
        final_status = get_task_status(task_id)
        print(f"✅ 最终状态: {final_status['status']}")
        print(f"✅ 最终进度: {final_status['progress']['percentage']}%")
        
        return True
        
    except Exception as e:
        print(f"❌ 任务管理器测试失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

def test_async_import_api():
    """测试异步导入API"""
    print("\n🧪 测试异步导入API")
    print("=" * 40)
    
    # API配置
    base_url = "http://localhost:8000"
    
    # 1. 登录获取token
    print("🔐 步骤1: 用户登录")
    login_data = {
        "username": "admin",
        "password": "admin123"
    }
    
    try:
        login_response = requests.post(f"{base_url}/auth/login", json=login_data)
        if login_response.status_code == 200:
            token = login_response.json()["access_token"]
            headers = {"Authorization": f"Bearer {token}"}
            print("✅ 登录成功")
        else:
            print(f"❌ 登录失败: {login_response.status_code}")
            return False
    except Exception as e:
        print(f"❌ 登录请求异常: {str(e)}")
        return False
    
    # 2. 提交异步导入任务
    print("\n📥 步骤2: 提交异步导入任务")
    
    # 测试数据
    test_students = [
        {
            "姓名": "张三",
            "学籍号": "G11010619900101001X",
            "性别": "男",
            "民族": "汉族",
            "班级编号": "11011"
        },
        {
            "姓名": "李四", 
            "学籍号": "G44030219950215002X",
            "性别": "女",
            "民族": "汉族",
            "班级编号": "11011"
        },
        {
            "姓名": "王五",
            "学籍号": "G32010219881010001X",
            "性别": "男",
            "民族": "汉族",
            "班级编号": "12011"
        }
    ]
    
    import_data = {
        "students": test_students,
        "mode": "replace",
        "auto_create_classes": True
    }
    
    try:
        import_response = requests.post(
            f"{base_url}/api/v2/students/batch-import",
            json=import_data,
            headers=headers
        )
        
        if import_response.status_code == 200:
            result = import_response.json()
            task_id = result.get('task_id')
            print(f"✅ 异步任务创建成功: {task_id}")
            
            if not task_id:
                print("❌ 未获取到任务ID")
                return False
                
        else:
            print(f"❌ 导入任务创建失败: {import_response.status_code}")
            print(f"响应: {import_response.text}")
            return False
            
    except Exception as e:
        print(f"❌ 导入请求异常: {str(e)}")
        return False
    
    # 3. 轮询任务状态
    print(f"\n🔍 步骤3: 轮询任务状态 (任务ID: {task_id})")
    
    max_polls = 60  # 最多轮询60次 (60秒)
    poll_interval = 1  # 每秒轮询一次
    
    for i in range(max_polls):
        try:
            status_response = requests.get(
                f"{base_url}/api/v2/students/import-status/{task_id}",
                headers=headers
            )
            
            if status_response.status_code == 200:
                status_data = status_response.json()['data']
                
                print(f"📊 轮询 {i+1}: 状态={status_data['status']}")
                
                if status_data.get('progress'):
                    progress = status_data['progress']
                    print(f"    进度: {progress['percentage']}% - {progress['stage_name']}")
                    print(f"    消息: {progress['message']}")
                
                if status_data['status'] == 'completed':
                    print("🎉 任务完成!")
                    result = status_data.get('result', {})
                    print(f"    成功: {result.get('success', 0)}")
                    print(f"    更新: {result.get('updated', 0)}")
                    print(f"    跳过: {result.get('skipped', 0)}")
                    print(f"    错误: {len(result.get('errors', []))}")
                    return True
                    
                elif status_data['status'] == 'failed':
                    print(f"❌ 任务失败: {status_data.get('error', '未知错误')}")
                    return False
                
            else:
                print(f"⚠️  获取状态失败: {status_response.status_code}")
            
            time.sleep(poll_interval)
            
        except Exception as e:
            print(f"⚠️  轮询异常: {str(e)}")
            time.sleep(poll_interval)
    
    print("⏰ 轮询超时，任务可能仍在进行中")
    return False

def test_backend_functions():
    """测试后端函数"""
    print("\n🔧 测试后端函数")
    print("=" * 40)
    
    try:
        # 测试数据格式化函数
        from routes.v2.academic.students import format_student_data_fast
        
        test_data = {
            "姓名": "测试学生",
            "学籍号": "G11010619900101001X",
            "性别": "男",
            "民族": "汉族",
            "班级编号": "11011"
        }
        
        print(f"输入数据: {test_data}")
        
        result = format_student_data_fast(test_data)
        print(f"格式化结果: {result}")
        
        # 检查关键字段
        expected_fields = ['real_name', 'student_no', 'gender', 'ethnicity', 'class_code', 'id_card']
        missing_fields = [field for field in expected_fields if field not in result]
        
        if missing_fields:
            print(f"❌ 缺少字段: {missing_fields}")
            return False
        else:
            print("✅ 所有必要字段都已填充")
            return True
            
    except Exception as e:
        print(f"❌ 后端函数测试失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """主测试函数"""
    print("🚀 异步导入系统测试")
    print("=" * 60)
    
    # 测试结果
    results = {
        "task_manager": False,
        "backend_functions": False,
        "async_api": False
    }
    
    # 1. 测试任务管理器
    results["task_manager"] = test_task_manager()
    
    # 2. 测试后端函数
    results["backend_functions"] = test_backend_functions()
    
    # 3. 测试异步API（需要后端运行）
    try:
        results["async_api"] = test_async_import_api()
    except Exception as e:
        print(f"⚠️  API测试跳过（后端可能未运行）: {str(e)}")
    
    # 输出测试结果
    print(f"\n📊 测试结果汇总")
    print("=" * 60)
    
    for test_name, success in results.items():
        status = "✅ 通过" if success else "❌ 失败"
        print(f"{test_name:20}: {status}")
    
    total_tests = len(results)
    passed_tests = sum(results.values())
    success_rate = (passed_tests / total_tests) * 100
    
    print(f"\n总计: {passed_tests}/{total_tests} 通过 ({success_rate:.1f}%)")
    
    if passed_tests == total_tests:
        print("🎉 所有测试通过！异步导入系统正常工作")
    else:
        print("⚠️  部分测试失败，请检查相关功能")

if __name__ == "__main__":
    main()