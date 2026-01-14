#!/usr/bin/env python3
"""
身份证号码解析工具
提取身份证号码中的有用信息
"""

import re
from datetime import datetime, date
from typing import Optional, Dict, Any

class IDCardInfo:
    """身份证信息类"""
    def __init__(self):
        self.is_valid = False
        self.birth_date = None
        self.gender = None
        self.age = None
        self.province = None
        self.city = None
        self.area = None
        self.region_code = None
        self.region_name = None

class IDCardUtils:
    """身份证工具类"""
    
    # 地区代码映射（部分主要地区）
    REGION_MAP = {
        "11": "北京市",
        "12": "天津市", 
        "13": "河北省",
        "14": "山西省",
        "15": "内蒙古自治区",
        "21": "辽宁省",
        "22": "吉林省",
        "23": "黑龙江省",
        "31": "上海市",
        "32": "江苏省",
        "33": "浙江省",
        "34": "安徽省",
        "35": "福建省",
        "36": "江西省",
        "37": "山东省",
        "41": "河南省",
        "42": "湖北省",
        "43": "湖南省",
        "44": "广东省",
        "45": "广西壮族自治区",
        "46": "海南省",
        "50": "重庆市",
        "51": "四川省",
        "52": "贵州省",
        "53": "云南省",
        "54": "西藏自治区",
        "61": "陕西省",
        "62": "甘肃省",
        "63": "青海省",
        "64": "宁夏回族自治区",
        "65": "新疆维吾尔自治区",
        "71": "台湾省",
        "81": "香港特别行政区",
        "82": "澳门特别行政区"
    }
    
    # 校验码权重
    WEIGHTS = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
    CHECK_CODES = ['1', '0', 'X', '9', '8', '7', '6', '5', '4', '3', '2']
    
    @classmethod
    def validate_id_card(cls, id_card: str) -> bool:
        """
        验证身份证号码格式和校验码
        
        Args:
            id_card: 身份证号码
            
        Returns:
            bool: 是否有效
        """
        if not id_card:
            return False
        
        # 去除空格并转大写
        id_card = id_card.strip().upper()
        
        # 检查长度
        if len(id_card) != 18:
            return False
        
        # 检查前17位是否为数字
        if not id_card[:17].isdigit():
            return False
        
        # 检查最后一位是否为数字或X
        if not (id_card[17].isdigit() or id_card[17] == 'X'):
            return False
        
        # 验证日期
        try:
            birth_year = int(id_card[6:10])
            birth_month = int(id_card[10:12])
            birth_day = int(id_card[12:14])
            
            # 检查年份范围
            current_year = datetime.now().year
            if birth_year < 1900 or birth_year > current_year:
                return False
            
            # 检查日期有效性
            datetime(birth_year, birth_month, birth_day)
        except ValueError:
            return False
        
        # 验证校验码
        return cls._validate_check_code(id_card)
    
    @classmethod
    def _validate_check_code(cls, id_card: str) -> bool:
        """验证校验码"""
        try:
            # 计算校验码
            sum_value = 0
            for i in range(17):
                sum_value += int(id_card[i]) * cls.WEIGHTS[i]
            
            check_index = sum_value % 11
            expected_check_code = cls.CHECK_CODES[check_index]
            
            return id_card[17] == expected_check_code
        except (ValueError, IndexError):
            return False
    
    @classmethod
    def parse_id_card(cls, id_card: str) -> IDCardInfo:
        """
        解析身份证号码信息
        
        Args:
            id_card: 身份证号码
            
        Returns:
            IDCardInfo: 解析后的信息
        """
        info = IDCardInfo()
        
        if not id_card:
            return info
        
        # 去除空格并转大写
        id_card = id_card.strip().upper()
        
        # 验证格式
        if not cls.validate_id_card(id_card):
            return info
        
        info.is_valid = True
        
        try:
            # 提取地区信息
            region_code = id_card[:6]
            province_code = id_card[:2]
            
            info.region_code = region_code
            info.province = cls.REGION_MAP.get(province_code, f"未知地区({province_code})")
            
            # 提取出生日期
            birth_year = int(id_card[6:10])
            birth_month = int(id_card[10:12])
            birth_day = int(id_card[12:14])
            
            info.birth_date = date(birth_year, birth_month, birth_day)
            
            # 计算年龄
            today = date.today()
            age = today.year - birth_year
            if today.month < birth_month or (today.month == birth_month and today.day < birth_day):
                age -= 1
            info.age = age
            
            # 提取性别
            gender_code = int(id_card[16])  # 第17位（索引16）
            info.gender = 'male' if gender_code % 2 == 1 else 'female'
            
        except (ValueError, IndexError) as e:
            info.is_valid = False
        
        return info
    
    @classmethod
    def extract_info_dict(cls, id_card: str) -> Dict[str, Any]:
        """
        提取身份证信息并返回字典格式
        
        Args:
            id_card: 身份证号码
            
        Returns:
            Dict: 提取的信息字典
        """
        info = cls.parse_id_card(id_card)
        
        result = {
            'is_valid': info.is_valid,
            'birth_date': info.birth_date.isoformat() if info.birth_date else None,
            'gender': info.gender,
            'age': info.age,
            'province': info.province,
            'region_code': info.region_code
        }
        
        return result
    
    @classmethod
    def auto_fill_student_info(cls, student_data: Dict[str, Any], id_card: str) -> Dict[str, Any]:
        """
        根据身份证号自动填充学生信息
        
        Args:
            student_data: 学生数据字典
            id_card: 身份证号码
            
        Returns:
            Dict: 填充后的学生数据
        """
        if not id_card:
            return student_data
        
        info = cls.parse_id_card(id_card)
        
        if not info.is_valid:
            return student_data
        
        # 自动填充出生日期（如果未提供）
        if not student_data.get('birth_date') and info.birth_date:
            student_data['birth_date'] = info.birth_date
        
        # 自动填充性别（如果未提供）
        if not student_data.get('gender') and info.gender:
            student_data['gender'] = info.gender
        
        # 自动填充籍贯信息（如果未提供家庭住址）
        if not student_data.get('home_address') and info.province:
            student_data['home_address'] = info.province
        
        return student_data

# 便捷函数
def validate_id_card(id_card: str) -> bool:
    """验证身份证号码"""
    return IDCardUtils.validate_id_card(id_card)

def parse_id_card(id_card: str) -> IDCardInfo:
    """解析身份证号码"""
    return IDCardUtils.parse_id_card(id_card)

def extract_id_card_info(id_card: str) -> Dict[str, Any]:
    """提取身份证信息"""
    return IDCardUtils.extract_info_dict(id_card)

# 测试代码
if __name__ == "__main__":
    # 测试身份证号码（示例，非真实）
    test_ids = [
        "11010119900101001X",  # 北京，1990年1月1日，男
        "44030219950215002X",  # 广东深圳，1995年2月15日，女
        "32010219881010001X",  # 江苏南京，1988年10月10日，男
        "12345678901234567X",  # 无效身份证
    ]
    
    print("=== 身份证号码解析测试 ===")
    
    for id_card in test_ids:
        print(f"\n身份证号: {id_card}")
        
        # 验证有效性
        is_valid = validate_id_card(id_card)
        print(f"有效性: {'✅ 有效' if is_valid else '❌ 无效'}")
        
        if is_valid:
            # 解析信息
            info = parse_id_card(id_card)
            print(f"出生日期: {info.birth_date}")
            print(f"性别: {'男' if info.gender == 'male' else '女'}")
            print(f"年龄: {info.age}岁")
            print(f"籍贯: {info.province}")
            
            # 测试自动填充
            student_data = {'name': '测试学生'}
            filled_data = IDCardUtils.auto_fill_student_info(student_data, id_card)
            print(f"自动填充结果: {filled_data}")
    
    print("\n✅ 身份证解析工具测试完成!")