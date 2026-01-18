"""
统一评分计算服务
将前端 scoringCalculator.js 的评分逻辑移植到后端
确保前后端评分结果完全一致
"""

import re
import json
import logging
from typing import Dict, Any, Optional, Tuple
from dataclasses import dataclass
from sqlalchemy.orm import Session
from models import PhysicalTest, Student
from models_national_standards import NationalStandardItem

logger = logging.getLogger(__name__)


@dataclass
class ScoreResult:
    """评分结果"""
    standard_score: float  # 标准分
    bonus_score: float     # 加分
    total_score: float     # 综合分
    grade: str             # 等级 A/B/C/D
    item_scores: Dict[str, Dict]  # 各项目得分


# 项目权重配置（根据国家标准2014年修订版）
ITEM_WEIGHTS = {
    # 小学1-2年级（5项）
    '一年级': {
        'bmi': 0.15, 'vital_capacity': 0.15, 'run_50m': 0.20,
        'sit_and_reach': 0.30, 'skip_rope': 0.20
    },
    '二年级': {
        'bmi': 0.15, 'vital_capacity': 0.15, 'run_50m': 0.20,
        'sit_and_reach': 0.30, 'skip_rope': 0.20
    },
    # 小学3-4年级（6项）
    '三年级': {
        'bmi': 0.15, 'vital_capacity': 0.15, 'run_50m': 0.20,
        'sit_and_reach': 0.20, 'skip_rope': 0.20, 'sit_up': 0.10
    },
    '四年级': {
        'bmi': 0.15, 'vital_capacity': 0.15, 'run_50m': 0.20,
        'sit_and_reach': 0.20, 'skip_rope': 0.20, 'sit_up': 0.10
    },
    # 小学5-6年级（7项）
    '五年级': {
        'bmi': 0.15, 'vital_capacity': 0.15, 'run_50m': 0.20,
        'sit_and_reach': 0.10, 'skip_rope': 0.10, 'sit_up': 0.20, 'run_50m_8x': 0.10
    },
    '六年级': {
        'bmi': 0.15, 'vital_capacity': 0.15, 'run_50m': 0.20,
        'sit_and_reach': 0.10, 'skip_rope': 0.10, 'sit_up': 0.20, 'run_50m_8x': 0.10
    },
    # 初中、高中（按性别区分）
    '初一': {
        'male': {
            'bmi': 0.15, 'vital_capacity': 0.15, 'run_50m': 0.20,
            'sit_and_reach': 0.10, 'standing_long_jump': 0.10, 'pull_up': 0.10, 'run_1000m': 0.20
        },
        'female': {
            'bmi': 0.15, 'vital_capacity': 0.15, 'run_50m': 0.20,
            'sit_and_reach': 0.10, 'standing_long_jump': 0.10, 'sit_up': 0.10, 'run_800m': 0.20
        }
    },
    '初二': {
        'male': {
            'bmi': 0.15, 'vital_capacity': 0.15, 'run_50m': 0.20,
            'sit_and_reach': 0.10, 'standing_long_jump': 0.10, 'pull_up': 0.10, 'run_1000m': 0.20
        },
        'female': {
            'bmi': 0.15, 'vital_capacity': 0.15, 'run_50m': 0.20,
            'sit_and_reach': 0.10, 'standing_long_jump': 0.10, 'sit_up': 0.10, 'run_800m': 0.20
        }
    },
    '初三': {
        'male': {
            'bmi': 0.15, 'vital_capacity': 0.15, 'run_50m': 0.20,
            'sit_and_reach': 0.10, 'standing_long_jump': 0.10, 'pull_up': 0.10, 'run_1000m': 0.20
        },
        'female': {
            'bmi': 0.15, 'vital_capacity': 0.15, 'run_50m': 0.20,
            'sit_and_reach': 0.10, 'standing_long_jump': 0.10, 'sit_up': 0.10, 'run_800m': 0.20
        }
    },
    '高一': {
        'male': {
            'bmi': 0.15, 'vital_capacity': 0.15, 'run_50m': 0.20,
            'sit_and_reach': 0.10, 'standing_long_jump': 0.10, 'pull_up': 0.10, 'run_1000m': 0.20
        },
        'female': {
            'bmi': 0.15, 'vital_capacity': 0.15, 'run_50m': 0.20,
            'sit_and_reach': 0.10, 'standing_long_jump': 0.10, 'sit_up': 0.10, 'run_800m': 0.20
        }
    },
    '高二': {
        'male': {
            'bmi': 0.15, 'vital_capacity': 0.15, 'run_50m': 0.20,
            'sit_and_reach': 0.10, 'standing_long_jump': 0.10, 'pull_up': 0.10, 'run_1000m': 0.20
        },
        'female': {
            'bmi': 0.15, 'vital_capacity': 0.15, 'run_50m': 0.20,
            'sit_and_reach': 0.10, 'standing_long_jump': 0.10, 'sit_up': 0.10, 'run_800m': 0.20
        }
    },
    '高三': {
        'male': {
            'bmi': 0.15, 'vital_capacity': 0.15, 'run_50m': 0.20,
            'sit_and_reach': 0.10, 'standing_long_jump': 0.10, 'pull_up': 0.10, 'run_1000m': 0.20
        },
        'female': {
            'bmi': 0.15, 'vital_capacity': 0.15, 'run_50m': 0.20,
            'sit_and_reach': 0.10, 'standing_long_jump': 0.10, 'sit_up': 0.10, 'run_800m': 0.20
        }
    },
}

# 附加分表（国家标准2014年修订版）
BONUS_SCORE_TABLES = {
    # 小学男生跳绳加分表 - 满分后额外次数
    'primary_male_skip_rope': {
        20: 40, 19: 38, 18: 36, 17: 34, 16: 32, 15: 30, 14: 28, 13: 26, 12: 24, 11: 22,
        10: 20, 9: 18, 8: 16, 7: 14, 6: 12, 5: 10, 4: 8, 3: 6, 2: 4, 1: 2
    },
    # 小学女生跳绳加分表
    'primary_female_skip_rope': {
        20: 40, 19: 38, 18: 36, 17: 34, 16: 32, 15: 30, 14: 28, 13: 26, 12: 24, 11: 22,
        10: 20, 9: 18, 8: 16, 7: 14, 6: 12, 5: 10, 4: 8, 3: 6, 2: 4, 1: 2
    },
    # 男生引体向上加分表
    'male_pull_up': {
        10: 10, 9: 9, 8: 8, 7: 7, 6: 6, 5: 5, 4: 4, 3: 3, 2: 2, 1: 1
    },
    # 女生仰卧起坐加分表
    'female_sit_up': {
        10: 13, 9: 12, 8: 11, 7: 10, 6: 9, 5: 8, 4: 7, 3: 6, 2: 4, 1: 2
    },
    # 男生1000米跑加分表 - 满分后快的秒数
    'male_run_1000m': {
        10: 35, 9: 32, 8: 29, 7: 26, 6: 23, 5: 20, 4: 16, 3: 12, 2: 8, 1: 4
    },
    # 女生800米跑加分表
    'female_run_800m': {
        10: 50, 9: 45, 8: 40, 7: 35, 6: 30, 5: 25, 4: 20, 3: 15, 2: 10, 1: 5
    }
}

# 反向评分项目（成绩越小越好）
REVERSE_SCORING_ITEMS = {'run_50m', 'run_800m', 'run_1000m', 'run_50m_8x', 'run_50m8x'}

# 小学年级列表
PRIMARY_GRADES = {'一年级', '二年级', '三年级', '四年级', '五年级', '六年级'}

# 项目代码映射：代码中的字段名 -> 数据库中的字段名
ITEM_CODE_MAPPING = {
    'run_50m_8x': 'run_50m8x',  # 代码用 run_50m_8x，数据库用 run_50m8x
}

# 年级名称映射：班级表格式 -> 国家标准表格式
GRADE_MAPPING = {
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
}


class ScoreCalculationService:
    """统一评分计算服务"""
    
    def __init__(self, db: Session):
        self.db = db
        self._standards_cache = {}
    
    def calculate_all_scores(self, test: PhysicalTest) -> ScoreResult:
        """
        计算所有分数 - 与前端逻辑完全一致
        
        Args:
            test: 体测记录对象
        
        Returns:
            ScoreResult: 包含标准分、加分、综合分、等级和各项得分
        """
        # 获取学生信息（包括年级）
        student_info = self._get_student_info(test.student_id)
        if not student_info:
            logger.warning(f"Student not found for test {test.id}")
            return ScoreResult(0, 0, 0, 'D', {})
        
        grade = student_info['grade']
        gender = student_info['gender']  # 'male' or 'female'
        gender_cn = '男' if gender == 'male' else '女'
        
        if not grade:
            logger.warning(f"Grade not found for student {test.student_id}")
            return ScoreResult(0, 0, 0, 'D', {})
        
        # 加载评分标准
        standards = self._load_scoring_standards(grade, gender_cn)
        
        # 计算各项目得分
        item_scores = {}
        test_items = self._extract_test_items(test)
        
        for item_code, value in test_items.items():
            if value is not None and item_code not in ('height', 'weight'):
                item_scores[item_code] = self._calculate_item_score(
                    item_code, value, standards, test_items
                )
        
        # 计算 BMI 得分
        if test.height and test.weight:
            bmi = self._calculate_bmi(test.height, test.weight)
            item_scores['bmi'] = self._calculate_bmi_score(bmi, standards)
        
        # 计算标准分（加权平均）
        standard_score = self._calculate_standard_score(item_scores, grade, gender)
        
        # 计算附加分
        bonus_score = self._calculate_bonus_score(
            test_items, item_scores, standards, grade, gender
        )
        
        # 计算综合分
        total_score = min(120, standard_score + bonus_score)
        
        # 计算等级
        grade_level = self._calculate_grade(total_score)
        
        return ScoreResult(
            standard_score=round(standard_score, 1),
            bonus_score=round(bonus_score, 1),
            total_score=round(total_score, 1),
            grade=grade_level,
            item_scores=item_scores
        )
    
    def _get_student_info(self, student_id: int) -> Optional[Dict]:
        """获取学生信息，包括通过班级关联获取年级"""
        from sqlalchemy import text
        
        # 使用原生SQL查询，因为模型关联可能复杂
        query = text("""
            SELECT s.id, s.real_name, s.gender, c.grade, c.class_name
            FROM students s
            LEFT JOIN student_class_relations scr ON s.id = scr.student_id AND scr.is_current = 1
            LEFT JOIN classes c ON scr.class_id = c.id
            WHERE s.id = :student_id
        """)
        
        result = self.db.execute(query, {'student_id': student_id}).fetchone()
        
        if not result:
            return None
        
        return {
            'id': result[0],
            'real_name': result[1],
            'gender': result[2],
            'grade': result[3],
            'class_name': result[4]
        }
    
    def _load_scoring_standards(self, grade: str, gender_cn: str) -> Dict[str, Any]:
        """加载评分标准"""
        # 将班级表年级格式转换为国家标准表年级格式
        standard_grade = GRADE_MAPPING.get(grade, grade)
        
        cache_key = f"{standard_grade}_{gender_cn}"
        if cache_key in self._standards_cache:
            return self._standards_cache[cache_key]
        
        items = self.db.query(NationalStandardItem).filter(
            NationalStandardItem.grade == standard_grade,
            NationalStandardItem.gender == gender_cn
        ).all()
        
        standards = {}
        for item in items:
            scoring_table = item.scoring_table
            if isinstance(scoring_table, str):
                try:
                    scoring_table = json.loads(scoring_table)
                except:
                    scoring_table = {}
            standards[item.item_code] = {
                'scoringTable': scoring_table,
                'item_name': item.item_name
            }
        
        self._standards_cache[cache_key] = standards
        return standards
    
    def _extract_test_items(self, test: PhysicalTest) -> Dict[str, Any]:
        """提取测试项目数据"""
        return {
            'height': test.height,
            'weight': test.weight,
            'vital_capacity': test.vital_capacity,
            'run_50m': test.run_50m,
            'sit_and_reach': test.sit_and_reach,
            'standing_long_jump': test.standing_long_jump,
            'skip_rope': test.skip_rope,
            'sit_up': test.sit_up,
            'pull_up': test.pull_up,
            'run_800m': test.run_800m,
            'run_1000m': test.run_1000m,
            'run_50m_8x': test.run_50m_8x,
        }
    
    def _calculate_bmi(self, height: float, weight: float) -> float:
        """计算 BMI"""
        if not height or not weight or height <= 0:
            return 0
        height_m = height / 100
        bmi = weight / (height_m ** 2)
        return round(bmi, 1)
    
    def _parse_time_to_decimal(self, time_str: str) -> Optional[float]:
        """
        将时间字符串转换为分.秒格式的小数
        支持格式:
        - "1'36\"" -> 1.60 (1分36秒 = 1.60)
        - "1′36" -> 1.60
        - "3'55\"" -> 3.92 (3分55秒 = 3.92)
        
        注意：返回的是分.秒小数格式，与数据库存储格式一致
        例如 1'36" = 1分36秒，转换为 1 + 36/60 = 1.60
        但数据库存储为 1.36，所以我们也返回 1.36 格式
        """
        if not time_str or not isinstance(time_str, str):
            return None
        
        time_str = time_str.strip().replace('"', '').replace('"', '').replace("'", "'").replace("′", "'")
        
        # 匹配 1'36 格式
        if "'" in time_str:
            parts = time_str.split("'")
            if len(parts) == 2:
                try:
                    minutes = int(parts[0])
                    seconds = int(parts[1]) if parts[1] else 0
                    # 返回分.秒格式 (1分36秒 = 1.36)
                    return float(f"{minutes}.{seconds:02d}")
                except (ValueError, TypeError):
                    pass
        
        # 尝试直接解析为数字
        try:
            return float(time_str)
        except (ValueError, TypeError):
            return None
    
    def _is_time_format(self, value_str: str) -> bool:
        """检查是否是时间格式（包含分秒符号）"""
        if not isinstance(value_str, str):
            return False
        return any(c in value_str for c in ("'", "'", "′", '"', '"'))

    def _parse_range_value(self, range_str: str, value: float) -> bool:
        """
        解析范围格式并判断值是否在范围内
        支持格式：
        - "13.5~18.1" - 范围
        - "≤14.3" - 小于等于
        - "≥24.2" - 大于等于
        - "≤13.4;18.2~20.3" - 多个条件（分号分隔）
        """
        conditions = range_str.split(';')
        
        for cond in conditions:
            cond = cond.strip()
            
            # 处理范围格式 "13.5~18.1"
            if '~' in cond:
                parts = cond.split('~')
                if len(parts) == 2:
                    try:
                        min_val = float(parts[0])
                        max_val = float(parts[1])
                        if min_val <= value <= max_val:
                            return True
                    except ValueError:
                        continue
            
            # 处理小于等于 "≤14.3"
            elif '≤' in cond:
                try:
                    threshold = float(cond.replace('≤', ''))
                    if value <= threshold:
                        return True
                except ValueError:
                    continue
            
            # 处理大于等于 "≥24.2"
            elif '≥' in cond:
                try:
                    threshold = float(cond.replace('≥', ''))
                    if value >= threshold:
                        return True
                except ValueError:
                    continue
        
        return False
    
    def _get_score_from_table(self, value: float, scoring_table: Dict, 
                               is_reverse: bool = False) -> int:
        """
        根据评分表查找对应分数
        
        Args:
            value: 成绩值（数据库格式，如 1.36 表示1分36秒）
            scoring_table: 评分表 {100: "1'36\"", 80: "1'48\"", ...} 或 {100: 2800, ...}
            is_reverse: 是否反向评分（跑步类项目）
        
        Returns:
            得分
        """
        if not scoring_table or not isinstance(scoring_table, dict):
            return 70  # 默认分数
        
        # 按分数从高到低排序
        sorted_scores = sorted(
            [int(k) for k in scoring_table.keys()], 
            reverse=True
        )
        
        if not sorted_scores:
            return 70
        
        # 检查第一个值的格式
        first_value = str(scoring_table.get(str(sorted_scores[0]), ''))
        is_range_format = any(c in first_value for c in ('~', '≤', '≥', ';'))
        is_time_format = self._is_time_format(first_value)
        
        if is_range_format:
            # BMI类型：处理范围格式
            for score in sorted_scores:
                criterion = str(scoring_table.get(str(score), ''))
                if self._parse_range_value(criterion, value):
                    return score
            # 没有匹配，返回最低分
            return sorted_scores[-1] if sorted_scores else 0
        elif is_time_format:
            # 时间格式：将评分表中的 1'36" 转换为 1.36 格式进行比较
            for score in sorted_scores:
                time_str = str(scoring_table.get(str(score), ''))
                threshold = self._parse_time_to_decimal(time_str)
                if threshold is None:
                    continue
                
                if is_reverse:
                    # 反向评分（跑步）：成绩越小越好
                    if value <= threshold:
                        return score
                else:
                    # 正向评分：成绩越大越好
                    if value >= threshold:
                        return score
            
            # 没有匹配，返回最低分
            return sorted_scores[-1] if sorted_scores else 0
        else:
            # 普通数值格式
            for score in sorted_scores:
                try:
                    threshold = float(scoring_table.get(str(score), 0))
                except (ValueError, TypeError):
                    continue
                
                if is_reverse:
                    # 反向评分（跑步）：成绩越小越好
                    if value <= threshold:
                        return score
                else:
                    # 正向评分：成绩越大越好
                    if value >= threshold:
                        return score
            
            # 没有匹配，返回最低分
            return sorted_scores[-1] if sorted_scores else 0
    
    def _calculate_item_score(self, item_code: str, value: float, 
                               standards: Dict, test_items: Dict) -> Dict:
        """计算单项得分"""
        if value is None:
            return {'score': None, 'grade': None}
        
        # 应用项目代码映射（代码字段名 -> 数据库字段名）
        db_item_code = ITEM_CODE_MAPPING.get(item_code, item_code)
        
        standard = standards.get(db_item_code)
        if not standard:
            # 尝试使用原始 item_code
            standard = standards.get(item_code)
        
        if not standard:
            # 没有评分标准，使用简化算法
            return self._calculate_item_score_simple(item_code, value)
        
        scoring_table = standard.get('scoringTable', {})
        is_reverse = item_code in REVERSE_SCORING_ITEMS or db_item_code in REVERSE_SCORING_ITEMS
        
        score = self._get_score_from_table(value, scoring_table, is_reverse)
        
        return {
            'score': score,
            'grade': self._get_grade_label(score)
        }
    
    def _calculate_bmi_score(self, bmi: float, standards: Dict) -> Dict:
        """计算 BMI 得分"""
        if bmi <= 0:
            return {'score': None, 'grade': None}
        
        bmi_standard = standards.get('bmi')
        if bmi_standard:
            scoring_table = bmi_standard.get('scoringTable', {})
            score = self._get_score_from_table(bmi, scoring_table, False)
            return {'score': score, 'grade': self._get_grade_label(score)}
        
        # 没有评分标准，使用简化算法
        # 注意：这是学生BMI标准，不是成人标准
        return {'score': 70, 'grade': '及格'}
    
    def _calculate_item_score_simple(self, item_code: str, value: float) -> Dict:
        """简化评分算法（当没有标准数据时使用）"""
        # 使用一个通用的简化评分
        score = 70  # 默认及格
        if value > 0:
            score = 75
        return {'score': score, 'grade': self._get_grade_label(score)}
    
    def _get_item_weights(self, grade: str, gender: str) -> Optional[Dict]:
        """获取项目权重配置"""
        if grade not in ITEM_WEIGHTS:
            return None
        
        weights = ITEM_WEIGHTS[grade]
        
        # 检查是否按性别区分
        if isinstance(weights, dict) and ('male' in weights or 'female' in weights):
            return weights.get(gender, weights.get('male', {}))
        
        return weights
    
    def _calculate_standard_score(self, item_scores: Dict, grade: str, 
                                   gender: str) -> float:
        """计算标准分（加权平均）"""
        weights = self._get_item_weights(grade, gender)
        if not weights:
            # 降级到简单平均
            return self._calculate_standard_score_simple(item_scores)
        
        weighted_sum = 0
        total_weight = 0
        
        for item_code, result in item_scores.items():
            score = result.get('score')
            if score is not None:
                weight = weights.get(item_code, 0)
                if weight > 0:
                    weighted_sum += score * weight
                    total_weight += weight
        
        if total_weight > 0:
            return round(weighted_sum / total_weight, 1)
        return 0
    
    def _calculate_standard_score_simple(self, item_scores: Dict) -> float:
        """简单平均计算标准分"""
        total_score = 0
        count = 0
        
        for result in item_scores.values():
            score = result.get('score')
            if score is not None:
                total_score += score
                count += 1
        
        return round(total_score / count, 1) if count > 0 else 0
    
    def _calculate_bonus_score(self, test_items: Dict, item_scores: Dict,
                                standards: Dict, grade: str, gender: str) -> float:
        """
        计算附加分
        
        根据国家标准2014年修订版：
        - 小学：跳绳，最高加20分
        - 初高中男生：引体向上 + 1000米跑，各最高加10分
        - 初高中女生：仰卧起坐 + 800米跑，各最高加10分
        - 附加分满分为20分
        """
        bonus_score = 0
        is_primary = grade in PRIMARY_GRADES
        
        if is_primary:
            # 小学：跳绳加分
            bonus_score = self._calculate_skip_rope_bonus(
                test_items, item_scores, standards, gender
            )
        else:
            # 初高中
            if gender == 'male':
                # 男生：引体向上 + 1000米跑
                bonus_score += self._calculate_pull_up_bonus(
                    test_items, item_scores, standards
                )
                bonus_score += self._calculate_run_1000m_bonus(
                    test_items, item_scores, standards
                )
            else:
                # 女生：仰卧起坐 + 800米跑
                bonus_score += self._calculate_sit_up_bonus(
                    test_items, item_scores, standards
                )
                bonus_score += self._calculate_run_800m_bonus(
                    test_items, item_scores, standards
                )
        
        # 附加分满分为20分
        return min(20, bonus_score)
    
    def _lookup_bonus_score(self, extra_value: float, table: Dict) -> int:
        """根据加分表查找对应的加分值"""
        if extra_value <= 0 or not table:
            return 0
        
        sorted_keys = sorted(table.keys(), reverse=True)
        
        for bonus_point in sorted_keys:
            threshold = table[bonus_point]
            if extra_value >= threshold:
                return bonus_point
        
        return 0
    
    def _calculate_skip_rope_bonus(self, test_items: Dict, item_scores: Dict,
                                    standards: Dict, gender: str) -> int:
        """计算跳绳加分"""
        skip_rope_result = item_scores.get('skip_rope', {})
        if not skip_rope_result.get('score') or skip_rope_result['score'] < 100:
            return 0
        
        actual_value = test_items.get('skip_rope')
        if not actual_value:
            return 0
        
        # 获取满分成绩
        excellent_value = None
        skip_rope_standard = standards.get('skip_rope', {})
        scoring_table = skip_rope_standard.get('scoringTable', {})
        if scoring_table and '100' in scoring_table:
            try:
                excellent_value = float(scoring_table['100'])
            except (ValueError, TypeError):
                pass
        
        if excellent_value and actual_value > excellent_value:
            extra_value = actual_value - excellent_value
            table_key = f"primary_{gender}_skip_rope"
            return self._lookup_bonus_score(extra_value, BONUS_SCORE_TABLES.get(table_key, {}))
        
        return 0
    
    def _calculate_pull_up_bonus(self, test_items: Dict, item_scores: Dict,
                                  standards: Dict) -> int:
        """计算引体向上加分"""
        pull_up_result = item_scores.get('pull_up', {})
        if not pull_up_result.get('score') or pull_up_result['score'] < 100:
            return 0
        
        actual_value = test_items.get('pull_up')
        if not actual_value:
            return 0
        
        excellent_value = None
        pull_up_standard = standards.get('pull_up', {})
        scoring_table = pull_up_standard.get('scoringTable', {})
        if scoring_table and '100' in scoring_table:
            try:
                excellent_value = float(scoring_table['100'])
            except (ValueError, TypeError):
                pass
        
        if excellent_value and actual_value > excellent_value:
            extra_value = actual_value - excellent_value
            return self._lookup_bonus_score(extra_value, BONUS_SCORE_TABLES['male_pull_up'])
        
        return 0
    
    def _calculate_run_1000m_bonus(self, test_items: Dict, item_scores: Dict,
                                    standards: Dict) -> int:
        """计算1000米跑加分"""
        run_1000m_result = item_scores.get('run_1000m', {})
        if not run_1000m_result.get('score') or run_1000m_result['score'] < 100:
            return 0
        
        actual_value = test_items.get('run_1000m')
        if not actual_value:
            return 0
        
        excellent_value = None
        run_1000m_standard = standards.get('run_1000m', {})
        scoring_table = run_1000m_standard.get('scoringTable', {})
        if scoring_table and '100' in scoring_table:
            try:
                excellent_value = float(scoring_table['100'])
            except (ValueError, TypeError):
                pass
        
        # 跑步是反向的：实际成绩 < 满分成绩时，计算快了多少秒
        if excellent_value and actual_value < excellent_value:
            extra_value = excellent_value - actual_value
            return self._lookup_bonus_score(extra_value, BONUS_SCORE_TABLES['male_run_1000m'])
        
        return 0
    
    def _calculate_sit_up_bonus(self, test_items: Dict, item_scores: Dict,
                                 standards: Dict) -> int:
        """计算仰卧起坐加分"""
        sit_up_result = item_scores.get('sit_up', {})
        if not sit_up_result.get('score') or sit_up_result['score'] < 100:
            return 0
        
        actual_value = test_items.get('sit_up')
        if not actual_value:
            return 0
        
        excellent_value = None
        sit_up_standard = standards.get('sit_up', {})
        scoring_table = sit_up_standard.get('scoringTable', {})
        if scoring_table and '100' in scoring_table:
            try:
                excellent_value = float(scoring_table['100'])
            except (ValueError, TypeError):
                pass
        
        if excellent_value and actual_value > excellent_value:
            extra_value = actual_value - excellent_value
            return self._lookup_bonus_score(extra_value, BONUS_SCORE_TABLES['female_sit_up'])
        
        return 0
    
    def _calculate_run_800m_bonus(self, test_items: Dict, item_scores: Dict,
                                   standards: Dict) -> int:
        """计算800米跑加分"""
        run_800m_result = item_scores.get('run_800m', {})
        if not run_800m_result.get('score') or run_800m_result['score'] < 100:
            return 0
        
        actual_value = test_items.get('run_800m')
        if not actual_value:
            return 0
        
        excellent_value = None
        run_800m_standard = standards.get('run_800m', {})
        scoring_table = run_800m_standard.get('scoringTable', {})
        if scoring_table and '100' in scoring_table:
            try:
                excellent_value = float(scoring_table['100'])
            except (ValueError, TypeError):
                pass
        
        # 跑步是反向的：实际成绩 < 满分成绩时，计算快了多少秒
        if excellent_value and actual_value < excellent_value:
            extra_value = excellent_value - actual_value
            return self._lookup_bonus_score(extra_value, BONUS_SCORE_TABLES['female_run_800m'])
        
        return 0
    
    def _calculate_grade(self, score: float) -> str:
        """根据综合分计算等级"""
        if score >= 90:
            return 'A'
        elif score >= 80:
            return 'B'
        elif score >= 60:
            return 'C'
        else:
            return 'D'
    
    def _get_grade_label(self, score: int) -> str:
        """获取等级标签"""
        if score is None:
            return None
        if score >= 90:
            return '优秀'
        elif score >= 75:
            return '良好'
        elif score >= 60:
            return '及格'
        else:
            return '不及格'
