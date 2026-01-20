#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
学年升级与学生升年级服务
处理学年切换时的班级创建和学生升级逻辑
"""

from typing import Dict, List, Optional, Tuple
from sqlalchemy.orm import Session
from sqlalchemy import text
from datetime import datetime, date
import logging

from services.academic_year_service_simple import AcademicYearService

class AcademicYearPromotionService:
    """学年升级与学生升年级服务"""
    
    def __init__(self, db_session: Session):
        self.db = db_session
        self.academic_year_service = AcademicYearService(db_session)
        self.logger = logging.getLogger(__name__)
    
    # 年级升级映射 - 根据实际学制调整
    # 注意：小学六年级毕业，不升入七年级
    GRADE_PROMOTION_MAP = {
        # 小学（六年制）
        "一年级": "二年级",
        "二年级": "三年级", 
        "三年级": "四年级",
        "四年级": "五年级",
        "五年级": "六年级",
        "六年级": "毕业",  # 小学毕业
        
        # 如果是九年一贯制学校，可以取消注释以下映射
        # "六年级": "七年级",  # 小升初
        # "七年级": "八年级",
        # "八年级": "九年级", 
        # "九年级": "毕业",   # 初中毕业
    }
    
    # 年级编码升级映射
    # 11-16: 小学一到六年级, 16(六年级)毕业时编码为99
    GRADE_CODE_PROMOTION_MAP = {
        "11": "12", "12": "13", "13": "14", "14": "15", "15": "16",
        "16": "99",  # 六年级毕业
        # 如需扩展初中高中，取消以下注释
        # "21": "22", "22": "23", "23": "99",  # 初中
        # "31": "32", "32": "33", "33": "99"   # 高中
    }
    
    def analyze_current_situation(self) -> Dict:
        """分析当前学年和学生分布情况"""
        try:
            # 获取当前学年
            current_year_info = self.academic_year_service.get_current_academic_year()
            if not current_year_info['success']:
                return current_year_info
                
            current_year = current_year_info['current_academic_year']
            
            # 分析当前学年的班级分布
            result = self.db.execute(text("""
                SELECT 
                    grade,
                    grade_code,
                    COUNT(*) as class_count,
                    SUM(COALESCE(current_student_count, 0)) as total_students
                FROM classes 
                WHERE academic_year = :current_year
                GROUP BY grade, grade_code
                ORDER BY grade_code
            """), {'current_year': current_year}).fetchall()
            
            grade_distribution = []
            total_classes = 0
            total_students = 0
            
            for row in result:
                grade, grade_code, class_count, student_count = row
                next_grade = self.GRADE_PROMOTION_MAP.get(grade, '毕业')
                next_grade_code = self.GRADE_CODE_PROMOTION_MAP.get(grade_code, '99')
                
                grade_distribution.append({
                    'grade': grade,
                    'grade_code': grade_code,
                    'class_count': class_count,
                    'student_count': student_count or 0,
                    'next_grade': next_grade,
                    'next_grade_code': next_grade_code,
                    'is_graduating': next_grade == '毕业'
                })
                total_classes += class_count
                total_students += student_count or 0
            
            # 分析需要升级的学生
            promotion_analysis = self._analyze_promotion_needs(current_year)
            
            return {
                'success': True,
                'current_academic_year': current_year,
                'total_classes': total_classes,
                'total_students': total_students,
                'grade_distribution': grade_distribution,
                'promotion_analysis': promotion_analysis
            }
            
        except Exception as e:
            self.logger.error(f"分析当前情况失败: {str(e)}")
            return {'success': False, 'error': str(e)}
    
    def _analyze_promotion_needs(self, current_year: str) -> Dict:
        """分析升级需求"""
        try:
            # 查询当前学年所有在读学生
            result = self.db.execute(text("""
                SELECT 
                    c.grade,
                    c.grade_code,
                    COUNT(DISTINCT scr.student_id) as student_count
                FROM student_class_relations scr
                JOIN classes c ON scr.class_id = c.id
                WHERE scr.academic_year = :current_year 
                AND scr.is_current = 1
                AND scr.status = 'active'
                GROUP BY c.grade, c.grade_code
                ORDER BY c.grade_code
            """), {'current_year': current_year}).fetchall()
            
            promotion_needs = []
            total_promoting = 0
            total_graduating = 0
            
            for row in result:
                grade, grade_code, student_count = row
                next_grade = self.GRADE_PROMOTION_MAP.get(grade, '毕业')
                next_grade_code = self.GRADE_CODE_PROMOTION_MAP.get(grade_code, '99')
                
                is_graduating = next_grade == '毕业'
                
                promotion_needs.append({
                    'current_grade': grade,
                    'current_grade_code': grade_code,
                    'student_count': student_count,
                    'next_grade': next_grade,
                    'next_grade_code': next_grade_code,
                    'is_graduating': is_graduating
                })
                
                if is_graduating:
                    total_graduating += student_count
                else:
                    total_promoting += student_count
            
            return {
                'promotion_needs': promotion_needs,
                'total_promoting': total_promoting,
                'total_graduating': total_graduating,
                'total_affected': total_promoting + total_graduating
            }
            
        except Exception as e:
            self.logger.error(f"分析升级需求失败: {str(e)}")
            return {'error': str(e)}
    
    def preview_promotion(self, new_year: str) -> Dict:
        """预览升级计划"""
        try:
            if not self.academic_year_service.validate_year_code(new_year):
                return {'success': False, 'error': f'无效的学年格式: {new_year}'}
            
            # 分析当前情况
            analysis = self.analyze_current_situation()
            if not analysis['success']:
                return analysis
            
            # 生成升级预览
            preview = {
                'new_academic_year': new_year,
                'current_analysis': analysis,
                'promotion_plan': [],
                'new_classes_plan': [],
                'graduation_plan': []
            }
            
            for grade_info in analysis['grade_distribution']:
                if grade_info['is_graduating']:
                    # 毕业计划
                    preview['graduation_plan'].append({
                        'grade': grade_info['grade'],
                        'student_count': grade_info['student_count'],
                        'class_count': grade_info['class_count']
                    })
                else:
                    # 升级计划
                    preview['promotion_plan'].append({
                        'from_grade': grade_info['grade'],
                        'to_grade': grade_info['next_grade'],
                        'student_count': grade_info['student_count'],
                        'class_count': grade_info['class_count']
                    })
                    
                    # 新班级计划
                    preview['new_classes_plan'].append({
                        'grade': grade_info['next_grade'],
                        'grade_code': grade_info['next_grade_code'],
                        'expected_classes': grade_info['class_count'],
                        'expected_students': grade_info['student_count']
                    })
            
            return {'success': True, 'preview': preview}
            
        except Exception as e:
            self.logger.error(f"生成升级预览失败: {str(e)}")
            return {'success': False, 'error': str(e)}
    
    def create_new_academic_year_structure(self, new_year: str) -> Dict:
        """创建新学年的班级结构"""
        try:
            if not self.academic_year_service.validate_year_code(new_year):
                return {'success': False, 'error': f'无效的学年格式: {new_year}'}
            
            # 获取当前学年信息
            current_year_info = self.academic_year_service.get_current_academic_year()
            if not current_year_info['success']:
                return current_year_info
                
            current_year = current_year_info['current_academic_year']
            
            # 检查新学年是否已存在班级
            existing_classes = self.db.execute(text("""
                SELECT COUNT(*) FROM classes WHERE academic_year = :new_year
            """), {'new_year': new_year}).scalar()
            
            if existing_classes > 0:
                return {
                    'success': False, 
                    'error': f'学年 {new_year} 已存在 {existing_classes} 个班级，请先清理或使用不同的学年'
                }
            
            # 获取当前学年的班级信息
            current_classes = self.db.execute(text("""
                SELECT 
                    id, class_name, class_code, grade, grade_code,
                    class_teacher_name, sports_teacher_name, classroom,
                    max_student_count, current_student_count
                FROM classes 
                WHERE academic_year = :current_year
                ORDER BY grade_code, class_code
            """), {'current_year': current_year}).fetchall()
            
            new_classes_created = []
            first_grade_templates = []  # 保存一年级班级模板，用于创建新一年级
            
            # 为每个年级创建升级后的班级
            for class_info in current_classes:
                (class_id, class_name, class_code, grade, grade_code, 
                 teacher_name, sports_teacher, classroom, max_count, current_count) = class_info
                
                # 保存一年级班级作为模板（用于创建新的空一年级）
                if grade == '一年级' or grade_code == '11':
                    first_grade_templates.append({
                        'class_name': class_name,
                        'class_code': class_code,
                        'teacher_name': teacher_name,
                        'sports_teacher': sports_teacher,
                        'classroom': classroom,
                        'max_count': max_count
                    })
                
                # 确定升级后的年级
                next_grade = self.GRADE_PROMOTION_MAP.get(grade)
                next_grade_code = self.GRADE_CODE_PROMOTION_MAP.get(grade_code)
                
                if next_grade and next_grade != '毕业':
                    # 创建新班级名称
                    # 如果原班级名包含年级（如"一年级1班"），则替换年级部分
                    # 否则保持原名（如"主校区1班"保持不变，因为班级名和年级是独立的）
                    if grade in class_name:
                        new_class_name = class_name.replace(grade, next_grade)
                    else:
                        new_class_name = class_name  # 保持原名
                    
                    # 为新学年生成唯一的班级编码
                    new_class_code = self._generate_unique_class_code(new_year, next_grade_code, class_code)
                    
                    new_class_id = self._create_new_class(
                        new_year=new_year,
                        class_name=new_class_name,
                        class_code=new_class_code,
                        grade=next_grade,
                        grade_code=next_grade_code,
                        teacher_name=teacher_name,
                        sports_teacher=sports_teacher,
                        classroom=classroom,
                        max_count=max_count
                    )
                    
                    if new_class_id:
                        new_classes_created.append({
                            'new_class_id': new_class_id,
                            'new_class_name': new_class_name,
                            'new_class_code': new_class_code,
                            'grade': next_grade,
                            'grade_code': next_grade_code,
                            'source_class_id': class_id,
                            'source_grade': grade,
                            'expected_students': current_count or 0
                        })
            
            # 创建新的空一年级班级（给新入学学生用）
            new_first_grade_classes = []
            for template in first_grade_templates:
                # 提取班级序号
                original_code = template['class_code']
                if len(original_code) >= 5:
                    class_number = original_code[-3:]
                else:
                    class_number = original_code
                
                # 新一年级班级编码: 11 + 班级序号
                new_first_grade_code = f"11{class_number}"
                
                # 检查是否已存在
                existing = self.db.execute(text("""
                    SELECT COUNT(*) FROM classes 
                    WHERE class_code = :code AND academic_year = :year
                """), {'code': new_first_grade_code, 'year': new_year}).scalar()
                
                if existing == 0:
                    # 使用模板的原始班级名称（如"主校区1班"）
                    new_class_name = template['class_name']
                    
                    new_class_id = self._create_new_class(
                        new_year=new_year,
                        class_name=new_class_name,  # 保持原始命名
                        class_code=new_first_grade_code,
                        grade='一年级',
                        grade_code='11',
                        teacher_name=None,  # 新班级暂不分配老师
                        sports_teacher=None,
                        classroom=None,
                        max_count=template['max_count']
                    )
                    
                    if new_class_id:
                        new_first_grade_classes.append({
                            'new_class_id': new_class_id,
                            'new_class_code': new_first_grade_code,
                            'class_name': template['class_name'],
                            'grade': '一年级',
                            'grade_code': '11'
                        })
            
            self.db.commit()
            
            return {
                'success': True,
                'new_academic_year': new_year,
                'classes_created': len(new_classes_created),
                'new_classes': new_classes_created,
                'new_first_grade_classes': new_first_grade_classes,
                'new_first_grade_count': len(new_first_grade_classes)
            }
            
        except Exception as e:
            self.db.rollback()
            self.logger.error(f"创建新学年结构失败: {str(e)}")
            return {'success': False, 'error': str(e)}
    
    def _generate_unique_class_code(self, new_year: str, new_grade_code: str, original_code: str) -> str:
        """
        为新学年生成班级编码
        
        V1编码规则：年级编码(2位) + 班级序号(3位)
        例如：11011 = 年级11（一年级）+ 班级序号011
        升级后：12011 = 年级12（二年级）+ 班级序号011
        
        Args:
            new_year: 新学年（未使用，保留兼容性）
            new_grade_code: 新年级编码（如 "12"）
            original_code: 原班级编码（如 "11011"）
        
        Returns:
            新班级编码（如 "12011"）
        """
        try:
            # 从原班级编码中提取班级序号
            # 原编码格式: 年级编码(2位) + 班级序号(3位)
            if len(original_code) >= 5:
                # 取后3位作为班级序号
                class_number = original_code[-3:]
            else:
                # 如果格式不对，使用整个编码作为序号
                class_number = original_code
            
            # 生成新编码：新年级编码 + 原班级序号
            new_code = f"{new_grade_code}{class_number}"
            
            # 检查是否已存在（同一学年内不应重复）
            existing = self.db.execute(text("""
                SELECT COUNT(*) FROM classes 
                WHERE class_code = :code AND academic_year = :year
            """), {'code': new_code, 'year': new_year}).scalar()
            
            if existing == 0:
                return new_code
            
            # 如果冲突，添加序号后缀
            for i in range(1, 100):
                new_code_with_suffix = f"{new_grade_code}{class_number}{i:02d}"
                existing = self.db.execute(text("""
                    SELECT COUNT(*) FROM classes 
                    WHERE class_code = :code AND academic_year = :year
                """), {'code': new_code_with_suffix, 'year': new_year}).scalar()
                
                if existing == 0:
                    return new_code_with_suffix
            
            # 最后的备选方案
            import time
            timestamp = str(int(time.time()))[-4:]
            return f"{new_grade_code}{timestamp}"
            
        except Exception as e:
            self.logger.error(f"生成班级编码失败: {str(e)}")
            # 返回基于时间戳的编码
            import time
            return f"{new_grade_code}{int(time.time()) % 1000:03d}"
    
    def _create_new_class(self, new_year: str, class_name: str, class_code: str,
                         grade: str, grade_code: str, teacher_name: str = None,
                         sports_teacher: str = None, classroom: str = None,
                         max_count: int = 50) -> Optional[int]:
        """创建新班级"""
        try:
            result = self.db.execute(text("""
                INSERT INTO classes (
                    class_name, class_code, grade, grade_code, academic_year,
                    class_teacher_name, sports_teacher_name, classroom,
                    max_student_count, current_student_count, status,
                    start_date, created_at
                ) VALUES (
                    :class_name, :class_code, :grade, :grade_code, :academic_year,
                    :teacher_name, :sports_teacher, :classroom,
                    :max_count, 0, 'active',
                    :start_date, :created_at
                )
            """), {
                'class_name': class_name,
                'class_code': class_code,
                'grade': grade,
                'grade_code': grade_code,
                'academic_year': new_year,
                'teacher_name': teacher_name,
                'sports_teacher': sports_teacher,
                'classroom': classroom,
                'max_count': max_count,
                'start_date': f"{new_year.split('-')[0]}-09-01",
                'created_at': datetime.now().isoformat()
            })
            
            return result.lastrowid
            
        except Exception as e:
            self.logger.error(f"创建班级失败: {str(e)}")
            return None
    
    def promote_students(self, new_year: str, dry_run: bool = False, class_mapping: Dict[int, int] = None) -> Dict:
        """执行学生升年级
        
        Args:
            new_year: 新学年
            dry_run: 是否仅预览不执行
            class_mapping: 旧班级ID到新班级ID的映射字典 {old_class_id: new_class_id}
        """
        try:
            current_year_info = self.academic_year_service.get_current_academic_year()
            if not current_year_info['success']:
                return current_year_info
                
            current_year = current_year_info['current_academic_year']
            
            # 获取所有需要升级的学生
            students_to_promote = self.db.execute(text("""
                SELECT 
                    scr.student_id,
                    scr.class_id as current_class_id,
                    c.grade as current_grade,
                    c.grade_code as current_grade_code,
                    c.class_code,
                    s.real_name
                FROM student_class_relations scr
                JOIN classes c ON scr.class_id = c.id
                JOIN students s ON scr.student_id = s.id
                WHERE scr.academic_year = :current_year 
                AND scr.is_current = 1
                AND scr.status = 'active'
                ORDER BY c.grade_code, c.class_code, s.real_name
            """), {'current_year': current_year}).fetchall()
            
            promoted_count = 0
            graduated_count = 0
            error_count = 0
            promotion_details = []
            
            for student_info in students_to_promote:
                (student_id, current_class_id, current_grade, current_grade_code, 
                 class_code, student_name) = student_info
                
                # 确定升级后的年级
                next_grade = self.GRADE_PROMOTION_MAP.get(current_grade)
                
                if next_grade == '毕业':
                    # 处理毕业学生
                    if not dry_run:
                        success = self._graduate_student(student_id, current_year, new_year)
                    else:
                        success = True
                        
                    if success:
                        graduated_count += 1
                        promotion_details.append({
                            'student_id': student_id,
                            'student_name': student_name,
                            'action': 'graduated',
                            'from_grade': current_grade,
                            'to_grade': '毕业'
                        })
                    else:
                        error_count += 1
                
                elif next_grade:
                    new_class = None
                    new_class_id = None
                    
                    # 优先使用映射关系
                    if class_mapping and current_class_id in class_mapping:
                        mapped_class_id = class_mapping[current_class_id]
                        new_class = self.db.execute(text("""
                            SELECT id, class_name FROM classes WHERE id = :class_id
                        """), {'class_id': mapped_class_id}).fetchone()
                    
                    # 如果映射没找到，尝试按年级和编码后缀匹配
                    if not new_class:
                        # 获取原班级编码的后3位作为班级序号
                        class_suffix = class_code[-3:] if len(class_code) >= 3 else class_code
                        next_grade_code = self.GRADE_CODE_PROMOTION_MAP.get(current_grade_code, '')
                        expected_new_code = f"{next_grade_code}{class_suffix}"
                        
                        new_class = self.db.execute(text("""
                            SELECT id, class_name FROM classes 
                            WHERE academic_year = :new_year 
                            AND grade = :next_grade 
                            AND class_code = :expected_code
                            LIMIT 1
                        """), {
                            'new_year': new_year,
                            'next_grade': next_grade,
                            'expected_code': expected_new_code
                        }).fetchone()
                    
                    # 最后的降级方案：按年级任意匹配
                    if not new_class:
                        new_class = self.db.execute(text("""
                            SELECT id, class_name FROM classes 
                            WHERE academic_year = :new_year 
                            AND grade = :next_grade 
                            ORDER BY id
                            LIMIT 1
                        """), {
                            'new_year': new_year,
                            'next_grade': next_grade
                        }).fetchone()
                    
                    if new_class:
                        new_class_id, new_class_name = new_class
                        
                        if not dry_run:
                            success = self._promote_student(
                                student_id, current_class_id, new_class_id, 
                                current_year, new_year
                            )
                        else:
                            success = True
                        
                        if success:
                            promoted_count += 1
                            promotion_details.append({
                                'student_id': student_id,
                                'student_name': student_name,
                                'action': 'promoted',
                                'from_grade': current_grade,
                                'to_grade': next_grade,
                                'new_class_id': new_class_id,
                                'new_class_name': new_class_name
                            })
                        else:
                            error_count += 1
                    else:
                        self.logger.warning(f"未找到学生 {student_name} 的目标班级: {next_grade} {class_code}")
                        error_count += 1
                        promotion_details.append({
                            'student_id': student_id,
                            'student_name': student_name,
                            'action': 'error',
                            'error': f'未找到目标班级: {next_grade} {class_code}'
                        })
            
            if not dry_run:
                self.db.commit()
            
            return {
                'success': True,
                'dry_run': dry_run,
                'new_academic_year': new_year,
                'promoted_count': promoted_count,
                'graduated_count': graduated_count,
                'error_count': error_count,
                'total_processed': promoted_count + graduated_count + error_count,
                'promotion_details': promotion_details
            }
            
        except Exception as e:
            if not dry_run:
                self.db.rollback()
            self.logger.error(f"学生升级失败: {str(e)}")
            return {'success': False, 'error': str(e)}
    
    def _promote_student(self, student_id: int, old_class_id: int, 
                        new_class_id: int, old_year: str, new_year: str) -> bool:
        """升级单个学生"""
        try:
            # 1. 结束当前学年的关联
            self.db.execute(text("""
                UPDATE student_class_relations 
                SET is_current = 0, leave_date = :leave_date
                WHERE student_id = :student_id 
                AND class_id = :old_class_id
                AND academic_year = :old_year
            """), {
                'student_id': student_id,
                'old_class_id': old_class_id,
                'old_year': old_year,
                'leave_date': f"{old_year.split('-')[1]}-07-31"
            })
            
            # 2. 创建新学年的关联
            self.db.execute(text("""
                INSERT INTO student_class_relations (
                    student_id, class_id, academic_year, status,
                    join_date, is_current, created_at
                ) VALUES (
                    :student_id, :new_class_id, :new_year, 'active',
                    :join_date, 1, :created_at
                )
            """), {
                'student_id': student_id,
                'new_class_id': new_class_id,
                'new_year': new_year,
                'join_date': f"{new_year.split('-')[0]}-09-01",
                'created_at': datetime.now().isoformat()
            })
            
            # 3. 更新新班级学生数量
            self.db.execute(text("""
                UPDATE classes SET current_student_count = (
                    SELECT COUNT(*) FROM student_class_relations 
                    WHERE class_id = :new_class_id AND is_current = 1
                ) WHERE id = :new_class_id
            """), {'new_class_id': new_class_id})
            
            # 4. 更新旧班级学生数量
            self.db.execute(text("""
                UPDATE classes SET current_student_count = (
                    SELECT COUNT(*) FROM student_class_relations 
                    WHERE class_id = :old_class_id AND is_current = 1
                ) WHERE id = :old_class_id
            """), {'old_class_id': old_class_id})
            
            return True
            
        except Exception as e:
            self.logger.error(f"升级学生 {student_id} 失败: {str(e)}")
            return False
    
    def _graduate_student(self, student_id: int, old_year: str, new_year: str) -> bool:
        """处理毕业学生"""
        try:
            # 1. 结束当前学年的关联
            self.db.execute(text("""
                UPDATE student_class_relations 
                SET is_current = 0, leave_date = :leave_date, status = 'graduated'
                WHERE student_id = :student_id 
                AND academic_year = :old_year
                AND is_current = 1
            """), {
                'student_id': student_id,
                'old_year': old_year,
                'leave_date': f"{old_year.split('-')[1]}-07-31"
            })
            
            # 2. 更新学生状态
            self.db.execute(text("""
                UPDATE students 
                SET status = 'graduated', graduation_date = :graduation_date
                WHERE id = :student_id
            """), {
                'student_id': student_id,
                'graduation_date': f"{old_year.split('-')[1]}-07-31"
            })
            
            return True
            
        except Exception as e:
            self.logger.error(f"处理毕业学生 {student_id} 失败: {str(e)}")
            return False
    
    def execute_full_promotion(self, new_year: str, dry_run: bool = False) -> Dict:
        """执行完整的学年升级流程"""
        try:
            self.logger.info(f"开始执行学年升级: {new_year} (dry_run: {dry_run})")
            
            # 1. 分析当前情况
            analysis = self.analyze_current_situation()
            if not analysis['success']:
                return analysis
            
            # 2. 生成升级预览
            preview = self.preview_promotion(new_year)
            if not preview['success']:
                return preview
            
            if dry_run:
                return {
                    'success': True,
                    'dry_run': True,
                    'message': f'学年升级预览: {new_year}',
                    'analysis': analysis,
                    'preview': preview
                }
            
            # 3. 创建新学年班级结构
            class_creation = self.create_new_academic_year_structure(new_year)
            if not class_creation['success']:
                return class_creation
            
            # 构建班级映射字典 {旧班级ID: 新班级ID}
            class_mapping = {}
            for class_info in class_creation.get('new_classes', []):
                source_id = class_info.get('source_class_id')
                new_id = class_info.get('new_class_id')
                if source_id and new_id:
                    class_mapping[source_id] = new_id
            
            self.logger.info(f"构建班级映射: {len(class_mapping)} 个班级")
            
            # 4. 执行学生升级（传递班级映射）
            student_promotion = self.promote_students(new_year, dry_run=False, class_mapping=class_mapping)
            if not student_promotion['success']:
                return student_promotion
            
            # 5. 更新系统当前学年
            year_update = self.academic_year_service.set_current_academic_year(new_year)
            if not year_update['success']:
                return year_update
            
            return {
                'success': True,
                'message': f'学年升级完成: {new_year}',
                # 扁平化字段 - 前端期望的格式
                'new_year': new_year,
                'promoted_students': student_promotion.get('promoted_count', 0),
                'graduated_students': student_promotion.get('graduated_count', 0),
                'new_classes': class_creation.get('classes_created', 0),
                # 详细数据 - 原有的嵌套结构
                'analysis': analysis,
                'preview': preview,
                'class_creation': class_creation,
                'student_promotion': student_promotion,
                'year_update': year_update
            }
            
        except Exception as e:
            if not dry_run:
                self.db.rollback()
            self.logger.error(f"完整升级流程失败: {str(e)}")
            return {'success': False, 'error': str(e)}