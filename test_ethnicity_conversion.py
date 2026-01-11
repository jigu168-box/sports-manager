#!/usr/bin/env python3
"""
测试民族代码转换功能
"""

def convert_ethnicity_to_chinese(ethnicity_code: str) -> str:
    """将民族代码转换为中文名称"""
    if not ethnicity_code:
        return "汉族"
    
    # 如果已经是中文，直接返回
    if all('\u4e00' <= char <= '\u9fff' for char in ethnicity_code if char.strip()):
        return ethnicity_code
    
    # 民族代码映射表
    ethnicity_map = {
        '01': '汉族', '02': '蒙古族', '03': '回族', '04': '藏族', '05': '维吾尔族',
        '06': '苗族', '07': '彝族', '08': '壮族', '09': '布依族', '10': '朝鲜族',
        '11': '满族', '12': '侗族', '13': '瑶族', '14': '白族', '15': '土家族',
        '16': '哈尼族', '17': '哈萨克族', '18': '傣族', '19': '黎族', '20': '傈僳族',
        '21': '佤族', '22': '畲族', '23': '高山族', '24': '拉祜族', '25': '水族',
        '26': '东乡族', '27': '纳西族', '28': '景颇族', '29': '柯尔克孜族', '30': '土族',
        '31': '达斡尔族', '32': '仫佬族', '33': '羌族', '34': '布朗族', '35': '撒拉族',
        '36': '毛南族', '37': '仡佬族', '38': '锡伯族', '39': '阿昌族', '40': '普米族',
        '41': '塔吉克族', '42': '怒族', '43': '乌孜别克族', '44': '俄罗斯族', '45': '鄂温克族',
        '46': '德昂族', '47': '保安族', '48': '裕固族', '49': '京族', '50': '塔塔尔族',
        '51': '独龙族', '52': '鄂伦春族', '53': '赫哲族', '54': '门巴族', '55': '珞巴族',
        '56': '基诺族',
        # 英文代码
        'han': '汉族', 'mongol': '蒙古族', 'hui': '回族', 'tibetan': '藏族',
        'uygur': '维吾尔族', 'miao': '苗族', 'yi': '彝族', 'zhuang': '壮族',
        # 其他可能的值
        'null': '汉族', 'none': '汉族', '': '汉族'
    }
    
    # 转换为小写进行匹配
    code_lower = str(ethnicity_code).lower().strip()
    return ethnicity_map.get(code_lower, ethnicity_code if ethnicity_code else '汉族')

def test_ethnicity_conversion():
    """测试民族代码转换功能"""
    print("=" * 60)
    print("🧪 民族代码转换功能测试")
    print("=" * 60)
    
    # 测试用例
    test_cases = [
        # 数字代码
        ("01", "汉族"),
        ("02", "蒙古族"),
        ("03", "回族"),
        ("04", "藏族"),
        ("05", "维吾尔族"),
        ("06", "苗族"),
        ("56", "基诺族"),
        
        # 英文代码
        ("han", "汉族"),
        ("mongol", "蒙古族"),
        ("hui", "回族"),
        ("tibetan", "藏族"),
        
        # 已经是中文
        ("汉族", "汉族"),
        ("蒙古族", "蒙古族"),
        ("维吾尔族", "维吾尔族"),
        
        # 空值和特殊值
        ("", "汉族"),
        (None, "汉族"),
        ("null", "汉族"),
        ("none", "汉族"),
        
        # 未知代码
        ("99", "99"),
        ("unknown", "unknown"),
    ]
    
    print("📋 测试用例:")
    all_passed = True
    
    for i, (input_code, expected) in enumerate(test_cases, 1):
        try:
            result = convert_ethnicity_to_chinese(input_code)
            status = "✅ 通过" if result == expected else "❌ 失败"
            
            if result != expected:
                all_passed = False
            
            print(f"  {i:2d}. 输入: '{input_code}' -> 输出: '{result}' | 期望: '{expected}' | {status}")
            
        except Exception as e:
            print(f"  {i:2d}. 输入: '{input_code}' -> 错误: {e} | ❌ 异常")
            all_passed = False
    
    print("\n" + "=" * 60)
    if all_passed:
        print("🎉 所有测试用例都通过了!")
    else:
        print("⚠️  部分测试用例失败，请检查转换逻辑")
    print("=" * 60)
    
    return all_passed

def test_chinese_detection():
    """测试中文检测功能"""
    print("\n🔍 中文检测功能测试:")
    
    test_strings = [
        ("汉族", True),
        ("蒙古族", True),
        ("维吾尔族", True),
        ("01", False),
        ("han", False),
        ("Han族", False),  # 混合
        ("", False),
        ("null", False),
    ]
    
    for test_str, expected in test_strings:
        if test_str:
            is_chinese = all('\u4e00' <= char <= '\u9fff' for char in test_str if char.strip())
        else:
            is_chinese = False
        
        status = "✅" if is_chinese == expected else "❌"
        print(f"  '{test_str}' -> 是中文: {is_chinese} | 期望: {expected} | {status}")

def main():
    """主函数"""
    print("🚀 开始民族代码转换测试")
    
    # 测试转换功能
    conversion_passed = test_ethnicity_conversion()
    
    # 测试中文检测
    test_chinese_detection()
    
    print(f"\n📊 测试总结:")
    print(f"  转换功能: {'✅ 通过' if conversion_passed else '❌ 失败'}")
    print(f"  中文检测: ✅ 完成")
    
    return conversion_passed

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)