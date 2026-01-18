"""
汉字数字排序工具
"""
import re
from typing import List, Any, Callable

# 汉字数字映射
CHINESE_NUMBER_MAP = {
    '一': 1, '二': 2, '三': 3, '四': 4, '五': 5,
    '六': 6, '七': 7, '八': 8, '九': 9, '十': 10,
    '十一': 11, '十二': 12
}

# 年级顺序映射
GRADE_ORDER = {
    '一年级': 1, '二年级': 2, '三年级': 3, '四年级': 4, '五年级': 5, '六年级': 6,
    '初一': 7, '初二': 8, '初三': 9,
    '高一': 10, '高二': 11, '高三': 12,
    '七年级': 7, '八年级': 8, '九年级': 9,
    '大一': 13, '大二': 14, '大三': 15, '大四': 16
}

def extract_chinese_number(text: str) -> int:
    """
    提取字符串中的汉字数字并转换为阿拉伯数字
    """
    if not text:
        return 0
    
    # 直接匹配年级
    if text in GRADE_ORDER:
        return GRADE_ORDER[text]
    
    # 匹配汉字数字
    for chinese, number in CHINESE_NUMBER_MAP.items():
        if chinese in text:
            return number
    
    # 尝试提取阿拉伯数字
    match = re.search(r'\d+', text)
    if match:
        return int(match.group())
    
    return 0

def compare_grade(a: str, b: str) -> int:
    """
    年级排序比较函数
    """
    num_a = extract_chinese_number(a)
    num_b = extract_chinese_number(b)
    return num_a - num_b

def sort_by_grade(items: List[Any], grade_field: str = 'grade') -> List[Any]:
    """
    对包含年级字段的列表进行排序
    
    Args:
        items: 要排序的列表
        grade_field: 年级字段名
    
    Returns:
        排序后的列表
    """
    if not items:
        return items
    
    def get_grade_value(item):
        if isinstance(item, dict):
            grade = item.get(grade_field, '')
        else:
            grade = getattr(item, grade_field, '')
        return extract_chinese_number(str(grade))
    
    return sorted(items, key=get_grade_value)

def sort_by_class_name(items: List[Any], class_field: str = 'name') -> List[Any]:
    """
    对班级名称排序（考虑年级+班级号）
    例如：一年级1班、一年级2班、二年级1班
    
    Args:
        items: 要排序的列表
        class_field: 班级名称字段
    
    Returns:
        排序后的列表
    """
    if not items:
        return items
    
    def get_sort_key(item):
        if isinstance(item, dict):
            name = item.get(class_field, '')
        else:
            name = getattr(item, class_field, '')
        
        name = str(name)
        
        # 提取年级
        grade_num = extract_chinese_number(name)
        
        # 提取班级号
        class_match = re.search(r'(\d+)班', name)
        class_num = int(class_match.group(1)) if class_match else 0
        
        return (grade_num, class_num, name)
    
    return sorted(items, key=get_sort_key)

def chinese_to_number(chinese: str) -> int:
    """
    汉字数字转阿拉伯数字（完整转换）
    """
    if not chinese:
        return 0
    
    # 直接查表
    if chinese in CHINESE_NUMBER_MAP:
        return CHINESE_NUMBER_MAP[chinese]
    
    # 处理"十X"格式
    if chinese.startswith('十'):
        if len(chinese) == 1:
            return 10
        unit = CHINESE_NUMBER_MAP.get(chinese[1], 0)
        return 10 + unit
    
    # 处理"X十"或"X十X"格式
    parts = chinese.split('十')
    if len(parts) == 2:
        tens = CHINESE_NUMBER_MAP.get(parts[0], 0)
        units = CHINESE_NUMBER_MAP.get(parts[1], 0)
        return tens * 10 + units
    
    return 0

def get_grade_sort_value(grade: str) -> int:
    """
    获取年级的排序值（用于数据库排序）
    """
    return extract_chinese_number(grade)
