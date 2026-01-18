#!/usr/bin/env python3
"""
测试API是否返回scoring_table
"""
import requests
import json

# 测试API
url = "http://localhost:8000/api/national-standards/items"
params = {
    "grade": "小学一年级",
    "gender": "男"
}

print("=== 测试API返回格式 ===\n")
print(f"请求URL: {url}")
print(f"参数: {params}\n")

try:
    response = requests.get(url, params=params)
    print(f"状态码: {response.status_code}\n")
    
    if response.status_code == 200:
        data = response.json()
        
        if data.get('success'):
            items = data.get('data', {}).get('items', [])
            print(f"返回项目数: {len(items)}\n")
            
            # 查找肺活量项目
            vital_capacity = None
            for item in items:
                if item['item_code'] == 'vital_capacity':
                    vital_capacity = item
                    break
            
            if vital_capacity:
                print("=== 肺活量项目 ===")
                print(f"项目名称: {vital_capacity['item_name']}")
                print(f"年级: {vital_capacity['grade']}")
                print(f"性别: {vital_capacity['gender']}")
                
                # 检查是否有scoring_table字段
                if 'scoring_table' in vital_capacity:
                    print("\n✓ 找到 scoring_table 字段")
                    scoring_table = vital_capacity['scoring_table']
                    print(f"类型: {type(scoring_table)}")
                    
                    if isinstance(scoring_table, dict):
                        print("\n评分表（前5个档位）:")
                        sorted_scores = sorted([int(k) for k in scoring_table.keys()], reverse=True)
                        for score in sorted_scores[:5]:
                            print(f"  {score}分: {scoring_table[str(score)]}")
                        
                        # 测试陈一凡的成绩
                        print("\n=== 测试陈一凡（1712ml）===")
                        value = 1712
                        calculated_score = None
                        for score in sorted_scores:
                            threshold = float(scoring_table[str(score)])
                            if value >= threshold:
                                calculated_score = score
                                print(f"应该得分: {calculated_score}分 (≥{threshold})")
                                break
                    else:
                        print(f"scoring_table不是字典: {scoring_table}")
                
                # 检查是否有旧的scoring_criteria字段
                if 'scoring_criteria' in vital_capacity:
                    print("\n✗ 还有旧的 scoring_criteria 字段")
                    print(f"内容: {vital_capacity['scoring_criteria']}")
                
                if 'scoring_table' not in vital_capacity and 'scoring_criteria' not in vital_capacity:
                    print("\n✗ 既没有 scoring_table 也没有 scoring_criteria")
            else:
                print("未找到肺活量项目")
        else:
            print(f"API返回失败: {data.get('message')}")
    else:
        print(f"HTTP错误: {response.text}")
        
except requests.exceptions.ConnectionError:
    print("✗ 无法连接到API服务器")
    print("请确保后端服务正在运行: python -m uvicorn main:app --host 0.0.0.0 --port 8000")
except Exception as e:
    print(f"✗ 错误: {e}")
