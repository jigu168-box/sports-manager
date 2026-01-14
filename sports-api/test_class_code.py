#!/usr/bin/env python3
"""
测试班级编码工具
"""

# 简单的测试，不依赖数据库
def test_class_code_logic():
    """测试班级编码逻辑"""
    
    # 编码规则测试
    def generate_class_code(campus_id, grade_level, class_number):
        """生成班级编码"""
        if campus_id not in [1, 2]:
            raise ValueError("校区ID必须是1或2")
        if not (1 <= grade_level <= 9):
            raise ValueError("年级必须在1-9之间")
        if not (1 <= class_number <= 9):
            raise ValueError("班级号必须在1-9之间")
        
        return f"{campus_id}{grade_level}0{campus_id}{class_number}"
    
    def parse_class_code(code):
        """解析班级编码"""
        if len(code) != 5 or not code.isdigit():
            return None
        
        campus_id = int(code[0])
        grade_level = int(code[1])
        separator = int(code[2])
        campus_id_check = int(code[3])
        class_number = int(code[4])
        
        if campus_id != campus_id_check or separator != 0:
            return None
        
        campus_name = "主校区" if campus_id == 1 else "分校区"
        grade_name = f"{grade_level}年级"
        class_name = f"{class_number}班"
        full_name = f"{grade_name}{campus_name}{class_name}"
        
        return {
            "campus_id": campus_id,
            "grade_level": grade_level,
            "class_number": class_number,
            "campus_name": campus_name,
            "grade_name": grade_name,
            "class_name": class_name,
            "full_name": full_name
        }
    
    # 测试用例
    print("=== 班级编码工具测试 ===")
    
    # 测试生成
    print("\n1. 测试编码生成:")
    test_cases = [
        (1, 1, 1),  # 一年级主校区1班
        (1, 2, 3),  # 二年级主校区3班
        (2, 5, 2),  # 五年级分校区2班
    ]
    
    for campus, grade, class_num in test_cases:
        try:
            code = generate_class_code(campus, grade, class_num)
            print(f"  校区{campus}, {grade}年级, {class_num}班 -> {code}")
        except ValueError as e:
            print(f"  错误: {e}")
    
    # 测试解析
    print("\n2. 测试编码解析:")
    test_codes = ["11011", "12013", "25052", "00000", "12345"]
    
    for code in test_codes:
        result = parse_class_code(code)
        if result:
            print(f"  {code} -> {result['full_name']}")
        else:
            print(f"  {code} -> 无效编码")
    
    # 测试验证
    print("\n3. 测试编码验证:")
    valid_codes = ["11011", "22022", "19019"]
    invalid_codes = ["12345", "11111", "00000", "1234", "123456"]
    
    def validate_code(code):
        result = parse_class_code(code)
        return result is not None
    
    for code in valid_codes + invalid_codes:
        is_valid = validate_code(code)
        status = "✅ 有效" if is_valid else "❌ 无效"
        print(f"  {code}: {status}")
    
    print("\n✅ 班级编码工具测试完成!")

if __name__ == "__main__":
    test_class_code_logic()