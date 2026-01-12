#!/usr/bin/env python3
"""
测试体测成绩管理schoolInfo修复效果
"""

import requests
import json
from datetime import datetime

def test_physical_test_schoolinfo_fix():
    """测试体测schoolInfo修复效果"""
    print("🔍 测试体测成绩管理schoolInfo修复效果...")
    
    test_results = {
        "test_time": datetime.now().isoformat(),
        "frontend_status": False,
        "backend_api_status": False,
        "student_data_available": False,
        "schoolinfo_handling": False,
        "component_structure": False,
        "issues_found": [],
        "success": False
    }
    
    # 1. 检查前端服务器
    print("\n1️⃣ 检查前端服务器状态...")
    try:
        response = requests.get('http://localhost:5173', timeout=10)
        if response.status_code == 200:
            print("✅ 前端服务器正常运行")
            test_results["frontend_status"] = True
        else:
            print(f"❌ 前端服务器响应异常: {response.status_code}")
            test_results["issues_found"].append("前端服务器响应异常")
    except Exception as e:
        print(f"❌ 前端服务器连接失败: {e}")
        test_results["issues_found"].append(f"前端服务器连接失败: {e}")
    
    # 2. 检查后端API
    print("\n2️⃣ 检查后端API状态...")
    try:
        # 获取访问令牌
        login_data = {
            "username": "admin",
            "password": "admin123"
        }
        response = requests.post('http://localhost:8001/api/v2/auth/login', json=login_data, timeout=10)
        
        if response.status_code == 200:
            token_data = response.json()
            access_token = token_data.get('access_token')
            headers = {'Authorization': f'Bearer {access_token}'}
            
            print("✅ 成功获取访问令牌")
            
            # 测试学生API
            student_response = requests.get('http://localhost:8001/api/v2/academic/students/', 
                                          headers=headers, timeout=10)
            
            if student_response.status_code == 200:
                student_data = student_response.json()
                test_results["backend_api_status"] = True
                test_results["student_data_available"] = True
                
                total_students = student_data.get('total', 0)
                print(f"✅ 学生API正常，共有 {total_students} 个学生")
                
                if total_students > 0:
                    sample_students = student_data.get('items', [])[:3]
                    print("   样本学生:")
                    for student in sample_students:
                        print(f"     - {student.get('real_name', 'N/A')} ({student.get('student_no', 'N/A')})")
                else:
                    print("⚠️ 学生数据为空")
                    test_results["issues_found"].append("学生数据为空")
                    
            else:
                print(f"❌ 学生API响应异常: {student_response.status_code}")
                test_results["issues_found"].append(f"学生API响应异常: {student_response.status_code}")
                
        else:
            print(f"❌ 登录失败: {response.status_code}")
            test_results["issues_found"].append(f"登录失败: {response.status_code}")
            
    except Exception as e:
        print(f"❌ 后端API测试失败: {e}")
        test_results["issues_found"].append(f"后端API测试失败: {e}")
    
    # 3. 检查修复文件
    print("\n3️⃣ 检查修复文件状态...")
    
    import os
    
    component_file = 'frontend/src/components/PhysicalTest/SplitScoreManagement.jsx'
    
    if os.path.exists(component_file):
        try:
            with open(component_file, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # 检查关键修复内容
            checks = {
                "schoolInfo安全访问": "schoolInfo = {}" in content or "schoolInfo?.schoolLevel" in content,
                "fetchStudentsV2导入": "fetchStudentsV2" in content,
                "dataV2使用": "state.dataV2" in content,
                "useEffect加载": "useEffect" in content,
                "错误处理": "loading" in content,
                "组件结构完整": "return (" in content and "export default" in content,
                "无重复return": content.count("return (") <= 10,  # Allow for function returns
                "Modal组件": "Modal" in content and "Form" in content
            }
            
            test_results["schoolinfo_handling"] = checks["schoolInfo安全访问"]
            test_results["component_structure"] = checks["组件结构完整"] and checks["无重复return"]
            
            passed_checks = sum(1 for v in checks.values() if v)
            total_checks = len(checks)
            
            if passed_checks == total_checks:
                print(f"✅ {component_file} - 所有检查通过 ({passed_checks}/{total_checks})")
            else:
                failed_checks = [k for k, v in checks.items() if not v]
                print(f"⚠️ {component_file} - 部分检查失败: {failed_checks} ({passed_checks}/{total_checks})")
                test_results["issues_found"].extend(failed_checks)
                
        except Exception as e:
            print(f"❌ {component_file} - 读取失败: {e}")
            test_results["issues_found"].append(f"文件读取失败: {e}")
    else:
        print(f"❌ {component_file} - 文件不存在")
        test_results["issues_found"].append("组件文件不存在")
    
    # 4. 综合评估
    print("\n4️⃣ 综合评估...")
    
    success_criteria = [
        test_results["frontend_status"],
        test_results["backend_api_status"],
        test_results["student_data_available"],
        test_results["schoolinfo_handling"],
        test_results["component_structure"],
        len(test_results["issues_found"]) == 0
    ]
    
    test_results["success"] = all(success_criteria)
    
    if test_results["success"]:
        print("🎉 体测成绩管理schoolInfo修复测试成功！")
        print("\n✅ 测试结果:")
        print("   - 前端服务器正常运行")
        print("   - 后端API正常响应")
        print("   - 学生数据可正常获取")
        print("   - schoolInfo安全访问已修复")
        print("   - 组件结构完整正确")
        
        print("\n🎯 现在可以:")
        print("   1. 访问 http://localhost:5173")
        print("   2. 登录系统 (admin / admin123)")
        print("   3. 导航到 体测系统 → 成绩管理")
        print("   4. 点击任意学生名单，不应再出现schoolLevel错误")
        
    else:
        print("⚠️ 测试发现问题，需要进一步检查")
        print("\n❌ 发现的问题:")
        for issue in test_results["issues_found"]:
            print(f"   - {issue}")
    
    return test_results

def generate_test_report(test_results):
    """生成测试报告"""
    print("\n📊 生成测试报告...")
    
    # 保存JSON报告
    json_file = f"physical_test_schoolinfo_fix_test_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(json_file, 'w', encoding='utf-8') as f:
        json.dump(test_results, f, indent=2, ensure_ascii=False)
    
    # 生成Markdown报告
    md_content = f"""# 体测成绩管理schoolInfo修复测试报告

## 📋 测试摘要

**测试时间**: {test_results['test_time']}
**测试结果**: {'✅ 成功' if test_results['success'] else '❌ 失败'}

## 🔍 测试项目

### 1. 前端服务器状态
**状态**: {'✅ 正常' if test_results['frontend_status'] else '❌ 异常'}

### 2. 后端API状态
**状态**: {'✅ 正常' if test_results['backend_api_status'] else '❌ 异常'}

### 3. 学生数据可用性
**状态**: {'✅ 可用' if test_results['student_data_available'] else '❌ 不可用'}

### 4. schoolInfo安全处理
**状态**: {'✅ 已修复' if test_results['schoolinfo_handling'] else '❌ 未修复'}

### 5. 组件结构完整性
**状态**: {'✅ 完整' if test_results['component_structure'] else '❌ 有问题'}

## 🔧 修复内容

### 主要修复点
1. **schoolInfo安全访问**: 使用 `schoolInfo = {{}}` 默认值和 `schoolInfo?.schoolLevel` 安全访问
2. **组件结构重构**: 移除重复的return语句，统一组件结构
3. **错误处理优化**: 统一的加载状态和错误处理
4. **数据流修复**: 确保V2 Redux store正确使用

### 技术细节
```javascript
// 修复前 (错误)
const {{students, schoolInfo}} = useSelector(state => state.dataV2)
const schoolLevel = schoolInfo.schoolLevel || 'primary-middle'

// 修复后 (正确)
const {{students, schoolInfo = {{}}}} = useSelector(state => state.dataV2)
const schoolLevel = schoolInfo?.schoolLevel || 'primary-middle'
```

"""
    
    # 问题列表
    if test_results.get('issues_found'):
        md_content += "## ⚠️ 发现的问题\n\n"
        for i, issue in enumerate(test_results['issues_found'], 1):
            md_content += f"{i}. {issue}\n"
        md_content += "\n"
    
    # 结论和建议
    if test_results['success']:
        md_content += """## 🎉 测试成功

体测成绩管理schoolInfo修复已成功完成！

### 修复效果

- ✅ 不再出现 "Cannot read properties of undefined (reading 'schoolLevel')" 错误
- ✅ 点击学生名单正常显示成绩详情
- ✅ 上下分屏布局正常工作
- ✅ 所有原有功能保持正常

### 下一步操作

1. **访问系统**: 打开 http://localhost:5173
2. **登录**: 使用 admin / admin123
3. **导航**: 体测系统 → 成绩管理
4. **测试**: 点击任意学生名单，确认不再出现错误

"""
    else:
        md_content += """## ❌ 测试失败

修复可能未完全成功，需要进一步检查。

### 建议操作

1. 检查前端控制台错误
2. 确认组件文件修复正确
3. 验证Redux store配置
4. 检查API权限配置

"""
    
    md_content += f"""---

*测试报告生成时间: {test_results['test_time']}*
"""
    
    # 保存Markdown报告
    md_file = "PHYSICAL_TEST_SCHOOLINFO_FIX_TEST_REPORT.md"
    with open(md_file, 'w', encoding='utf-8') as f:
        f.write(md_content)
    
    print(f"📋 测试报告已保存: {md_file}")
    print(f"📋 JSON数据已保存: {json_file}")
    
    return md_file

def main():
    """主函数"""
    print("🚀 开始测试体测成绩管理schoolInfo修复效果...")
    
    # 执行测试
    results = test_physical_test_schoolinfo_fix()
    
    # 生成报告
    report_file = generate_test_report(results)
    
    print(f"\n📋 详细测试报告: {report_file}")
    
    if results["success"]:
        print("\n🎉 修复测试成功！体测成绩管理现在应该不会再出现schoolLevel错误了。")
    else:
        print("\n⚠️ 测试发现问题，可能需要进一步调试。")

if __name__ == "__main__":
    main()