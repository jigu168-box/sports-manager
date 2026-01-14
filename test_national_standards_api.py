#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试国家标准API接口
"""
import requests
import json

BASE_URL = "http://localhost:8000"

def test_get_all_items():
    """测试获取所有测试项目"""
    print("=" * 80)
    print("测试：获取所有测试项目")
    print("=" * 80)
    
    response = requests.get(f"{BASE_URL}/api/national-standards/items")
    print(f"状态码: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print(f"成功: {data['message']}")
        print(f"总项目数: {data['data']['total']}")
        print(f"版本ID: {data['data']['version_id']}")
        
        # 显示前3个项目
        if data['data']['items']:
            print("\n前3个项目:")
            for item in data['data']['items'][:3]:
                print(f"  - {item['grade']} {item['gender']} {item['item_name']} ({item['unit']})")
    else:
        print(f"失败: {response.text}")
    print()

def test_get_items_by_grade():
    """测试按年级筛选"""
    print("=" * 80)
    print("测试：按年级筛选（小学一年级）")
    print("=" * 80)
    
    response = requests.get(
        f"{BASE_URL}/api/national-standards/items",
        params={"grade": "小学一年级"}
    )
    print(f"状态码: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print(f"成功: {data['message']}")
        print(f"小学一年级项目数: {data['data']['total']}")
        
        # 按性别统计
        male_count = len([i for i in data['data']['items'] if i['gender'] == '男'])
        female_count = len([i for i in data['data']['items'] if i['gender'] == '女'])
        print(f"  男生: {male_count}项")
        print(f"  女生: {female_count}项")
        
        # 显示项目列表
        print("\n项目列表:")
        for item in data['data']['items']:
            print(f"  - {item['gender']} {item['item_name']} (权重:{item['weight']}%)")
    else:
        print(f"失败: {response.text}")
    print()

def test_get_items_by_grade_and_gender():
    """测试按年级和性别筛选"""
    print("=" * 80)
    print("测试：按年级和性别筛选（初中一年级 男生）")
    print("=" * 80)
    
    response = requests.get(
        f"{BASE_URL}/api/national-standards/items",
        params={"grade": "初中一年级", "gender": "男"}
    )
    print(f"状态码: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print(f"成功: {data['message']}")
        print(f"初中一年级男生项目数: {data['data']['total']}")
        
        print("\n项目详情:")
        for item in data['data']['items']:
            print(f"\n  {item['sort_order']}. {item['item_name']}")
            print(f"     编码: {item['item_code']}")
            print(f"     单位: {item['unit']}")
            print(f"     权重: {item['weight']}%")
            print(f"     测试方法: {item['test_method']}")
            
            # 显示评分标准
            criteria = item['scoring_criteria']
            if criteria:
                print(f"     评分标准:")
                if 'excellent' in criteria:
                    print(f"       优秀: {criteria['excellent']}")
                if 'good' in criteria:
                    print(f"       良好: {criteria['good']}")
                if 'pass' in criteria:
                    print(f"       及格: {criteria['pass']}")
    else:
        print(f"失败: {response.text}")
    print()

def test_get_statistics():
    """测试获取统计信息"""
    print("=" * 80)
    print("测试：获取统计信息")
    print("=" * 80)
    
    response = requests.get(f"{BASE_URL}/api/national-standards/statistics")
    print(f"状态码: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print(f"成功: {data['message']}")
        print(f"版本ID: {data['data']['version_id']}")
        
        print("\n各年级统计:")
        stats = data['data']['statistics']
        for grade in sorted(stats.keys()):
            stat = stats[grade]
            print(f"  {grade}: 总计{stat['total']}项 (男{stat['male']}项, 女{stat['female']}项)")
    else:
        print(f"失败: {response.text}")
    print()

def test_get_versions():
    """测试获取版本列表"""
    print("=" * 80)
    print("测试：获取版本列表")
    print("=" * 80)
    
    response = requests.get(f"{BASE_URL}/api/national-standards/versions")
    print(f"状态码: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print(f"成功: {data['message']}")
        print(f"版本总数: {data['data']['total']}")
        
        print("\n版本列表:")
        for version in data['data']['versions']:
            print(f"  - {version['version_name']} ({version['version_code']})")
            print(f"    状态: {version['status']}")
            print(f"    生效日期: {version['effective_date']}")
            print(f"    默认版本: {'是' if version['is_default'] else '否'}")
    else:
        print(f"失败: {response.text}")
    print()

if __name__ == "__main__":
    print("\n" + "=" * 80)
    print("国家标准API测试")
    print("=" * 80 + "\n")
    
    try:
        # 运行所有测试
        test_get_all_items()
        test_get_items_by_grade()
        test_get_items_by_grade_and_gender()
        test_get_statistics()
        test_get_versions()
        
        print("=" * 80)
        print("所有测试完成！")
        print("=" * 80)
    except requests.exceptions.ConnectionError:
        print("\n错误: 无法连接到服务器")
        print("请确保后端服务正在运行: python sports-api/main.py")
    except Exception as e:
        print(f"\n错误: {str(e)}")
