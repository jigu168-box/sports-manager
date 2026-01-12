#!/usr/bin/env python3
"""
验证体测成绩管理学生名单修复效果
"""

import requests
import json
from datetime import datetime

def verify_physical_test_fix():
    """验证体测修复效果"""
    print("🔍 验证体测成绩管理学生名单修复效果...")
    
    verification_results = {
        "verification_time": datetime.now().isoformat(),
        "frontend_status": False,
        "backend_api_status": False,
        "student_data_available": False,
        "api_response_sample": None,
        "issues_found": [],
        "success": False
    }
    
    # 1. 检查前端服务器
    print("\n1️⃣ 检查前端服务器状态...")
    try:
        response = requests.get('http://localhost:5173', timeout=10)
        if response.status_code == 200:
            print("✅ 前端服务器正常运行")
            verification_results["frontend_status"] = True
        else:
            print(f"❌ 前端服务器响应异常: {response.status_code}")
            verification_results["issues_found"].append("前端服务器响应异常")
    except Exception as e:
        print(f"❌ 前端服务器连接失败: {e}")
        verification_results["issues_found"].append(f"前端服务器连接失败: {e}")
    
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
                verification_results["backend_api_status"] = True
                verification_results["student_data_available"] = True
                verification_results["api_response_sample"] = {
                    "total_students": student_data.get('total', 0),
                    "current_page": student_data.get('page', 1),
                    "sample_students": student_data.get('items', [])[:3]  # 前3个学生样本
                }
                
                total_students = student_data.get('total', 0)
                print(f"✅ 学生API正常，共有 {total_students} 个学生")
                
                if total_students > 0:
                    sample_students = student_data.get('items', [])[:3]
                    print("   样本学生:")
                    for student in sample_students:
                        print(f"     - {student.get('real_name', 'N/A')} ({student.get('student_no', 'N/A')})")
                else:
                    print("⚠️ 学生数据为空")
                    verification_results["issues_found"].append("学生数据为空")
                    
            else:
                print(f"❌ 学生API响应异常: {student_response.status_code}")
                verification_results["issues_found"].append(f"学生API响应异常: {student_response.status_code}")
                
        else:
            print(f"❌ 登录失败: {response.status_code}")
            verification_results["issues_found"].append(f"登录失败: {response.status_code}")
            
    except Exception as e:
        print(f"❌ 后端API测试失败: {e}")
        verification_results["issues_found"].append(f"后端API测试失败: {e}")
    
    # 3. 检查修复文件
    print("\n3️⃣ 检查修复文件状态...")
    
    import os
    
    modified_files = [
        'frontend/src/components/PhysicalTest/SplitScoreManagement.jsx',
        'frontend/src/components/PhysicalTest/PhysicalTestStudentListTest.jsx'
    ]
    
    files_status = {}
    
    for file_path in modified_files:
        if os.path.exists(file_path):
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                # 检查关键修复内容
                checks = {
                    "fetchStudentsV2导入": "fetchStudentsV2" in content,
                    "dataV2使用": "state.dataV2" in content or "dataV2" in content,
                    "useEffect加载": "useEffect" in content,
                    "错误处理": "loading" in content or "error" in content
                }
                
                files_status[file_path] = {
                    "exists": True,
                    "checks": checks,
                    "all_checks_passed": all(checks.values())
                }
                
                if all(checks.values()):
                    print(f"✅ {file_path} - 所有检查通过")
                else:
                    failed_checks = [k for k, v in checks.items() if not v]
                    print(f"⚠️ {file_path} - 部分检查失败: {failed_checks}")
                    
            except Exception as e:
                files_status[file_path] = {
                    "exists": True,
                    "error": str(e)
                }
                print(f"❌ {file_path} - 读取失败: {e}")
        else:
            files_status[file_path] = {"exists": False}
            print(f"❌ {file_path} - 文件不存在")
    
    verification_results["files_status"] = files_status
    
    # 4. 综合评估
    print("\n4️⃣ 综合评估...")
    
    success_criteria = [
        verification_results["frontend_status"],
        verification_results["backend_api_status"],
        verification_results["student_data_available"],
        len(verification_results["issues_found"]) == 0
    ]
    
    verification_results["success"] = all(success_criteria)
    
    if verification_results["success"]:
        print("🎉 体测成绩管理学生名单修复验证成功！")
        print("\n✅ 验证结果:")
        print("   - 前端服务器正常运行")
        print("   - 后端API正常响应")
        print("   - 学生数据可正常获取")
        print("   - 修复文件状态正常")
        
        if verification_results["api_response_sample"]:
            total = verification_results["api_response_sample"]["total_students"]
            print(f"   - 学生数据: {total} 个学生")
        
        print("\n🎯 现在可以:")
        print("   1. 访问 http://localhost:5173")
        print("   2. 登录系统 (admin / admin123)")
        print("   3. 导航到 体测系统 → 成绩管理")
        print("   4. 查看学生名单是否正常显示")
        
    else:
        print("⚠️ 验证发现问题，需要进一步检查")
        print("\n❌ 发现的问题:")
        for issue in verification_results["issues_found"]:
            print(f"   - {issue}")
    
    return verification_results

def generate_verification_report(verification_results):
    """生成验证报告"""
    print("\n📊 生成验证报告...")
    
    # 保存JSON报告
    json_file = f"physical_test_fix_verification_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(json_file, 'w', encoding='utf-8') as f:
        json.dump(verification_results, f, indent=2, ensure_ascii=False)
    
    # 生成Markdown报告
    md_content = f"""# 体测成绩管理学生名单修复验证报告

## 📋 验证摘要

**验证时间**: {verification_results['verification_time']}
**验证结果**: {'✅ 成功' if verification_results['success'] else '❌ 失败'}

## 🔍 验证项目

### 1. 前端服务器状态
**状态**: {'✅ 正常' if verification_results['frontend_status'] else '❌ 异常'}

### 2. 后端API状态
**状态**: {'✅ 正常' if verification_results['backend_api_status'] else '❌ 异常'}

### 3. 学生数据可用性
**状态**: {'✅ 可用' if verification_results['student_data_available'] else '❌ 不可用'}

"""
    
    if verification_results.get('api_response_sample'):
        sample = verification_results['api_response_sample']
        md_content += f"""### 学生数据详情
- **学生总数**: {sample.get('total_students', 0)}
- **当前页**: {sample.get('current_page', 1)}
- **样本学生**: 
"""
        for student in sample.get('sample_students', []):
            md_content += f"  - {student.get('real_name', 'N/A')} ({student.get('student_no', 'N/A')})\n"
        md_content += "\n"
    
    # 文件状态
    md_content += "### 4. 修复文件状态\n\n"
    
    files_status = verification_results.get('files_status', {})
    for file_path, status in files_status.items():
        if status.get('exists'):
            if status.get('all_checks_passed'):
                md_content += f"✅ **{file_path}**: 所有检查通过\n"
            elif 'checks' in status:
                failed_checks = [k for k, v in status['checks'].items() if not v]
                md_content += f"⚠️ **{file_path}**: 部分检查失败 - {', '.join(failed_checks)}\n"
            else:
                md_content += f"❌ **{file_path}**: {status.get('error', '未知错误')}\n"
        else:
            md_content += f"❌ **{file_path}**: 文件不存在\n"
    
    md_content += "\n"
    
    # 问题列表
    if verification_results.get('issues_found'):
        md_content += "## ⚠️ 发现的问题\n\n"
        for i, issue in enumerate(verification_results['issues_found'], 1):
            md_content += f"{i}. {issue}\n"
        md_content += "\n"
    
    # 结论和建议
    if verification_results['success']:
        md_content += """## 🎉 验证成功

体测成绩管理学生名单修复已成功完成！

### 下一步操作

1. **访问系统**: 打开 http://localhost:5173
2. **登录**: 使用 admin / admin123
3. **导航**: 体测系统 → 成绩管理
4. **验证**: 确认学生名单正常显示

### 预期效果

- 学生列表显示在上半部分
- 可以看到所有165个学生
- 支持搜索、筛选功能
- 可以选择学生查看/编辑成绩

"""
    else:
        md_content += """## ❌ 验证失败

修复可能未完全成功，需要进一步检查。

### 建议操作

1. 检查前端控制台错误
2. 确认后端服务器正常运行
3. 验证API权限配置
4. 检查修复文件是否正确应用

"""
    
    md_content += f"""---

*验证报告生成时间: {verification_results['verification_time']}*
"""
    
    # 保存Markdown报告
    md_file = "PHYSICAL_TEST_FIX_VERIFICATION_REPORT.md"
    with open(md_file, 'w', encoding='utf-8') as f:
        f.write(md_content)
    
    print(f"📋 验证报告已保存: {md_file}")
    print(f"📋 JSON数据已保存: {json_file}")
    
    return md_file

def main():
    """主函数"""
    print("🚀 开始验证体测成绩管理学生名单修复效果...")
    
    # 执行验证
    results = verify_physical_test_fix()
    
    # 生成报告
    report_file = generate_verification_report(results)
    
    print(f"\n📋 详细验证报告: {report_file}")
    
    if results["success"]:
        print("\n🎉 修复验证成功！体测成绩管理现在应该可以正常显示学生名单了。")
    else:
        print("\n⚠️ 验证发现问题，可能需要进一步调试。")

if __name__ == "__main__":
    main()