#!/usr/bin/env python3
"""
调试统计API数据结构
检查statusStats字段是否正确返回
"""

import requests
import json

def test_statistics_api():
    """测试统计API"""
    url = "http://localhost:8000/api/v2/academic/students/statistics"
    
    try:
        response = requests.get(url)
        print(f"状态码: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print("统计API返回数据:")
            print(json.dumps(data, indent=2, ensure_ascii=False))
            
            # 检查关键字段
            if 'data' in data:
                stats = data['data']
                print("\n=== 关键字段检查 ===")
                print(f"总数: {stats.get('total', 'MISSING')}")
                print(f"年级统计: {stats.get('gradeStats', 'MISSING')}")
                print(f"班级统计: {stats.get('classStats', 'MISSING')}")
                print(f"性别统计: {stats.get('genderStats', 'MISSING')}")
                print(f"民族统计: {stats.get('ethnicityStats', 'MISSING')}")
                print(f"状态统计: {stats.get('statusStats', 'MISSING')}")
                
                # 特别检查statusStats
                status_stats = stats.get('statusStats', {})
                print(f"\n=== 状态统计详情 ===")
                print(f"active: {status_stats.get('active', 'MISSING')}")
                print(f"inactive: {status_stats.get('inactive', 'MISSING')}")
                
        else:
            print(f"错误响应: {response.text}")
            
    except Exception as e:
        print(f"请求失败: {e}")

if __name__ == "__main__":
    test_statistics_api()