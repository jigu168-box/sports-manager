#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
智能字段映射器 - "是什么就是什么"优先原则
基于国家标准模板的精确匹配策略
"""

import re
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
from enum import Enum

class MatchConfidence(Enum):
    """匹配置信度"""
    EXACT = 100      # 精确匹配
    STANDARD = 95    # 标准别名
    FUZZY = 80       # 模糊匹配
    INFERRED = 60    # 智能推测
    UNKNOWN = 0      # 无法匹配

@dataclass
class FieldMapping:
    """字段映射结果"""
    excel_column: str           # Excel列名
    system_field: str          # 系统字段名
    confidence: MatchConfidence # 置信度
    reason: str                # 匹配原因
    auto_mapped: bool          # 是否自动映射

class SmartFieldMapper:
    """智能字段映射器"""
    
    def __init__(self):
        # 基于国家标准的精确映射表
        self.exact_mappings = {
            # 国家标准字段（优先级最高）
            "年级编号": "grade_code",
            "班级编号": "class_code", 
            "班级名称": "class_name",
            "学籍号": "student_no",
            "民族代码": "ethnicity_code",
            "姓名": "name",
            "性别": "gender",
            "出生日期": "birth_date",
            "家庭住址": "home_address",
            
            # 常见标准字段
            "学生姓名": "name",
            "真实姓名": "name", 
            "学生学籍号": "student_no",
            "教育ID": "education_id",
            "民族": "ethnicity",
            "籍贯": "origin",
            "学生来源": "origin",
            "省份": "province",
            "身份证号": "id_card",
            "年龄": "age",
            
            # 班级相关
            "年级": "grade_name",
            "年级名称": "grade_name",
            "班级": "class_name",
            "校区": "campus",
            "学校层次": "school_level",
            
            # 体测相关
            "身高": "height",
            "体重": "weight", 
            "肺活量": "vital_capacity",
            "50米跑": "run_50m",
            "坐位体前屈": "sit_reach",
            "一分钟跳绳": "rope_skip_1min",
            "一分钟仰卧起坐": "situp_1min",
            "50米×8往返跑": "shuttle_run"
        }
        
        # 标准别名映射
        self.standard_aliases = {
            # 英文字段名
            "name": "name",
            "student_no": "student_no",
            "studentno": "student_no",
            "student_number": "student_no",
            "class_code": "class_code",
            "classcode": "class_code",
            "grade_code": "grade_code",
            "gradecode": "grade_code",
            "gender": "gender",
            "sex": "gender",
            "birth_date": "birth_date",
            "birthday": "birth_date",
            "ethnicity": "ethnicity",
            "nation": "ethnicity",
            "address": "home_address",
            "home_address": "home_address",
            
            # 拼音字段名
            "xingming": "name",
            "xuejihao": "student_no", 
            "banjihao": "class_code",
            "nianji": "grade_name",
            "xingbie": "gender",
            "chushengriqi": "birth_date",
            "minzu": "ethnicity",
            "dizhi": "home_address"
        }
        
        # 模糊匹配规则
        self.fuzzy_patterns = [
            # 姓名相关
            (r".*姓名.*", "name", "包含'姓名'"),
            (r".*name.*", "name", "包含'name'"),
            (r".*学生.*", "name", "包含'学生'"),
            
            # 学籍号相关
            (r".*学籍.*", "student_no", "包含'学籍'"),
            (r".*student.*", "student_no", "包含'student'"),
            (r".*编号.*", "student_no", "包含'编号'"),
            
            # 班级相关
            (r".*班级.*", "class_name", "包含'班级'"),
            (r".*class.*", "class_name", "包含'class'"),
            (r".*年级.*", "grade_name", "包含'年级'"),
            (r".*grade.*", "grade_name", "包含'grade'"),
            
            # 性别相关
            (r".*性别.*", "gender", "包含'性别'"),
            (r".*gender.*", "gender", "包含'gender'"),
            (r".*sex.*", "gender", "包含'sex'"),
            
            # 出生日期相关
            (r".*出生.*", "birth_date", "包含'出生'"),
            (r".*生日.*", "birth_date", "包含'生日'"),
            (r".*birth.*", "birth_date", "包含'birth'"),
            (r".*日期.*", "birth_date", "包含'日期'"),
            
            # 民族相关
            (r".*民族.*", "ethnicity", "包含'民族'"),
            (r".*nation.*", "ethnicity", "包含'nation'"),
            
            # 地址相关
            (r".*地址.*", "home_address", "包含'地址'"),
            (r".*住址.*", "home_address", "包含'住址'"),
            (r".*address.*", "home_address", "包含'address'")
        ]
        
        # 系统支持的字段定义
        self.system_fields = {
            # 基础信息
            "name": {"title": "姓名", "required": True, "type": "string"},
            "student_no": {"title": "学籍号", "required": True, "type": "string"},
            "class_code": {"title": "班级编号", "required": False, "type": "string"},
            "grade_code": {"title": "年级编号", "required": False, "type": "string"},
            "education_id": {"title": "教育ID", "required": False, "type": "string"},
            
            # 个人信息
            "gender": {"title": "性别", "required": False, "type": "string"},
            "birth_date": {"title": "出生日期", "required": False, "type": "date"},
            "age": {"title": "年龄", "required": False, "type": "integer"},
            "id_card": {"title": "身份证号", "required": False, "type": "string"},
            "ethnicity": {"title": "民族", "required": False, "type": "string"},
            "home_address": {"title": "家庭住址", "required": False, "type": "string"},
            "origin": {"title": "学生来源", "required": False, "type": "string"},
            "province": {"title": "籍贯", "required": False, "type": "string"},
            
            # 班级信息
            "grade_name": {"title": "年级名称", "required": False, "type": "string"},
            "class_name": {"title": "班级名称", "required": False, "type": "string"},
            "campus": {"title": "校区", "required": False, "type": "string"},
            "school_level": {"title": "学校层次", "required": False, "type": "string"}
        }
    
    def map_fields(self, excel_columns: List[str]) -> List[FieldMapping]:
        """智能映射Excel列到系统字段"""
        mappings = []
        used_system_fields = set()
        
        for column in excel_columns:
            mapping = self._map_single_field(column, used_system_fields)
            mappings.append(mapping)
            
            if mapping.system_field and mapping.confidence != MatchConfidence.UNKNOWN:
                used_system_fields.add(mapping.system_field)
        
        return mappings
    
    def _map_single_field(self, excel_column: str, used_fields: set) -> FieldMapping:
        """映射单个字段"""
        column_clean = excel_column.strip()
        
        # 1. 精确匹配（最高优先级）
        if column_clean in self.exact_mappings:
            system_field = self.exact_mappings[column_clean]
            if system_field not in used_fields:
                return FieldMapping(
                    excel_column=excel_column,
                    system_field=system_field,
                    confidence=MatchConfidence.EXACT,
                    reason=f"精确匹配: '{column_clean}' = '{system_field}'",
                    auto_mapped=True
                )
        
        # 2. 标准别名匹配
        column_lower = column_clean.lower()
        if column_lower in self.standard_aliases:
            system_field = self.standard_aliases[column_lower]
            if system_field not in used_fields:
                return FieldMapping(
                    excel_column=excel_column,
                    system_field=system_field,
                    confidence=MatchConfidence.STANDARD,
                    reason=f"标准别名匹配: '{column_clean}' → '{system_field}'",
                    auto_mapped=True
                )
        
        # 3. 模糊匹配
        for pattern, system_field, reason in self.fuzzy_patterns:
            if re.match(pattern, column_clean, re.IGNORECASE):
                if system_field not in used_fields:
                    return FieldMapping(
                        excel_column=excel_column,
                        system_field=system_field,
                        confidence=MatchConfidence.FUZZY,
                        reason=f"模糊匹配: {reason}",
                        auto_mapped=True
                    )
        
        # 4. 智能推测（基于数据格式）
        inferred_field = self._infer_field_by_format(column_clean, used_fields)
        if inferred_field:
            return FieldMapping(
                excel_column=excel_column,
                system_field=inferred_field,
                confidence=MatchConfidence.INFERRED,
                reason="基于数据格式推测",
                auto_mapped=False  # 需要用户确认
            )
        
        # 5. 无法匹配
        return FieldMapping(
            excel_column=excel_column,
            system_field="",
            confidence=MatchConfidence.UNKNOWN,
            reason="无法自动匹配，需要手动选择",
            auto_mapped=False
        )
    
    def _infer_field_by_format(self, column_name: str, used_fields: set) -> Optional[str]:
        """基于格式推测字段类型"""
        # 这里可以根据列名的特征进行推测
        # 例如：包含数字的可能是编号，包含日期的可能是日期字段等
        
        # 简单的推测规则
        if re.search(r'\d+', column_name) and 'code' not in used_fields:
            return 'class_code'  # 包含数字可能是编码
        
        if any(keyword in column_name.lower() for keyword in ['id', 'no', '号']):
            if 'student_no' not in used_fields:
                return 'student_no'
        
        return None
    
    def get_mapping_summary(self, mappings: List[FieldMapping]) -> Dict:
        """获取映射摘要"""
        total = len(mappings)
        auto_mapped = sum(1 for m in mappings if m.auto_mapped)
        by_confidence = {}
        
        for mapping in mappings:
            conf = mapping.confidence.name
            by_confidence[conf] = by_confidence.get(conf, 0) + 1
        
        return {
            "total_columns": total,
            "auto_mapped": auto_mapped,
            "manual_required": total - auto_mapped,
            "confidence_distribution": by_confidence,
            "success_rate": auto_mapped / total if total > 0 else 0
        }
    
    def generate_mapping_config(self, mappings: List[FieldMapping]) -> Dict[str, str]:
        """生成映射配置"""
        config = {}
        for mapping in mappings:
            if mapping.system_field and mapping.confidence != MatchConfidence.UNKNOWN:
                config[mapping.system_field] = mapping.excel_column
        return config
    
    def validate_required_fields(self, mappings: List[FieldMapping]) -> List[str]:
        """验证必填字段是否已映射"""
        mapped_fields = {m.system_field for m in mappings if m.system_field}
        required_fields = {field for field, info in self.system_fields.items() if info.get("required")}
        missing_fields = required_fields - mapped_fields
        
        return [self.system_fields[field]["title"] for field in missing_fields]

def test_smart_field_mapper():
    """测试智能字段映射器"""
    mapper = SmartFieldMapper()
    
    # 测试用例1: 国家标准模板
    print("🧪 测试用例1: 国家标准模板")
    print("-" * 50)
    
    national_standard_columns = [
        "年级编号", "班级编号", "班级名称", "学籍号", "民族代码", 
        "姓名", "性别", "出生日期", "家庭住址"
    ]
    
    mappings = mapper.map_fields(national_standard_columns)
    
    for mapping in mappings:
        confidence_icon = {
            MatchConfidence.EXACT: "🎯",
            MatchConfidence.STANDARD: "✅", 
            MatchConfidence.FUZZY: "🔍",
            MatchConfidence.INFERRED: "💡",
            MatchConfidence.UNKNOWN: "❓"
        }[mapping.confidence]
        
        auto_icon = "🤖" if mapping.auto_mapped else "👤"
        
        print(f"{confidence_icon} {auto_icon} '{mapping.excel_column}' → '{mapping.system_field}' ({mapping.confidence.value}%)")
        print(f"    理由: {mapping.reason}")
    
    summary = mapper.get_mapping_summary(mappings)
    print(f"\n📊 映射摘要:")
    print(f"   总列数: {summary['total_columns']}")
    print(f"   自动映射: {summary['auto_mapped']}")
    print(f"   需要手动: {summary['manual_required']}")
    print(f"   成功率: {summary['success_rate']:.1%}")
    
    # 测试用例2: 混合格式
    print("\n🧪 测试用例2: 混合格式")
    print("-" * 50)
    
    mixed_columns = [
        "学生姓名", "student_no", "班级", "性别", "birth_date", 
        "民族", "地址", "未知字段", "编号123"
    ]
    
    mappings2 = mapper.map_fields(mixed_columns)
    
    for mapping in mappings2:
        confidence_icon = {
            MatchConfidence.EXACT: "🎯",
            MatchConfidence.STANDARD: "✅", 
            MatchConfidence.FUZZY: "🔍",
            MatchConfidence.INFERRED: "💡",
            MatchConfidence.UNKNOWN: "❓"
        }[mapping.confidence]
        
        auto_icon = "🤖" if mapping.auto_mapped else "👤"
        
        print(f"{confidence_icon} {auto_icon} '{mapping.excel_column}' → '{mapping.system_field}' ({mapping.confidence.value}%)")
        print(f"    理由: {mapping.reason}")
    
    # 验证必填字段
    missing = mapper.validate_required_fields(mappings2)
    if missing:
        print(f"\n⚠️  缺少必填字段: {', '.join(missing)}")
    else:
        print(f"\n✅ 所有必填字段已映射")

if __name__ == "__main__":
    test_smart_field_mapper()