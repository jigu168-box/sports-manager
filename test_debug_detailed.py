#!/usr/bin/env python3
"""
详细测试调试端点
"""

import requests
import json

def test_debug_detailed():
    """详细测试调试端点"""
    try:
        response = requests.get("http://localhost:8001/api/v1/debug/school-info")
        if response.status_code == 200:
            data = response.json()
            print("🔍 详细数据库调试信息:")
            print(f"数据库URL: {data.get('database_url', 'unknown')}")
            print(f"当前目录: {data.get('current_directory', 'unknown')}")
            print(f"表存在: {data['table_exists']}")
            print(f"字段数量: {len(data['columns'])}")
            
            print("\n字段列表:")
            for col in data['columns']:
                print(f"  - {col['name']}: {col['type']}")
            
            if data['sample_data']:
                print(f"\n示例数据:")
                for key, value in data['sample_data'].items():
                    print(f"  {key}: {value}")
            
            if data['error']:
                print(f"\n错误: {data['error']}")
                
            # 检查关键字段
            column_names = [col['name'] for col in data['columns']]
            has_school_level = 'school_level' in column_names
            print(f"\nschool_level字段存在: {has_school_level}")
            
            return has_school_level
        else:
            print(f"请求失败: {response.status_code}")
            print(f"响应: {response.text}")
            return False
    except Exception as e:
        print(f"测试失败: {e}")
        return False

if __name__ == "__main__":
    test_debug_detailed()