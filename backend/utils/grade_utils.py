#!/usr/bin/env python3
"""
年级编号映射工具模块
处理年级编号与年级名称之间的转换
"""

# 年级编号到年级名称的映射
GRADE_CODE_TO_NAME = {
    '11': '一年级',
    '12': '二年级', 
    '13': '三年级',
    '14': '四年级',
    '15': '五年级',
    '16': '六年级',
    '21': '初一',
    '22': '初二',
    '23': '初三',
    '31': '高一',
    '32': '高二',
    '33': '高三'
}

# 年级名称到年级编号的映射
GRADE_NAME_TO_CODE = {v: k for k, v in GRADE_CODE_TO_NAME.items()}

# 校区编号到校区名称的映射
CAMPUS_CODE_TO_NAME = {
    '01': '主校区',
    '02': '分校区', 
    '03': '新校区'
}

# 校区名称到校区编号的映射
CAMPUS_NAME_TO_CODE = {v: k for k, v in CAMPUS_CODE_TO_NAME.items()}

def get_grade_name_by_code(grade_code: str) -> str:
    """根据年级编号获取年级名称"""
    return GRADE_CODE_TO_NAME.get(grade_code, grade_code)

def get_grade_code_by_name(grade_name: str) -> str:
    """根据年级名称获取年级编号"""
    return GRADE_NAME_TO_CODE.get(grade_name, '11')

def parse_class_code(class_code: str) -> dict:
    """
    解析班级编号
    
    Args:
        class_code: 5位班级编号 (如11011)
        
    Returns:
        dict: 包含年级编号、校区编号、班级号等信息
    """
    if not class_code or len(class_code) != 5:
        return {
            'grade_code': '11',
            'grade_name': '一年级',
            'campus_code': '01',
            'campus_name': '主校区',
            'class_number': '1',
            'class_name': '主校区1班'
        }
    
    grade_code = class_code[:2]  # 前2位：年级编号
    campus_code = class_code[2:4]  # 第3-4位：校区编号
    class_number = class_code[4]   # 第5位：班级号
    
    grade_name = get_grade_name_by_code(grade_code)
    campus_name = CAMPUS_CODE_TO_NAME.get(campus_code, '主校区')
    class_name = f"{campus_name}{class_number}班"
    
    return {
        'grade_code': grade_code,
        'grade_name': grade_name,
        'campus_code': campus_code,
        'campus_name': campus_name,
        'class_number': class_number,
        'class_name': class_name
    }

def generate_class_code(grade_code: str, campus_code: str, class_number: str) -> str:
    """
    生成班级编号
    
    Args:
        grade_code: 年级编号 (如11)
        campus_code: 校区编号 (如01)
        class_number: 班级号 (如1)
        
    Returns:
        str: 5位班级编号
    """
    return f"{grade_code}{campus_code}{class_number}"

def validate_grade_code(grade_code: str) -> bool:
    """验证年级编号是否有效"""
    return grade_code in GRADE_CODE_TO_NAME

def get_all_grade_options():
    """获取所有年级选项"""
    return [
        {'code': code, 'name': name} 
        for code, name in GRADE_CODE_TO_NAME.items()
    ]

def get_all_campus_options():
    """获取所有校区选项"""
    return [
        {'code': code, 'name': name} 
        for code, name in CAMPUS_CODE_TO_NAME.items()
    ]