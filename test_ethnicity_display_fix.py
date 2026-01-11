#!/usr/bin/env python3
"""
测试民族代码显示修复
"""

import requests
import json

def test_ethnicity_display():
    """测试民族代码显示修复"""
    
    print("=" * 80)
    print("测试民族代码显示修复")
    print("=" * 80)
    
    base_url = "http://localhost:8001/api/v2/academic/students"
    
    try:
        # 测试统计API中的民族统计
        print("\n【测试统计API中的民族统计】")
        print("-" * 40)
        
        response = requests.get(f"{base_url}/statistics")
        if response.status_code == 200:
            stats = response.json()
            if stats.get('success'):
                ethnicity_stats = stats['data']['ethnicityStats']
                
                print("民族统计结果:")
                for ethnicity, count in sorted(ethnicity_stats.items(), key=lambda x: x[1], reverse=True):
                    print(f"  {ethnicity}: {count}人")
                
                # 检查是否还有数字编码
                numeric_ethnicities = [e for e in ethnicity_stats.keys() if e.isdigit()]
                if numeric_ethnicities:
                    print(f"\n❌ 仍有数字编码的民族: {numeric_ethnicities}")
                else:
                    print(f"\n✅ 所有民族都已转换为中文名称")
                
                # 验证特定民族
                expected_ethnicities = ['汉族', '满族', '回族', '蒙古族', '侗族', '土家族', '瑶族', '朝鲜族', '仡佬族']
                found_ethnicities = list(ethnicity_stats.keys())
                
                print(f"\n预期民族验证:")
                for ethnicity in expected_ethnicities:
                    if ethnicity in found_ethnicities:
                        count = ethnicity_stats[ethnicity]
                        print(f"  ✅ {ethnicity}: {count}人")
                    else:
                        print(f"  ❌ 缺少民族: {ethnicity}")
        
        # 测试学生列表API中的民族显示
        print("\n【测试学生列表API中的民族显示】")
        print("-" * 40)
        
        response = requests.get(f"{base_url}?page=1&page_size=20")
        if response.status_code == 200:
            data = response.json()
            students = data['items']
            
            print("学生民族显示样例:")
            ethnicity_samples = {}
            for student in students:
                ethnicity = student.get('ethnicity', '未知')
                if ethnicity not in ethnicity_samples:
                    ethnicity_samples[ethnicity] = student['real_name']
                
                if len(ethnicity_samples) >= 5:  # 只显示前5个不同的民族
                    break
            
            for ethnicity, student_name in ethnicity_samples.items():
                is_chinese = any('\u4e00' <= char <= '\u9fff' for char in ethnicity)
                status = "✅" if is_chinese else "❌"
                print(f"  {status} {student_name}: {ethnicity}")
        
        # 测试民族过滤功能
        print("\n【测试民族过滤功能】")
        print("-" * 40)
        
        # 测试满族过滤（应该有46人）
        response = requests.get(f"{base_url}?ethnicity=满族&page_size=5")
        if response.status_code == 200:
            data = response.json()
            print(f"满族过滤测试: 找到{data['total']}个学生")
            
            if data['total'] == 46:
                print("✅ 满族过滤结果正确")
                
                # 验证返回的学生确实是满族
                all_manchu = all(student['ethnicity'] == '满族' for student in data['items'])
                if all_manchu:
                    print("✅ 返回的学生民族信息正确")
                else:
                    print("❌ 返回的学生民族信息有误")
            else:
                print(f"❌ 满族过滤结果错误，预期46人，实际{data['total']}人")
        
        # 测试汉族过滤（应该有740人）
        response = requests.get(f"{base_url}?ethnicity=汉族&page_size=5")
        if response.status_code == 200:
            data = response.json()
            print(f"汉族过滤测试: 找到{data['total']}个学生")
            
            if data['total'] == 740:
                print("✅ 汉族过滤结果正确")
            else:
                print(f"❌ 汉族过滤结果错误，预期740人，实际{data['total']}人")
    
    except requests.exceptions.ConnectionError:
        print("❌ 无法连接到后端服务，请确保后端正在运行")
        return False
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        return False
    
    print("\n" + "=" * 80)
    print("民族代码显示测试完成！")
    print("=" * 80)
    
    return True

if __name__ == "__main__":
    test_ethnicity_display()