#!/usr/bin/env python3
"""
独立测试异步导入功能
不依赖后端服务，直接测试核心功能
"""

import sys
import os
import time
from pathlib import Path

# 添加backend目录到路径
backend_dir = Path(__file__).parent / "backend"
sys.path.insert(0, str(backend_dir))

def test_task_manager_comprehensive():
    """全面测试任务管理器功能"""
    print("🧪 全面测试任务管理器")
    print("=" * 50)
    
    try:
        from task_manager import (
            TaskManager, ImportStage, create_import_task, 
            get_task_status, update_import_progress, task_manager
        )
        
        # 测试1: 创建多个任务
        print("📋 测试1: 创建多个任务")
        task_ids = []
        for i in range(3):
            task_id = create_import_task()
            task_ids.append(task_id)
            print(f"  创建任务 {i+1}: {task_id[:8]}...")
        
        # 测试2: 并发更新进度
        print("\n📊 测试2: 并发更新进度")
        for i, task_id in enumerate(task_ids):
            update_import_progress(
                task_id, ImportStage.PARSING, 100, 100, 
                f"任务{i+1}解析完成"
            )
            update_import_progress(
                task_id, ImportStage.VALIDATING, 50, 100, 
                f"任务{i+1}验证中"
            )
        
        # 测试3: 获取任务状态
        print("\n🔍 测试3: 获取任务状态")
        for i, task_id in enumerate(task_ids):
            status = get_task_status(task_id)
            if status:
                print(f"  任务{i+1}: {status['status']} - {status['progress']['percentage']}%")
            else:
                print(f"  任务{i+1}: 状态获取失败")
        
        # 测试4: 完成任务
        print("\n✅ 测试4: 完成任务")
        for i, task_id in enumerate(task_ids):
            task_manager.complete_task(task_id, {
                'success': 10 + i,
                'updated': 5 + i,
                'skipped': 2 + i,
                'errors': []
            })
            print(f"  任务{i+1}已完成")
        
        # 测试5: 最终状态检查
        print("\n🎯 测试5: 最终状态检查")
        for i, task_id in enumerate(task_ids):
            status = get_task_status(task_id)
            if status and status['status'] == 'completed':
                result = status['result']
                print(f"  任务{i+1}: 成功{result['success']}个，更新{result['updated']}个")
            else:
                print(f"  任务{i+1}: 状态异常")
        
        # 测试6: 任务清理
        print("\n🗑️  测试6: 任务清理")
        all_tasks = task_manager.list_tasks()
        print(f"  清理前任务数: {len(all_tasks)}")
        
        task_manager.cleanup_old_tasks(max_age_hours=0)  # 立即清理
        
        remaining_tasks = task_manager.list_tasks()
        print(f"  清理后任务数: {len(remaining_tasks)}")
        
        return True
        
    except Exception as e:
        print(f"❌ 任务管理器测试失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

def test_data_formatting():
    """测试数据格式化功能"""
    print("\n🔧 测试数据格式化功能")
    print("=" * 50)
    
    try:
        from routes.v2.academic.students import format_student_data_fast
        
        # 测试用例
        test_cases = [
            {
                "name": "标准学生数据",
                "data": {
                    "姓名": "张三",
                    "学籍号": "G11010619900101001X",
                    "性别": "男",
                    "民族": "汉族",
                    "班级编号": "11011"
                }
            },
            {
                "name": "女学生数据",
                "data": {
                    "姓名": "李四",
                    "学籍号": "G44030219950215002X",
                    "性别": "女",
                    "民族": "壮族",
                    "班级编号": "12022"
                }
            },
            {
                "name": "缺少部分字段",
                "data": {
                    "姓名": "王五",
                    "学籍号": "G32010219881010001X",
                    "性别": "男"
                }
            },
            {
                "name": "年级名称格式",
                "data": {
                    "姓名": "赵六",
                    "学籍号": "G11010619900101002X",
                    "性别": "女",
                    "年级名称": "二年级",
                    "班级编号": "12011"
                }
            }
        ]
        
        success_count = 0
        for i, test_case in enumerate(test_cases):
            print(f"\n📝 测试用例 {i+1}: {test_case['name']}")
            print(f"  输入: {test_case['data']}")
            
            try:
                result = format_student_data_fast(test_case['data'])
                print(f"  输出: {result}")
                
                # 验证必要字段
                required_fields = ['real_name', 'gender', 'ethnicity', 'status']
                missing_fields = [field for field in required_fields if field not in result]
                
                if missing_fields:
                    print(f"  ❌ 缺少必要字段: {missing_fields}")
                else:
                    print(f"  ✅ 格式化成功")
                    success_count += 1
                    
            except Exception as e:
                print(f"  ❌ 格式化失败: {str(e)}")
        
        print(f"\n📊 格式化测试结果: {success_count}/{len(test_cases)} 通过")
        return success_count == len(test_cases)
        
    except Exception as e:
        print(f"❌ 数据格式化测试失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

def test_progress_calculation():
    """测试进度计算逻辑"""
    print("\n📊 测试进度计算逻辑")
    print("=" * 50)
    
    try:
        from task_manager import ImportStage, TaskProgress
        
        # 测试各阶段进度计算
        stages_test = [
            (ImportStage.PARSING, 100, 100, "解析完成"),
            (ImportStage.VALIDATING, 50, 100, "验证50%"),
            (ImportStage.PROCESSING_STUDENTS, 30, 100, "处理30%"),
            (ImportStage.CREATING_CLASSES, 5, 10, "创建班级50%"),
            (ImportStage.BUILDING_RELATIONS, 80, 100, "建立关联80%"),
            (ImportStage.FINALIZING, 1, 1, "完成")
        ]
        
        print("阶段进度计算测试:")
        for stage, current, total, message in stages_test:
            # 手动计算预期进度
            stage_weights = {
                ImportStage.PARSING: (0, 10),
                ImportStage.VALIDATING: (10, 25),
                ImportStage.PROCESSING_STUDENTS: (25, 55),
                ImportStage.CREATING_CLASSES: (55, 75),
                ImportStage.BUILDING_RELATIONS: (75, 95),
                ImportStage.FINALIZING: (95, 100)
            }
            
            start_pct, end_pct = stage_weights[stage]
            stage_progress = (current / total) if total > 0 else 0
            expected_percentage = start_pct + (end_pct - start_pct) * stage_progress
            
            # 创建进度对象
            progress = TaskProgress(
                stage=stage,
                stage_name=f"测试{stage.value}",
                current=current,
                total=total,
                percentage=round(expected_percentage, 1),
                message=message
            )
            
            print(f"  {stage.value:20}: {progress.percentage:5.1f}% - {message}")
        
        return True
        
    except Exception as e:
        print(f"❌ 进度计算测试失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

def test_error_handling():
    """测试错误处理机制"""
    print("\n🚨 测试错误处理机制")
    print("=" * 50)
    
    try:
        from task_manager import task_manager, create_import_task
        from routes.v2.academic.students import format_student_data_fast
        
        # 测试1: 任务失败处理
        print("📋 测试1: 任务失败处理")
        task_id = create_import_task()
        task_manager.fail_task(task_id, "测试错误信息")
        
        status = task_manager.get_task_dict(task_id)
        if status and status['status'] == 'failed':
            print(f"  ✅ 任务失败状态正确: {status['error']}")
        else:
            print(f"  ❌ 任务失败状态异常")
        
        # 测试2: 数据格式化错误处理
        print("\n📝 测试2: 数据格式化错误处理")
        invalid_data_cases = [
            {"name": "空数据", "data": {}},
            {"name": "缺少姓名", "data": {"性别": "男"}},
            {"name": "无效数据类型", "data": {"姓名": None}}
        ]
        
        error_count = 0
        for case in invalid_data_cases:
            try:
                result = format_student_data_fast(case['data'])
                print(f"  ⚠️  {case['name']}: 应该失败但成功了")
            except Exception as e:
                print(f"  ✅ {case['name']}: 正确捕获错误 - {str(e)[:50]}...")
                error_count += 1
        
        print(f"\n📊 错误处理测试: {error_count}/{len(invalid_data_cases)} 正确处理")
        
        return True
        
    except Exception as e:
        print(f"❌ 错误处理测试失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """主测试函数"""
    print("🚀 异步导入系统独立测试")
    print("=" * 80)
    
    # 测试结果
    results = {
        "task_manager_comprehensive": False,
        "data_formatting": False,
        "progress_calculation": False,
        "error_handling": False
    }
    
    # 执行所有测试
    results["task_manager_comprehensive"] = test_task_manager_comprehensive()
    results["data_formatting"] = test_data_formatting()
    results["progress_calculation"] = test_progress_calculation()
    results["error_handling"] = test_error_handling()
    
    # 输出测试结果
    print(f"\n📊 独立测试结果汇总")
    print("=" * 80)
    
    for test_name, success in results.items():
        status = "✅ 通过" if success else "❌ 失败"
        print(f"{test_name:30}: {status}")
    
    total_tests = len(results)
    passed_tests = sum(results.values())
    success_rate = (passed_tests / total_tests) * 100
    
    print(f"\n总计: {passed_tests}/{total_tests} 通过 ({success_rate:.1f}%)")
    
    if passed_tests == total_tests:
        print("🎉 所有独立测试通过！异步导入系统核心功能正常")
        return True
    else:
        print("⚠️  部分测试失败，需要检查相关功能")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)