#!/usr/bin/env python3
"""
国家学生体质健康标准导入脚本
将CSV格式的国家标准数据导入到系统中
"""

import sys
import os
import csv
import json
from datetime import date
from sqlalchemy.orm import Session

# 添加backend路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database import SessionLocal
from models_national_standards import (
    NationalStandardVersion, 
    NationalStandardItem, 
    StandardVersionStatus,
    StandardItemType
)
from services.national_standards_service import NationalStandardsService

def import_csv_data(file_path):
    """导入CSV数据"""
    data = []
    with open(file_path, 'r', encoding='utf-8') as f:
        reader = csv.reader(f)
        for row in reader:
            data.append(row)
    return data

def parse_time_str(time_str):
    """解析时间字符串，转换为秒"""
    if not time_str or time_str == '':
        return 0
    
    # 处理格式：1'30" 或 3'55" 或 1:30
    time_str = time_str.replace("'", ':').replace('"', '')
    
    # 处理五年级和六年级的800米/1000米格式
    if '米' in time_str:
        return 0
    
    try:
        if ':' in time_str:
            minutes, seconds = time_str.split(':')
            return int(minutes) * 60 + int(seconds)
        else:
            return float(time_str)
    except ValueError:
        return 0

def parse_bmi_range(range_str):
    """解析BMI范围"""
    if '~' in range_str:
        min_bmi, max_bmi = range_str.split('~')
        return {
            'min_bmi': float(min_bmi.strip()),
            'max_bmi': float(max_bmi.strip())
        }
    elif '<=' in range_str:
        return {
            'max_bmi': float(range_str.replace('<=', '').strip())
        }
    elif '>=' in range_str:
        return {
            'min_bmi': float(range_str.replace('>=', '').strip())
        }
    return {}

def create_standard_version(db):
    """创建国家标准版本"""
    service = NationalStandardsService(db)
    
    # 检查是否已存在
    existing_version = service.get_version_by_code("2024-national-standard-full")
    if existing_version:
        return existing_version
    
    version_data = {
        "version_name": "2024年国家学生体质健康标准完整版",
        "version_code": "2024-national-standard-full",
        "description": "根据教育部最新发布的国家学生体质健康标准制定，包含完整的各年级、各项目评分标准",
        "release_date": date(2024, 1, 1),
        "effective_date": date(2024, 1, 1),
        "authority": "中华人民共和国教育部",
        "document_number": "教体艺〔2024〕1号",
        "document_url": "http://www.moe.gov.cn/documents/2024/standard.pdf"
    }
    
    version = service.create_version(version_data, "system")
    service.activate_version(version.id, "system")
    return version

def import_bmi_standard(db, version_id):
    """导入BMI标准"""
    service = NationalStandardsService(db)
    
    # 男生BMI标准
    bmi_male_file = "d:\github\sporttools\国家学生体质健康标准\男生BMI评分标准.csv"
    bmi_male_data = import_csv_data(bmi_male_file)
    
    # 女生BMI标准
    bmi_female_file = "d:\github\sporttools\国家学生体质健康标准\女生BMI评分标准.csv"
    bmi_female_data = import_csv_data(bmi_female_file)
    
    # 年级映射
    grade_map = {
        '一年级': '小学一年级',
        '二年级': '小学二年级',
        '三年级': '小学三年级',
        '四年级': '小学四年级',
        '五年级': '小学五年级',
        '六年级': '小学六年级',
        '初一': '初中一年级',
        '初二': '初中二年级',
        '初三': '初中三年级',
        '高一': '高中一年级',
        '高二': '高中二年级',
        '高三': '高中三年级',
        '大学': '大学'
    }
    
    # 导入男生和女生BMI标准
    for gender, bmi_data in [('男', bmi_male_data), ('女', bmi_female_data)]:
        # 年级列表
        grade_keys = bmi_data[0][2:14]
        
        # 为每个年级创建一个项目，并填充所有等级
        for i in range(2, 14):
            grade_key = grade_keys[i-2]  # 年级索引
            grade = grade_map.get(grade_key, grade_key)
            
            # 创建评分标准字典
            scoring_criteria = {}
            
            # 遍历所有等级行（正常、低体重、超重、肥胖）
            for row in bmi_data[2:]:  # 从第三行开始，跳过表头
                if len(row) <= i:
                    continue
                    
                level = row[0]  # 等级名称
                score = row[1]  # 得分
                bmi_range = row[i]  # 当前年级的BMI范围
                
                if not bmi_range:
                    continue
                
                # 解析BMI范围
                criteria = parse_bmi_range(bmi_range)
                
                # 处理得分
                if score and score.strip() and score.strip() != '–':
                    criteria['score'] = int(float(score))
                elif level == "正常":
                    criteria['score'] = 100
                elif level == "低体重":
                    # 低体重等级，使用80分
                    criteria['score'] = 80
                elif level == "超重" or level == "肥胖":
                    # 超重和肥胖等级，使用60分
                    criteria['score'] = 60
                else:
                    # 其他等级，跳过
                    continue
                
                # 添加到评分标准字典
                scoring_criteria[level] = criteria
            
            # 删除旧的合并项目（如果存在）
            old_item = db.query(NationalStandardItem).filter(
                NationalStandardItem.version_id == version_id,
                NationalStandardItem.item_code == "height_weight",
                NationalStandardItem.grade == grade,
                NationalStandardItem.gender == gender
            ).first()
            if old_item:
                db.delete(old_item)
                db.commit()
            
            # 创建身高项目
            height_item_data = {
                "item_code": "height",
                "item_name": "身高",
                "item_type": StandardItemType.REQUIRED.value,
                "grade": grade,
                "gender": gender,
                "unit": "cm",
                "min_value": 100.0,
                "max_value": 180.0,
                "test_method": "使用标准身高测量仪器",
                "scoring_criteria": scoring_criteria,  # 身高使用BMI评分标准
                "weight": 15.0,  # 国家标准中身高权重为15%
                "sort_order": 1
            }
            
            # 创建体重项目
            weight_item_data = {
                "item_code": "weight",
                "item_name": "体重",
                "item_type": StandardItemType.REQUIRED.value,
                "grade": grade,
                "gender": gender,
                "unit": "kg",
                "min_value": 20.0,
                "max_value": 100.0,
                "test_method": "使用标准体重测量仪器",
                "scoring_criteria": scoring_criteria,  # 体重使用BMI评分标准
                "weight": 15.0,  # 国家标准中体重权重为15%
                "sort_order": 2
            }
            
            try:
                # 检查身高项目是否存在
                existing_height = db.query(NationalStandardItem).filter(
                    NationalStandardItem.version_id == version_id,
                    NationalStandardItem.item_code == "height",
                    NationalStandardItem.grade == grade,
                    NationalStandardItem.gender == gender
                ).first()
                
                if existing_height:
                    existing_height.scoring_criteria = height_item_data["scoring_criteria"]
                    existing_height.weight = height_item_data["weight"]
                    existing_height.min_value = height_item_data.get("min_value")
                    existing_height.max_value = height_item_data.get("max_value")
                    db.commit()
                    db.refresh(existing_height)
                else:
                    service.create_standard_item(version_id, height_item_data)
                
                # 检查体重项目是否存在
                existing_weight = db.query(NationalStandardItem).filter(
                    NationalStandardItem.version_id == version_id,
                    NationalStandardItem.item_code == "weight",
                    NationalStandardItem.grade == grade,
                    NationalStandardItem.gender == gender
                ).first()
                
                if existing_weight:
                    existing_weight.scoring_criteria = weight_item_data["scoring_criteria"]
                    existing_weight.weight = weight_item_data["weight"]
                    existing_weight.min_value = weight_item_data.get("min_value")
                    existing_weight.max_value = weight_item_data.get("max_value")
                    db.commit()
                    db.refresh(existing_weight)
                else:
                    service.create_standard_item(version_id, weight_item_data)
                    
            except Exception as e:
                print(f"创建身高体重项目失败: {grade} {gender} - {str(e)}")
                db.rollback()

def import_vital_capacity_standard(db, version_id):
    """导入肺活量标准"""
    service = NationalStandardsService(db)
    
    # 男生肺活量标准
    vital_male_file = "d:\\github\\sporttools\\国家学生体质健康标准\\评分表\\国家学生体质健康标准-评分表_表1-3男生肺活量单项评分表（单位 毫升）.csv"
    vital_male_data = import_csv_data(vital_male_file)
    
    # 女生肺活量标准
    vital_female_file = "d:\\github\\sporttools\\国家学生体质健康标准\\评分表\\国家学生体质健康标准-评分表_表1-4女生肺活量单项评分表（单位 毫升）.csv"
    vital_female_data = import_csv_data(vital_female_file)
    
    # 年级映射
    grade_map = {
        '一年级': '小学一年级',
        '二年级': '小学二年级',
        '三年级': '小学三年级',
        '四年级': '小学四年级',
        '五年级': '小学五年级',
        '六年级': '小学六年级',
        '初一': '初中一年级',
        '初二': '初中二年级',
        '初三': '初中三年级',
        '高一': '高中一年级',
        '高二': '高中二年级',
        '高三': '高中三年级',
        '大一': '大学',
        '大二': '大学',
        '大三': '大学',
        '大四': '大学'
    }
    
    for gender, vital_data in [('男', vital_male_data), ('女', vital_female_data)]:
        # 年级列表
        grade_keys = vital_data[0][2:15]  # 一年级到高三，以及第二行的大二、大四
        
        # 处理年级映射
        grades = []
        for grade_key in grade_keys:
            grades.append(grade_map.get(grade_key, grade_key))
        
        # 添加缺失的大学年级（大一到大四）
        # 注意：数据文件中大学年级可能分布在不同位置，需要特殊处理
        grades = grades[:12] + ['大学', '大学', '大学', '大学']  # 确保16个年级
        
        # 初始化每个年级的评分标准字典
        grade_criteria = {}
        for grade in grades:
            grade_criteria[grade] = {}
        
        current_level = ""
        
        # 遍历所有数据行
        for row in vital_data[2:]:
            if len(row) < 15:
                continue
                
            # 更新当前等级
            if row[0]:
                current_level = row[0]
            
            # 处理得分
            if row[1]:
                score = int(float(row[1]))
            else:
                continue
            
            # 处理每个年级的数据
            for i in range(2, 16):
                if i >= len(row):
                    continue
                    
                value = row[i]
                if not value:
                    continue
                    
                grade = grades[i-2]
                grade_criteria[grade][current_level] = {
                    "min_value": float(value),
                    "score": score
                }
        
        # 导入每个年级的数据
        for grade, criteria in grade_criteria.items():
            if not criteria:
                continue
                
            item_data = {
                "item_code": "vital_capacity",
                "item_name": "肺活量",
                "item_type": StandardItemType.REQUIRED.value,
                "grade": grade,
                "gender": gender,
                "unit": "ml",
                "min_value": 500.0,
                "max_value": 6000.0,
                "test_method": "使用肺活量测试仪",
                "scoring_criteria": criteria,
                "weight": 15.0,  # 国家标准中肺活量权重为15%
                "sort_order": 2
            }
            
            try:
                # 检查是否已存在
                existing_item = db.query(NationalStandardItem).filter(
                    NationalStandardItem.version_id == version_id,
                    NationalStandardItem.item_code == item_data["item_code"],
                    NationalStandardItem.grade == grade,
                    NationalStandardItem.gender == gender
                ).first()
                
                if existing_item:
                    # 更新评分标准、权重和取值范围
                    existing_item.scoring_criteria = criteria
                    existing_item.weight = item_data["weight"]
                    existing_item.sort_order = item_data["sort_order"]
                    existing_item.min_value = item_data.get("min_value")
                    existing_item.max_value = item_data.get("max_value")
                    db.commit()
                    db.refresh(existing_item)
                else:
                        # 创建新项目
                    service.create_standard_item(version_id, item_data)
            except Exception as e:
                print(f"导入肺活量标准失败: {grade} {gender} - {str(e)}")
                db.rollback()

def import_50m_run_standard(db, version_id):
    """导入50米跑标准"""
    service = NationalStandardsService(db)
    
    # 男生50米跑标准
    run50m_male_file = "d:\\github\\sporttools\\国家学生体质健康标准\\评分表\\国家学生体质健康标准-评分表_表1-5 男生50米跑单项评分表（单位 秒）.csv"
    run50m_male_data = import_csv_data(run50m_male_file)
    
    # 女生50米跑标准
    run50m_female_file = "d:\\github\\sporttools\\国家学生体质健康标准\\评分表\\国家学生体质健康标准-评分表_表1-6  女生50米跑单项评分表（单位 秒）.csv"
    run50m_female_data = import_csv_data(run50m_female_file)
    
    # 年级映射
    grade_map = {
        '一年级': '小学一年级',
        '二年级': '小学二年级',
        '三年级': '小学三年级',
        '四年级': '小学四年级',
        '五年级': '小学五年级',
        '六年级': '小学六年级',
        '初一': '初中一年级',
        '初二': '初中二年级',
        '初三': '初中三年级',
        '高一': '高中一年级',
        '高二': '高中二年级',
        '高三': '高中三年级',
        '大一': '大学',
        '大二': '大学',
        '大三': '大学',
        '大四': '大学'
    }
    
    for gender, run50m_data in [('男', run50m_male_data), ('女', run50m_female_data)]:
        # 年级列表
        grade_keys = run50m_data[0][2:15]  # 一年级到高三，以及第二行的大二、大四
        
        # 处理年级映射
        grades = []
        for grade_key in grade_keys:
            grades.append(grade_map.get(grade_key, grade_key))
        
        # 添加缺失的大学年级（大一到大四）
        grades = grades[:12] + ['大学', '大学', '大学', '大学']  # 确保16个年级
        
        # 初始化每个年级的评分标准字典
        grade_criteria = {}
        for grade in grades:
            grade_criteria[grade] = {}
        
        current_level = ""
        
        # 遍历所有数据行
        for row in run50m_data[2:]:
            if len(row) < 15:
                continue
                
            # 更新当前等级
            if row[0]:
                current_level = row[0]
            
            # 处理得分
            if row[1]:
                score = int(float(row[1]))
            else:
                continue
            
            # 处理每个年级的数据
            for i in range(2, 16):
                if i >= len(row):
                    continue
                    
                value = row[i]
                if not value:
                    continue
                    
                grade = grades[i-2]
                grade_criteria[grade][current_level] = {
                    "max_time": float(value),
                    "score": score
                }
        
        # 导入每个年级的数据
        for grade, criteria in grade_criteria.items():
            if not criteria:
                continue
                
            item_data = {
                "item_code": "run_50m",
                "item_name": "50米跑",
                "item_type": StandardItemType.REQUIRED.value,
                "grade": grade,
                "gender": gender,
                "unit": "秒",
                "min_value": 5.0,
                "max_value": 15.0,
                "test_method": "标准跑道，电子计时",
                "scoring_criteria": criteria,
                "weight": 20.0,  # 国家标准中50米跑权重为20%
                "sort_order": 3
            }
            
            try:
                # 检查是否已存在
                existing_item = db.query(NationalStandardItem).filter(
                    NationalStandardItem.version_id == version_id,
                    NationalStandardItem.item_code == item_data["item_code"],
                    NationalStandardItem.grade == grade,
                    NationalStandardItem.gender == gender
                ).first()
                
                if existing_item:
                    # 更新评分标准、权重和取值范围
                    existing_item.scoring_criteria = criteria
                    existing_item.weight = item_data["weight"]
                    existing_item.sort_order = item_data["sort_order"]
                    existing_item.min_value = item_data.get("min_value")
                    existing_item.max_value = item_data.get("max_value")
                    db.commit()
                    db.refresh(existing_item)
                else:
                # 创建新项目
                    service.create_standard_item(version_id, item_data)
            except Exception as e:
                print(f"导入50米跑标准失败: {grade} {gender} - {str(e)}")
                db.rollback()

def import_sit_and_reach_standard(db, version_id):
    """导入坐位体前屈标准"""
    service = NationalStandardsService(db)
    
    # 男生坐位体前屈标准
    sit_male_file = "d:\github\sporttools\国家学生体质健康标准\评分表\国家学生体质健康标准-评分表_表1-7  男生坐位体前屈单项评分表（单位 厘米）.csv"
    sit_male_data = import_csv_data(sit_male_file)
    
    # 女生坐位体前屈标准
    sit_female_file = "d:\github\sporttools\国家学生体质健康标准\评分表\国家学生体质健康标准-评分表_表1-8  女生坐位体前屈单项评分表（单位 厘米）.csv"
    sit_female_data = import_csv_data(sit_female_file)
    
    # 年级映射
    grade_map = {
        '一年级': '小学一年级',
        '二年级': '小学二年级',
        '三年级': '小学三年级',
        '四年级': '小学四年级',
        '五年级': '小学五年级',
        '六年级': '小学六年级',
        '初一': '初中一年级',
        '初二': '初中二年级',
        '初三': '初中三年级',
        '高一': '高中一年级',
        '高二': '高中二年级',
        '高三': '高中三年级',
        '大一': '大学',
        '大二': '大学',
        '大三': '大学',
        '大四': '大学'
    }
    
    for gender, sit_data in [('男', sit_male_data), ('女', sit_female_data)]:
        # 年级列表
        grade_keys = sit_data[0][2:15]  # 一年级到高三，以及第二行的大二、大四
        
        # 处理年级映射
        grades = []
        for grade_key in grade_keys:
            grades.append(grade_map.get(grade_key, grade_key))
        
        # 添加缺失的大学年级（大一到大四）
        grades = grades[:12] + ['大学', '大学', '大学', '大学']  # 确保16个年级
        
        # 初始化每个年级的评分标准字典
        grade_criteria = {}
        for grade in grades:
            grade_criteria[grade] = {}
        
        current_level = ""
        
        # 遍历所有数据行
        for row in sit_data[2:]:
            if len(row) < 15:
                continue
                
            # 更新当前等级
            if row[0]:
                current_level = row[0]
            
            # 处理得分
            if row[1]:
                score = int(float(row[1]))
            else:
                continue
            
            # 处理每个年级的数据
            for i in range(2, 16):
                if i >= len(row):
                    continue
                    
                value = row[i]
                if not value:
                    continue
                    
                grade = grades[i-2]
                grade_criteria[grade][current_level] = {
                    "min_distance": float(value),
                    "score": score
                }
        
        # 导入每个年级的数据
        for grade, criteria in grade_criteria.items():
            if not criteria:
                continue
                
            item_data = {
                "item_code": "sit_and_reach",
                "item_name": "坐位体前屈",
                "item_type": StandardItemType.REQUIRED.value,
                "grade": grade,
                "gender": gender,
                "unit": "cm",
                "min_value": -20.0,
                "max_value": 30.0,
                "test_method": "标准坐位体前屈测试仪",
                "scoring_criteria": criteria,
                "weight": 10.0,  # 国家标准中坐位体前屈权重为10%
                "sort_order": 4
            }
            
            try:
                # 检查是否已存在
                existing_item = db.query(NationalStandardItem).filter(
                    NationalStandardItem.version_id == version_id,
                    NationalStandardItem.item_code == item_data["item_code"],
                    NationalStandardItem.grade == grade,
                    NationalStandardItem.gender == gender
                ).first()
                
                if existing_item:
                    # 更新评分标准和权重
                    existing_item.scoring_criteria = criteria
                    existing_item.weight = item_data["weight"]
                    existing_item.sort_order = item_data["sort_order"]
                    db.commit()
                    db.refresh(existing_item)
                else:
                    # 创建新项目
                    service.create_standard_item(version_id, item_data)
            except Exception as e:
                print(f"导入坐位体前屈标准失败: {grade} {gender} - {str(e)}")
                db.rollback()

def import_skip_rope_standard(db, version_id):
    """导入跳绳标准"""
    service = NationalStandardsService(db)
    
    # 男生跳绳标准
    skip_male_file = "d:\github\sporttools\国家学生体质健康标准\评分表\国家学生体质健康标准-评分表_表1-9  男生一分钟跳绳单项评分表（单位 次）.csv"
    skip_male_data = import_csv_data(skip_male_file)
    
    # 女生跳绳标准
    skip_female_file = "d:\github\sporttools\国家学生体质健康标准\评分表\国家学生体质健康标准-评分表_表1-10  女生一分钟跳绳单项评分表（单位 次）.csv"
    skip_female_data = import_csv_data(skip_female_file)
    
    # 年级映射
    grade_map = {
        '一年级': '小学一年级',
        '二年级': '小学二年级',
        '三年级': '小学三年级',
        '四年级': '小学四年级',
        '五年级': '小学五年级',
        '六年级': '小学六年级'
    }
    
    for gender, skip_data in [('男', skip_male_data), ('女', skip_female_data)]:
        # 年级列表
        grade_keys = skip_data[0][2:8]  # 一年级到六年级
        
        # 处理年级映射
        grades = []
        for grade_key in grade_keys:
            grades.append(grade_map.get(grade_key, grade_key))
        
        # 初始化每个年级的评分标准字典
        grade_criteria = {}
        for grade in grades:
            grade_criteria[grade] = {}
        
        current_level = ""
        
        # 遍历所有数据行
        for row in skip_data[2:]:
            if len(row) < 8:
                continue
                
            # 更新当前等级
            if row[0]:
                current_level = row[0]
            
            # 处理得分
            if row[1]:
                score = int(float(row[1]))
            else:
                continue
            
            # 处理每个年级的数据
            for i in range(2, 8):
                if i >= len(row):
                    continue
                    
                value = row[i]
                if not value:
                    continue
                    
                grade = grades[i-2]
                grade_criteria[grade][current_level] = {
                    "min_count": float(value),
                    "score": score
                }
        
        # 导入每个年级的数据
        for grade, criteria in grade_criteria.items():
            if not criteria:
                continue
                
            item_data = {
                "item_code": "skip_rope",
                "item_name": "跳绳",
                "item_type": StandardItemType.OPTIONAL.value,
                "grade": grade,
                "gender": gender,
                "unit": "次/分钟",
                "min_value": 0.0,
                "max_value": 200.0,
                "test_method": "1分钟跳绳测试",
                "scoring_criteria": criteria,
                "weight": 20.0,  # 国家标准中跳绳权重为20%
                "sort_order": 5
            }
            
            try:
                # 检查是否已存在
                existing_item = db.query(NationalStandardItem).filter(
                    NationalStandardItem.version_id == version_id,
                    NationalStandardItem.item_code == item_data["item_code"],
                    NationalStandardItem.grade == grade,
                    NationalStandardItem.gender == gender
                ).first()
                
                if existing_item:
                    # 更新评分标准和权重
                    existing_item.scoring_criteria = criteria
                    existing_item.weight = item_data["weight"]
                    existing_item.sort_order = item_data["sort_order"]
                    db.commit()
                    db.refresh(existing_item)
                else:
                    # 创建新项目
                    service.create_standard_item(version_id, item_data)
            except Exception as e:
                print(f"导入跳绳标准失败: {grade} {gender} - {str(e)}")
                db.rollback()

def import_standing_long_jump_standard(db, version_id):
    """导入立定跳远标准"""
    service = NationalStandardsService(db)
    
    # 男生立定跳远标准
    jump_male_file = "d:\github\sporttools\国家学生体质健康标准\评分表\国家学生体质健康标准-评分表_表1-11  男生立定跳远单项评分表（单位 厘米）.csv"
    jump_male_data = import_csv_data(jump_male_file)
    
    # 女生立定跳远标准
    jump_female_file = "d:\github\sporttools\国家学生体质健康标准\评分表\国家学生体质健康标准-评分表_表1-12  女生立定跳远单项评分表（单位 厘米）.csv"
    jump_female_data = import_csv_data(jump_female_file)
    
    # 年级映射
    grade_map = {
        '初一': '初中一年级',
        '初二': '初中二年级',
        '初三': '初中三年级',
        '高一': '高中一年级',
        '高二': '高中二年级',
        '高三': '高中三年级',
        '大一大二': '大学',
        '大三大四': '大学'
    }
    
    for gender, jump_data in [('男', jump_male_data), ('女', jump_female_data)]:
        # 年级列表
        grade_keys = jump_data[0][2:10]  # 初一到大三大四
        
        # 处理年级映射
        grades = []
        for grade_key in grade_keys:
            grades.append(grade_map.get(grade_key, grade_key))
        
        # 初始化每个年级的评分标准字典
        grade_criteria = {}
        for grade in grades:
            grade_criteria[grade] = {}
        
        current_level = ""
        
        # 遍历所有数据行
        for row in jump_data[2:]:
            if len(row) < 10:
                continue
                
            # 更新当前等级
            if row[0]:
                current_level = row[0]
            
            # 处理得分
            if row[1]:
                score = int(float(row[1]))
            else:
                continue
            
            # 处理每个年级的数据
            for i in range(2, 10):
                if i >= len(row):
                    continue
                    
                value = row[i]
                if not value:
                    continue
                    
                grade = grades[i-2]
                grade_criteria[grade][current_level] = {
                    "min_distance": float(value),
                    "score": score
                }
        
        # 导入每个年级的数据
        for grade, criteria in grade_criteria.items():
            if not criteria:
                continue
                
            item_data = {
                "item_code": "standing_long_jump",
                "item_name": "立定跳远",
                "item_type": StandardItemType.OPTIONAL.value,
                "grade": grade,
                "gender": gender,
                "unit": "cm",
                "min_value": 50.0,
                "max_value": 250.0,
                "test_method": "标准立定跳远测试",
                "scoring_criteria": criteria,
                "weight": 20.0,  # 国家标准中立定跳远权重为20%
                "sort_order": 6
            }
            
            try:
                # 检查是否已存在
                existing_item = db.query(NationalStandardItem).filter(
                    NationalStandardItem.version_id == version_id,
                    NationalStandardItem.item_code == item_data["item_code"],
                    NationalStandardItem.grade == grade,
                    NationalStandardItem.gender == gender
                ).first()
                
                if existing_item:
                    # 更新评分标准和权重
                    existing_item.scoring_criteria = criteria
                    existing_item.weight = item_data["weight"]
                    existing_item.sort_order = item_data["sort_order"]
                    db.commit()
                    db.refresh(existing_item)
                else:
                    # 创建新项目
                    service.create_standard_item(version_id, item_data)
            except Exception as e:
                print(f"导入立定跳远标准失败: {grade} {gender} - {str(e)}")
                db.rollback()

def import_sit_up_pull_up_standard(db, version_id):
    """导入仰卧起坐/引体向上标准"""
    service = NationalStandardsService(db)
    
    # 男生仰卧起坐/引体向上标准
    male_file = "d:\github\sporttools\国家学生体质健康标准\评分表\国家学生体质健康标准-评分表_表1-13  男生一分钟仰卧起坐、引体向上单项评分表（单位 次.csv"
    male_data = import_csv_data(male_file)
    
    # 女生仰卧起坐标准
    female_file = "d:\github\sporttools\国家学生体质健康标准\评分表\国家学生体质健康标准-评分表_表1-14  女生一分钟仰卧起坐单项评分表（单位 次）.csv"
    female_data = import_csv_data(female_file)
    
    # 年级映射
    grade_map = {
        '三年级': '小学三年级',
        '四年级': '小学四年级',
        '五年级': '小学五年级',
        '六年级': '小学六年级',
        '初一': '初中一年级',
        '初二': '初中二年级',
        '初三': '初中三年级',
        '高一': '高中一年级',
        '高二': '高中二年级',
        '高三': '高中三年级',
        '大一': '大学',
        '大二': '大学',
        '大三': '大学',
        '大四': '大学'
    }
    
    # 处理男生数据
    def process_male_data():
        # 年级列表
        grade_keys = male_data[0][2:15]  # 三年级到高三，以及第二行的大二、大四
        
        # 处理年级映射，补充完整大学年级
        grades = []
        for grade_key in grade_keys:
            grades.append(grade_map.get(grade_key, grade_key))
        grades = grades[:11] + ['大学', '大学', '大学', '大学']  # 确保15个年级
        
        # 初始化每个年级的评分标准字典
        grade_criteria = {
            'sit_up': {},  # 仰卧起坐（男生小学）
            'pull_up': {}   # 引体向上（男生初中到大学）
        }
        
        # 初始化小学年级（仰卧起坐）
        for grade in ['小学三年级', '小学四年级', '小学五年级', '小学六年级']:
            grade_criteria['sit_up'][grade] = {}
        
        # 初始化初中到大学年级（引体向上）
        for grade in ['初中一年级', '初中二年级', '初中三年级', '高中一年级', '高中二年级', '高中三年级', '大学']:
            grade_criteria['pull_up'][grade] = {}
        
        current_level = ""
        
        # 遍历所有数据行
        for row in male_data[2:]:
            if len(row) < 14:
                continue
                
            # 更新当前等级
            if row[0]:
                current_level = row[0]
            
            # 处理得分
            if row[1]:
                score = int(float(row[1]))
            else:
                continue
            
            # 处理三年级到六年级（仰卧起坐）
            for i in range(2, 6):
                if i >= len(row):
                    continue
                    
                value = row[i]
                if not value:
                    continue
                    
                grade_key = male_data[0][i]
                grade = grade_map.get(grade_key, grade_key)
                grade_criteria['sit_up'][grade][current_level] = {
                    "min_count": float(value),
                    "score": score
                }
            
            # 处理初一到高三（引体向上）
            for i in range(6, 12):
                if i >= len(row):
                    continue
                    
                value = row[i]
                if not value:
                    continue
                    
                grade_key = male_data[0][i]
                grade = grade_map.get(grade_key, grade_key)
                grade_criteria['pull_up'][grade][current_level] = {
                    "min_count": float(value),
                    "score": score
                }
            
            # 处理大学（引体向上）
            # 大一
            if len(row) > 12 and row[12]:
                grade_criteria['pull_up']['大学'][current_level] = {
                    "min_count": float(row[12]),
                    "score": score
                }
            # 大三
            if len(row) > 14 and row[14]:
                grade_criteria['pull_up']['大学'][current_level] = {
                    "min_count": float(row[14]),
                    "score": score
                }
        
        # 导入男生仰卧起坐数据
        for grade, criteria in grade_criteria['sit_up'].items():
            if not criteria:
                continue
                
            item_data = {
                "item_code": "sit_up",
                "item_name": "一分钟仰卧起坐",
                "item_type": StandardItemType.OPTIONAL.value,
                "grade": grade,
                "gender": "男",
                "unit": "次/分钟",
                "min_value": 0.0,
                "max_value": 80.0,
                "test_method": "1分钟仰卧起坐测试",
                "scoring_criteria": criteria,
                "weight": 10.0,  # 国家标准中仰卧起坐权重为10%
                "sort_order": 7
            }
            
            try:
                existing_item = db.query(NationalStandardItem).filter(
                    NationalStandardItem.version_id == version_id,
                    NationalStandardItem.item_code == item_data["item_code"],
                    NationalStandardItem.grade == grade,
                    NationalStandardItem.gender == "男"
                ).first()
                
                if existing_item:
                    existing_item.scoring_criteria = criteria
                    existing_item.weight = item_data["weight"]
                    existing_item.sort_order = item_data["sort_order"]
                    db.commit()
                    db.refresh(existing_item)
                else:
                    service.create_standard_item(version_id, item_data)
            except Exception as e:
                print(f"导入男生仰卧起坐标准失败: {grade} - {str(e)}")
                db.rollback()
        
        # 导入男生引体向上数据
        for grade, criteria in grade_criteria['pull_up'].items():
            if not criteria:
                continue
                
            item_data = {
                "item_code": "pull_up",
                "item_name": "引体向上",
                "item_type": StandardItemType.OPTIONAL.value,
                "grade": grade,
                "gender": "男",
                "unit": "次",
                "min_value": 0.0,
                "max_value": 30.0,
                "test_method": "引体向上测试",
                "scoring_criteria": criteria,
                "weight": 10.0,  # 国家标准中引体向上权重为10%
                "sort_order": 8
            }
            
            try:
                existing_item = db.query(NationalStandardItem).filter(
                    NationalStandardItem.version_id == version_id,
                    NationalStandardItem.item_code == item_data["item_code"],
                    NationalStandardItem.grade == grade,
                    NationalStandardItem.gender == "男"
                ).first()
                
                if existing_item:
                    existing_item.scoring_criteria = criteria
                    existing_item.weight = item_data["weight"]
                    existing_item.sort_order = item_data["sort_order"]
                    db.commit()
                    db.refresh(existing_item)
                else:
                    service.create_standard_item(version_id, item_data)
            except Exception as e:
                print(f"导入男生引体向上标准失败: {grade} - {str(e)}")
                db.rollback()
    
    # 处理女生数据（全部是仰卧起坐）
    def process_female_data():
        # 年级列表
        grade_keys = female_data[0][2:15]  # 三年级到高三，以及第二行的大二、大四
        
        # 处理年级映射，补充完整大学年级
        grades = []
        for grade_key in grade_keys:
            grades.append(grade_map.get(grade_key, grade_key))
        grades = grades[:11] + ['大学', '大学', '大学', '大学']  # 确保15个年级
        
        # 初始化每个年级的评分标准字典
        grade_criteria = {}
        for grade in ['小学三年级', '小学四年级', '小学五年级', '小学六年级', 
                     '初中一年级', '初中二年级', '初中三年级', 
                     '高中一年级', '高中二年级', '高中三年级', '大学']:
            grade_criteria[grade] = {}
        
        current_level = ""
        
        # 遍历所有数据行
        for row in female_data[2:]:
            if len(row) < 14:
                continue
                
            # 更新当前等级
            if row[0]:
                current_level = row[0]
            
            # 处理得分
            if row[1]:
                score = int(float(row[1]))
            else:
                continue
            
            # 处理三年级到六年级
            for i in range(2, 6):
                if i >= len(row):
                    continue
                    
                value = row[i]
                if not value:
                    continue
                    
                grade_key = female_data[0][i]
                grade = grade_map.get(grade_key, grade_key)
                grade_criteria[grade][current_level] = {
                    "min_count": float(value),
                    "score": score
                }
            
            # 处理初一到高三
            for i in range(6, 12):
                if i >= len(row):
                    continue
                    
                value = row[i]
                if not value:
                    continue
                    
                grade_key = female_data[0][i]
                grade = grade_map.get(grade_key, grade_key)
                grade_criteria[grade][current_level] = {
                    "min_count": float(value),
                    "score": score
                }
            
            # 处理大学
            # 大一
            if len(row) > 12 and row[12]:
                grade_criteria['大学'][current_level] = {
                    "min_count": float(row[12]),
                    "score": score
                }
            # 大三
            if len(row) > 14 and row[14]:
                grade_criteria['大学'][current_level] = {
                    "min_count": float(row[14]),
                    "score": score
                }
        
        # 导入女生仰卧起坐数据
        for grade, criteria in grade_criteria.items():
            if not criteria:
                continue
                
            item_data = {
                "item_code": "sit_up",
                "item_name": "一分钟仰卧起坐",
                "item_type": StandardItemType.OPTIONAL.value,
                "grade": grade,
                "gender": "女",
                "unit": "次/分钟",
                "min_value": 0.0,
                "max_value": 80.0,
                "test_method": "1分钟仰卧起坐测试",
                "scoring_criteria": criteria,
                "weight": 10.0,  # 国家标准中仰卧起坐权重为10%
                "sort_order": 7
            }
            
            try:
                existing_item = db.query(NationalStandardItem).filter(
                    NationalStandardItem.version_id == version_id,
                    NationalStandardItem.item_code == item_data["item_code"],
                    NationalStandardItem.grade == grade,
                    NationalStandardItem.gender == "女"
                ).first()
                
                if existing_item:
                    existing_item.scoring_criteria = criteria
                    existing_item.weight = item_data["weight"]
                    existing_item.sort_order = item_data["sort_order"]
                    db.commit()
                    db.refresh(existing_item)
                else:
                    service.create_standard_item(version_id, item_data)
            except Exception as e:
                print(f"导入女生仰卧起坐标准失败: {grade} - {str(e)}")
                db.rollback()
    
    # 执行数据处理
    process_male_data()
    process_female_data()

def import_endurance_run_standard(db, version_id):
    """导入耐力跑标准"""
    service = NationalStandardsService(db)
    
    # 男生耐力跑标准
    male_file = "d:\github\sporttools\国家学生体质健康标准\评分表\国家学生体质健康标准-评分表_表1-15  男生耐力跑单项评分表（单位 分·秒）.csv"
    male_data = import_csv_data(male_file)
    
    # 女生耐力跑标准
    female_file = "d:\github\sporttools\国家学生体质健康标准\评分表\国家学生体质健康标准-评分表_表1-16  女生耐力跑单项评分表（单位 分·秒）.csv"
    female_data = import_csv_data(female_file)
    
    # 年级映射
    grade_map = {
        '五年级': '小学五年级',
        '六年级': '小学六年级',
        '初一': '初中一年级',
        '初二': '初中二年级',
        '初三': '初中三年级',
        '高一': '高中一年级',
        '高二': '高中二年级',
        '高三': '高中三年级',
        '大一': '大学',
        '大二': '大学',
        '大三': '大学',
        '大四': '大学'
    }
    
    # 处理耐力跑数据
    def process_endurance_data(gender, data):
        # 年级列表
        grade_keys = data[0][2:13]  # 五年级到高三，以及第二行的大二、大四
        
        # 处理年级映射，补充完整大学年级
        grades = []
        for grade_key in grade_keys:
            grades.append(grade_map.get(grade_key, grade_key))
        grades = grades[:9] + ['大学', '大学', '大学', '大学']  # 确保13个年级
        
        # 初始化每个年级的评分标准字典
        grade_criteria = {
            'run_50x8': {},  # 50米×8往返跑（小学）
            'run_1000': {},   # 1000米跑（男生初中到大学）
            'run_800': {}     # 800米跑（女生初中到大学）
        }
        
        # 初始化小学年级（50米×8往返跑）
        for grade in ['小学五年级', '小学六年级']:
            grade_criteria['run_50x8'][grade] = {}
        
        # 初始化初中到大学年级
        if gender == '男':
            # 男生：1000米跑
            for grade in ['初中一年级', '初中二年级', '初中三年级', '高中一年级', '高中二年级', '高中三年级', '大学']:
                grade_criteria['run_1000'][grade] = {}
        else:
            # 女生：800米跑
            for grade in ['初中一年级', '初中二年级', '初中三年级', '高中一年级', '高中二年级', '高中三年级', '大学']:
                grade_criteria['run_800'][grade] = {}
        
        current_level = ""
        
        # 遍历所有数据行
        for row in data[2:]:
            if len(row) < 12:
                continue
                
            # 更新当前等级
            if row[0]:
                current_level = row[0]
            
            # 处理得分
            if row[1]:
                score = int(float(row[1]))
            else:
                continue
            
            # 处理五年级和六年级（50米×8往返跑）
            for i in range(2, 4):
                if i >= len(row):
                    continue
                    
                time_str = row[i]
                if not time_str:
                    continue
                    
                grade_key = data[0][i]
                grade = grade_map.get(grade_key, grade_key)
                time_seconds = parse_time_str(time_str)
                
                grade_criteria['run_50x8'][grade][current_level] = {
                    "max_time": time_seconds,
                    "score": score
                }
            
            # 处理初一到高三
            for i in range(4, 10):
                if i >= len(row):
                    continue
                    
                time_str = row[i]
                if not time_str:
                    continue
                    
                grade_key = data[0][i]
                grade = grade_map.get(grade_key, grade_key)
                time_seconds = parse_time_str(time_str)
                
                if gender == '男':
                    grade_criteria['run_1000'][grade][current_level] = {
                        "max_time": time_seconds,
                        "score": score
                    }
                else:
                    grade_criteria['run_800'][grade][current_level] = {
                        "max_time": time_seconds,
                        "score": score
                    }
            
            # 处理大学
            # 大一
            if len(row) > 10 and row[10]:
                time_seconds = parse_time_str(row[10])
                if gender == '男':
                    grade_criteria['run_1000']['大学'][current_level] = {
                        "max_time": time_seconds,
                        "score": score
                    }
                else:
                    grade_criteria['run_800']['大学'][current_level] = {
                        "max_time": time_seconds,
                        "score": score
                    }
            # 大三
            if len(row) > 12 and row[12]:
                time_seconds = parse_time_str(row[12])
                if gender == '男':
                    grade_criteria['run_1000']['大学'][current_level] = {
                        "max_time": time_seconds,
                        "score": score
                    }
                else:
                    grade_criteria['run_800']['大学'][current_level] = {
                        "max_time": time_seconds,
                        "score": score
                    }
        
        # 导入50米×8往返跑数据
        for grade, criteria in grade_criteria['run_50x8'].items():
            if not criteria:
                continue
                
            item_data = {
                "item_code": "run_50x8",
                "item_name": "50米×8往返跑",
                "item_type": StandardItemType.OPTIONAL.value,
                "grade": grade,
                "gender": gender,
                "unit": "秒",
                "test_method": "50米×8往返跑测试",
                "scoring_criteria": criteria,
                "weight": 20.0,  # 国家标准中50米×8往返跑权重为20%
                "sort_order": 9
            }
            
            try:
                existing_item = db.query(NationalStandardItem).filter(
                    NationalStandardItem.version_id == version_id,
                    NationalStandardItem.item_code == item_data["item_code"],
                    NationalStandardItem.grade == grade,
                    NationalStandardItem.gender == gender
                ).first()
                
                if existing_item:
                    existing_item.scoring_criteria = criteria
                    existing_item.weight = item_data["weight"]
                    existing_item.sort_order = item_data["sort_order"]
                    db.commit()
                    db.refresh(existing_item)
                else:
                    service.create_standard_item(version_id, item_data)
            except Exception as e:
                print(f"导入{gender}生50米×8往返跑标准失败: {grade} - {str(e)}")
                db.rollback()
        
        # 导入1000米跑数据（男生）
        if gender == '男':
            for grade, criteria in grade_criteria['run_1000'].items():
                if not criteria:
                    continue
                    
                item_data = {
                "item_code": "run_1000",
                "item_name": "1000米跑",
                "item_type": StandardItemType.OPTIONAL.value,
                "grade": grade,
                "gender": "男",
                "unit": "秒",
                "test_method": "1000米跑测试",
                "scoring_criteria": criteria,
                "weight": 20.0,  # 国家标准中1000米跑权重为20%
                "sort_order": 10
            }
                
                try:
                    existing_item = db.query(NationalStandardItem).filter(
                        NationalStandardItem.version_id == version_id,
                        NationalStandardItem.item_code == item_data["item_code"],
                        NationalStandardItem.grade == grade,
                        NationalStandardItem.gender == "男"
                    ).first()
                    
                    if existing_item:
                        existing_item.scoring_criteria = criteria
                        db.commit()
                        db.refresh(existing_item)
                    else:
                        service.create_standard_item(version_id, item_data)
                except Exception as e:
                    print(f"导入男生1000米跑标准失败: {grade} - {str(e)}")
                    db.rollback()
        # 导入800米跑数据（女生）
        else:
            for grade, criteria in grade_criteria['run_800'].items():
                if not criteria:
                    continue
                    
                item_data = {
                "item_code": "run_800",
                "item_name": "800米跑",
                "item_type": StandardItemType.OPTIONAL.value,
                "grade": grade,
                "gender": "女",
                "unit": "秒",
                "test_method": "800米跑测试",
                "scoring_criteria": criteria,
                "weight": 20.0,  # 国家标准中800米跑权重为20%
                "sort_order": 10
            }
                
                try:
                    existing_item = db.query(NationalStandardItem).filter(
                        NationalStandardItem.version_id == version_id,
                        NationalStandardItem.item_code == item_data["item_code"],
                        NationalStandardItem.grade == grade,
                        NationalStandardItem.gender == "女"
                    ).first()
                    
                    if existing_item:
                        existing_item.scoring_criteria = criteria
                        db.commit()
                        db.refresh(existing_item)
                    else:
                        service.create_standard_item(version_id, item_data)
                except Exception as e:
                    print(f"导入女生800米跑标准失败: {grade} - {str(e)}")
                    db.rollback()
    
    # 执行数据处理
    process_endurance_data('男', male_data)
    process_endurance_data('女', female_data)

def main():
    """主函数"""
    db = SessionLocal()
    
    try:
        print("开始导入国家学生体质健康标准...")
        
        # 创建标准版本
        version = create_standard_version(db)
        print(f"创建/获取版本成功: {version.version_name} (ID: {version.id})")
        
        # 导入BMI标准
        print("导入BMI标准...")
        import_bmi_standard(db, version.id)
        print("BMI标准导入完成")
        
        # 导入肺活量标准
        print("导入肺活量标准...")
        import_vital_capacity_standard(db, version.id)
        print("肺活量标准导入完成")
        
        # 导入50米跑标准
        print("导入50米跑标准...")
        import_50m_run_standard(db, version.id)
        print("50米跑标准导入完成")
        
        # 导入坐位体前屈标准
        print("导入坐位体前屈标准...")
        import_sit_and_reach_standard(db, version.id)
        print("坐位体前屈标准导入完成")
        
        # 导入跳绳标准
        print("导入跳绳标准...")
        import_skip_rope_standard(db, version.id)
        print("跳绳标准导入完成")
        
        # 导入立定跳远标准
        print("导入立定跳远标准...")
        import_standing_long_jump_standard(db, version.id)
        print("立定跳远标准导入完成")
        
        # 导入仰卧起坐/引体向上标准
        print("导入仰卧起坐/引体向上标准...")
        import_sit_up_pull_up_standard(db, version.id)
        print("仰卧起坐/引体向上标准导入完成")
        
        # 导入耐力跑标准
        print("导入耐力跑标准...")
        import_endurance_run_standard(db, version.id)
        print("耐力跑标准导入完成")
        
        print("\n国家学生体质健康标准导入完成！")
        print(f"版本: {version.version_name}")
        print(f"版本代码: {version.version_code}")
        print(f"状态: {version.status}")
        
    except Exception as e:
        print(f"导入失败: {str(e)}")
        import traceback
        traceback.print_exc()
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    main()
