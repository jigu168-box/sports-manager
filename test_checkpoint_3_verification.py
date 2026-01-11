#!/usr/bin/env python3
# 检查点 3 - 验证核心导入功能

import sys

def run_all_import_tests():
    """运行所有导入相关的测试"""
    print("=" * 70)
    print("检查点 3 - 验证核心导入功能")
    print("=" * 70)
    
    test_results = {}
    
    # 测试 1: 学籍号解析器基本功能
    print("\n1. 验证学籍号解析器基本功能...")
    try:
        import subprocess
        result = subprocess.run([sys.executable, "test_parser_direct.py"], 
                              capture_output=True, text=True, encoding='utf-8')
        if result.returncode == 0:
            print("✅ 学籍号解析器基本功能测试通过")
            test_results['parser_basic'] = True
        else:
            print("❌ 学籍号解析器基本功能测试失败")
            print(result.stdout)
            print(result.stderr)
            test_results['parser_basic'] = False
    except Exception as e:
        print(f"❌ 学籍号解析器基本功能测试异常: {e}")
        test_results['parser_basic'] = False
    
    # 测试 2: 班级自动创建功能
    print("\n2. 验证班级自动创建功能...")
    try:
        result = subprocess.run([sys.executable, "test_complete_import_service.py"], 
                              capture_output=True, text=True, encoding='utf-8')
        if result.returncode == 0:
            print("✅ 班级自动创建功能测试通过")
            test_results['class_creation'] = True
        else:
            print("❌ 班级自动创建功能测试失败")
            print(result.stdout)
            print(result.stderr)
            test_results['class_creation'] = False
    except Exception as e:
        print(f"❌ 班级自动创建功能测试异常: {e}")
        test_results['class_creation'] = False
    
    # 测试 3: 导入服务属性测试
    print("\n3. 验证导入服务属性测试...")
    try:
        result = subprocess.run([sys.executable, "test_import_properties_simple.py"], 
                              capture_output=True, text=True, encoding='utf-8')
        if result.returncode == 0:
            print("✅ 导入服务属性测试通过")
            test_results['import_properties'] = True
        else:
            print("❌ 导入服务属性测试失败")
            print(result.stdout)
            print(result.stderr)
            test_results['import_properties'] = False
    except Exception as e:
        print(f"❌ 导入服务属性测试异常: {e}")
        test_results['import_properties'] = False
    
    # 汇总结果
    print("\n" + "=" * 70)
    print("检查点 3 验证结果汇总")
    print("=" * 70)
    
    passed_tests = sum(1 for result in test_results.values() if result)
    total_tests = len(test_results)
    
    for test_name, result in test_results.items():
        status = "✅ 通过" if result else "❌ 失败"
        print(f"  {test_name}: {status}")
    
    print(f"\n总体结果: {passed_tests}/{total_tests} 测试通过")
    
    if passed_tests == total_tests:
        print("\n🎉 检查点 3 验证成功！核心导入功能完整且正确。")
        print("\n核心导入功能包括:")
        print("  ✅ 学籍号解析器 - 支持多种格式，正确提取年级班级信息")
        print("  ✅ 班级自动创建 - 根据学生数据自动创建和管理班级")
        print("  ✅ 导入数据完整性 - 确保有效数据被正确导入")
        print("  ✅ 错误处理机制 - 安全处理无效数据和异常情况")
        print("  ✅ 属性测试覆盖 - 验证通用正确性属性")
        
        print("\n可以继续进行下一阶段的开发。")
        return True
    else:
        print(f"\n⚠️  检查点 3 验证失败！{total_tests - passed_tests} 个测试未通过。")
        print("\n需要修复失败的测试后才能继续。")
        return False

def verify_implementation_completeness():
    """验证实现的完整性"""
    print("\n验证实现完整性...")
    
    required_files = [
        "backend/import_service.py",
        "backend/database_manager.py",
        "test_parser_direct.py",
        "test_complete_import_service.py",
        "test_import_properties_simple.py"
    ]
    
    missing_files = []
    for file_path in required_files:
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
                if len(content.strip()) == 0:
                    missing_files.append(f"{file_path} (空文件)")
        except FileNotFoundError:
            missing_files.append(f"{file_path} (文件不存在)")
        except Exception as e:
            missing_files.append(f"{file_path} (读取错误: {e})")
    
    if missing_files:
        print("❌ 发现缺失或有问题的文件:")
        for file in missing_files:
            print(f"  - {file}")
        return False
    else:
        print("✅ 所有必需文件都存在且有内容")
        return True

def main():
    """主函数"""
    print("开始检查点 3 验证...")
    
    # 首先验证文件完整性
    if not verify_implementation_completeness():
        print("\n❌ 实现不完整，无法进行功能验证")
        return False
    
    # 运行功能测试
    success = run_all_import_tests()
    
    if success:
        print("\n" + "=" * 70)
        print("✅ 检查点 3 验证完成 - 核心导入功能已就绪")
        print("=" * 70)
        print("\n下一步可以继续实现:")
        print("  4. 显示服务实现")
        print("  5. 数据验证器实现")
        print("  6. 备份管理器实现")
        print("  等等...")
    
    return success

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)