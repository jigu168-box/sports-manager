#!/usr/bin/env python3
"""
班级编码工具模块
处理班级编码的生成、解析和验证

编码规则：
- 格式：AABCD (5位数字)
- AA: 年级编码 (11-16小学, 21-23初中, 31-33高中, 41-44大学)
- B: 分隔符 (固定为0)
- C: 校区标识 (1=主校区, 2=分校区)
- D: 班级号 (1-9)

示例：11011 = 小学一年级主校区1班
"""

import re
from typing import Optional, Dict, Any, List, Tuple
from dataclasses import dataclass

@dataclass
class ClassCodeInfo:
    """班级编码信息"""
    grade_code: str         # 年级编码 (如11, 21, 31, 41)
    campus_id: int          # 校区ID (1=主校区, 2=分校区)
    class_number: int       # 班级号 (1-9)
    full_code: str          # 完整编码
    campus_name: str        # 校区名称
    grade_name: str         # 年级名称
    class_name: str         # 班级名称
    full_name: str          # 完整班级名称

class ClassCodeUtils:
    """班级编码工具类"""
    
    # 校区映射
    CAMPUS_MAP = {
        1: "主校区",
        2: "分校区"
    }
    
    # 年级映射 - 根据国家标准
    GRADE_MAP = {
        "11": "小学一年级",
        "12": "小学二年级", 
        "13": "小学三年级",
        "14": "小学四年级",
        "15": "小学五年级",
        "16": "小学六年级",
        "21": "初中一年级",
        "22": "初中二年级",
        "23": "初中三年级",
        "31": "高中一年级",
        "32": "高中二年级",
        "33": "高中三年级",
        "41": "大学一年级",
        "42": "大学二年级",
        "43": "大学三年级",
        "44": "大学四年级"
    }
    
    # 学段映射
    STAGE_MAP = {
        "1": "小学",
        "2": "初中", 
        "3": "高中",
        "4": "大学"
    }
    
    @classmethod
    def generate_class_code(cls, grade_code: str, campus_id: int, class_number: int) -> str:
        """
        生成班级编码
        
        Args:
            grade_code: 年级编码 (如"11", "21", "31", "41")
            campus_id: 校区ID (1=主校区, 2=分校区)
            class_number: 班级号 (1-9)
            
        Returns:
            str: 5位班级编码
            
        Raises:
            ValueError: 参数不合法时抛出异常
        """
        # 参数验证
        if grade_code not in cls.GRADE_MAP:
            raise ValueError(f"年级编码无效，支持的编码: {list(cls.GRADE_MAP.keys())}")
        
        if campus_id not in [1, 2]:
            raise ValueError("校区ID必须是1(主校区)或2(分校区)")
            
        if not (1 <= class_number <= 9):
            raise ValueError("班级号必须在1-9之间")
        
        # 生成编码：年级编码 + 分隔符0 + 校区ID + 班级号
        code = f"{grade_code}0{campus_id}{class_number}"
        return code
    
    @classmethod
    def parse_class_code(cls, code: str) -> Optional[ClassCodeInfo]:
        """
        解析班级编码
        
        Args:
            code: 5位班级编码字符串
            
        Returns:
            ClassCodeInfo: 解析后的班级信息，解析失败返回None
        """
        # 验证编码格式
        if not cls.validate_class_code(code):
            return None
        
        # 解析各部分
        grade_code = code[0:2]      # AA: 年级编码
        separator = int(code[2])    # B: 分隔符 (应该是0)
        campus_id = int(code[3])    # C: 校区标识
        class_number = int(code[4]) # D: 班级号
        
        # 验证分割符
        if separator != 0:
            return None
        
        # 构建班级信息
        campus_name = cls.CAMPUS_MAP.get(campus_id, f"校区{campus_id}")
        grade_name = cls.GRADE_MAP.get(grade_code, f"年级{grade_code}")
        class_name = f"{class_number}班"
        full_name = f"{grade_name}{campus_name}{class_name}"
        
        return ClassCodeInfo(
            grade_code=grade_code,
            campus_id=campus_id,
            class_number=class_number,
            full_code=code,
            campus_name=campus_name,
            grade_name=grade_name,
            class_name=class_name,
            full_name=full_name
        )
    
    @classmethod
    def validate_class_code(cls, code: str) -> bool:
        """
        验证班级编码格式
        
        Args:
            code: 班级编码字符串
            
        Returns:
            bool: 编码格式是否正确
        """
        # 检查长度
        if len(code) != 5:
            return False
        
        # 检查是否全为数字
        if not code.isdigit():
            return False
        
        # 检查各位数字范围
        grade_code = code[0:2]
        separator = int(code[2])
        campus_id = int(code[3])
        class_number = int(code[4])
        
        # 年级编码检查
        if grade_code not in cls.GRADE_MAP:
            return False
        
        # 分割符检查
        if separator != 0:
            return False
        
        # 校区ID检查
        if campus_id not in [1, 2]:
            return False
        
        # 班级号检查
        if not (1 <= class_number <= 9):
            return False
        
        return True
    
    @classmethod
    def get_class_codes_by_grade(cls, grade_code: str, campus_id: Optional[int] = None) -> List[str]:
        """
        获取指定年级的所有班级编码
        
        Args:
            grade_code: 年级编码 (如"11", "21")
            campus_id: 校区ID，None表示所有校区
            
        Returns:
            List[str]: 班级编码列表
        """
        codes = []
        
        # 确定校区范围
        campus_ids = [campus_id] if campus_id else [1, 2]
        
        for cid in campus_ids:
            for class_num in range(1, 10):  # 1-9班
                try:
                    code = cls.generate_class_code(grade_code, cid, class_num)
                    codes.append(code)
                except ValueError:
                    continue
        
        return codes
    
    @classmethod
    def get_class_codes_by_campus(cls, campus_id: int) -> List[str]:
        """
        获取指定校区的所有班级编码
        
        Args:
            campus_id: 校区ID (1=主校区, 2=分校区)
            
        Returns:
            List[str]: 班级编码列表
        """
        codes = []
        
        for grade_code in cls.GRADE_MAP.keys():
            for class_num in range(1, 10):  # 1-9班
                try:
                    code = cls.generate_class_code(grade_code, campus_id, class_num)
                    codes.append(code)
                except ValueError:
                    continue
        
        return codes
    
    @classmethod
    def get_class_codes_by_stage(cls, stage: str, campus_id: Optional[int] = None) -> List[str]:
        """
        获取指定学段的所有班级编码
        
        Args:
            stage: 学段 ("小学", "初中", "高中", "大学")
            campus_id: 校区ID，None表示所有校区
            
        Returns:
            List[str]: 班级编码列表
        """
        codes = []
        
        # 根据学段筛选年级编码
        stage_grades = []
        for grade_code, grade_name in cls.GRADE_MAP.items():
            if stage in grade_name:
                stage_grades.append(grade_code)
        
        # 生成编码
        campus_ids = [campus_id] if campus_id else [1, 2]
        
        for cid in campus_ids:
            for grade_code in stage_grades:
                for class_num in range(1, 10):
                    try:
                        code = cls.generate_class_code(grade_code, cid, class_num)
                        codes.append(code)
                    except ValueError:
                        continue
        
        return codes
    
    @classmethod
    def search_class_codes(cls, keyword: str) -> List[Tuple[str, ClassCodeInfo]]:
        """
        根据关键词搜索班级编码
        
        Args:
            keyword: 搜索关键词（支持年级、校区、班级等）
            
        Returns:
            List[Tuple[str, ClassCodeInfo]]: 匹配的编码和信息列表
        """
        results = []
        keyword = keyword.lower().strip()
        
        # 生成所有可能的编码进行搜索
        for grade_code in cls.GRADE_MAP.keys():
            for campus_id in [1, 2]:
                for class_num in range(1, 10):
                    try:
                        code = cls.generate_class_code(grade_code, campus_id, class_num)
                        info = cls.parse_class_code(code)
                        
                        if info:
                            # 检查是否匹配关键词
                            search_text = f"{info.full_name} {info.campus_name} {info.grade_name} {info.class_name} {code}".lower()
                            if keyword in search_text:
                                results.append((code, info))
                    except ValueError:
                        continue
        
        return results
    
    @classmethod
    def get_class_statistics(cls) -> Dict[str, Any]:
        """
        获取班级编码统计信息
        
        Returns:
            Dict[str, Any]: 统计信息
        """
        stats = {
            "total_possible_codes": 0,
            "by_campus": {},
            "by_stage": {},
            "by_grade": {},
            "campus_names": cls.CAMPUS_MAP,
            "grade_names": cls.GRADE_MAP,
            "stage_names": cls.STAGE_MAP
        }
        
        # 按校区统计
        for campus_id in [1, 2]:
            campus_codes = cls.get_class_codes_by_campus(campus_id)
            stats["by_campus"][campus_id] = {
                "name": cls.CAMPUS_MAP[campus_id],
                "count": len(campus_codes),
                "codes": campus_codes
            }
            stats["total_possible_codes"] += len(campus_codes)
        
        # 按学段统计
        for stage in ["小学", "初中", "高中", "大学"]:
            stage_codes = cls.get_class_codes_by_stage(stage)
            stats["by_stage"][stage] = {
                "name": stage,
                "count": len(stage_codes),
                "codes": stage_codes
            }
        
        # 按年级统计
        for grade_code, grade_name in cls.GRADE_MAP.items():
            grade_codes = cls.get_class_codes_by_grade(grade_code)
            stats["by_grade"][grade_code] = {
                "name": grade_name,
                "count": len(grade_codes),
                "codes": grade_codes
            }
        
        return stats
    
    @classmethod
    def get_available_grades(cls) -> List[Dict[str, str]]:
        """
        获取可用的年级列表
        
        Returns:
            List[Dict[str, str]]: 年级列表
        """
        grades = []
        for code, name in cls.GRADE_MAP.items():
            grades.append({
                "code": code,
                "name": name,
                "stage": name.split("年级")[0] if "年级" in name else name
            })
        return grades

# 便捷函数
def generate_class_code(grade_code: str, campus_id: int, class_number: int) -> str:
    """生成班级编码的便捷函数"""
    return ClassCodeUtils.generate_class_code(grade_code, campus_id, class_number)

def parse_class_code(code: str) -> Optional[ClassCodeInfo]:
    """解析班级编码的便捷函数"""
    return ClassCodeUtils.parse_class_code(code)

def validate_class_code(code: str) -> bool:
    """验证班级编码的便捷函数"""
    return ClassCodeUtils.validate_class_code(code)

# 示例用法
if __name__ == "__main__":
    # 测试编码生成
    print("=== 班级编码生成测试 ===")
    test_cases = [
        ("11", 1, 1),  # 小学一年级主校区1班
        ("21", 1, 2),  # 初中一年级主校区2班
        ("31", 2, 3),  # 高中一年级分校区3班
        ("41", 1, 1),  # 大学一年级主校区1班
    ]
    
    for grade, campus, class_num in test_cases:
        try:
            code = generate_class_code(grade, campus, class_num)
            print(f"年级{grade}, 校区{campus}, {class_num}班 -> {code}")
        except ValueError as e:
            print(f"错误: {e}")
    
    # 测试编码解析
    print("\n=== 班级编码解析测试 ===")
    test_codes = ["11011", "21012", "31023", "41014", "99999"]
    
    for code in test_codes:
        result = parse_class_code(code)
        if result:
            print(f"{code} -> {result.full_name}")
        else:
            print(f"{code} -> 无效编码")
    
    # 测试编码验证
    print("\n=== 班级编码验证测试 ===")
    valid_codes = ["11011", "21012", "31023", "41014"]
    invalid_codes = ["12345", "00111", "11111", "1101", "110111"]
    
    for code in valid_codes + invalid_codes:
        is_valid = validate_class_code(code)
        status = "✅ 有效" if is_valid else "❌ 无效"
        print(f"{code}: {status}")
    
    # 测试搜索功能
    print("\n=== 班级编码搜索测试 ===")
    results = ClassCodeUtils.search_class_codes("小学一年级")
    print(f"搜索'小学一年级'找到 {len(results)} 个结果:")
    for code, info in results[:5]:  # 只显示前5个
        print(f"  {code}: {info.full_name}")
    
    print("\n✅ 班级编码工具测试完成!")