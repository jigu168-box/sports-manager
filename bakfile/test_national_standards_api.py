"""测试国家标准API"""
import requests
import json

base_url = "http://localhost:8000"

print("=" * 70)
print("测试国家标准API")
print("=" * 70)

# 测试获取小学一年级男生的标准
print("\n1. 测试获取小学一年级男生的标准")
print("-" * 70)

url = f"{base_url}/api/national-standards/standards"
params = {
    "version_id": 2,
    "grade": "小学一年级",
    "gender": "男"
}

try:
    response = requests.get(url, params=params)
    print(f"状态码: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print(f"\n返回数据类型: {type(data)}")
        
        if isinstance(data, list):
            print(f"返回记录数: {len(data)}")
            
            if len(data) > 0:
                print("\n前3条记录:")
                for i, item in enumerate(data[:3], 1):
                    print(f"\n记录 {i}:")
                    print(f"  item_code: {item.get('item_code')}")
                    print(f"  item_name: {item.get('item_name')}")
                    print(f"  grade: {item.get('grade')}")
                    print(f"  gender: {item.get('gender')}")
                    
                    # 检查是否有scoring_table或scoring_criteria
                    if 'scoring_table' in item:
                        print(f"  scoring_table: {json.dumps(item['scoring_table'], ensure_ascii=False)[:100]}...")
                    elif 'scoring_criteria' in item:
                        print(f"  scoring_criteria: {json.dumps(item['scoring_criteria'], ensure_ascii=False)[:100]}...")
                    else:
                        print("  ❌ 没有评分标准数据！")
                        print(f"  可用字段: {list(item.keys())}")
            else:
                print("\n❌ 返回的列表为空！")
        else:
            print(f"\n返回数据: {json.dumps(data, ensure_ascii=False, indent=2)}")
    else:
        print(f"❌ 请求失败: {response.text}")
        
except Exception as e:
    print(f"❌ 请求异常: {e}")

# 测试获取所有标准
print("\n\n2. 测试获取所有标准（不带参数）")
print("-" * 70)

url = f"{base_url}/api/national-standards/standards"

try:
    response = requests.get(url)
    print(f"状态码: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        if isinstance(data, list):
            print(f"返回记录数: {len(data)}")
        else:
            print(f"返回数据类型: {type(data)}")
    else:
        print(f"❌ 请求失败: {response.text}")
        
except Exception as e:
    print(f"❌ 请求异常: {e}")

print("\n" + "=" * 70)
print("测试完成")
print("=" * 70)
