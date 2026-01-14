#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
学段管理服务
处理不同学校建制的学段毕业和重新分班逻辑
"""

from typing import Dict, List, Optional, Tuple
from sqlalchemy.orm import Session
from sqlalchemy import text
from datetime import datetime, date
import logging
import json

class SchoolSegmentService:
    """学段管理服务"""
    
    def __init__(self, db_session: Session):
        self.db = db_session
        self.logger = logging.getLogger(__name__)
    
    # 预定义学段配置模板
    SEGMENT_TEMPLATES = {
        'PURE_PRIMARY': [
            {
                'segment_name': '小学部',
                'segment_code': 'PRIMARY',
                'start_grade': '一年级',
                'end_grade': '六年级',
                'start_grade_code': '11',
                'end_grade_code': '16',
                'graduation_type': 'COMPLETE',
                'next_segment_id': None,
                'requires_reclass': False,
                'reset_student_no': False
            }
        ],
        'PURE_MIDDLE': [
            {
                'segment_name': '初中部',
                'segment_code': 'MIDDLE',
                'start_grade': '七年级',
                'end_grade': '九年级',
                'start_grade_code': '21',
                'end_grade_code': '23',
                'graduation_type': 'COMPLETE',
                'next_segment_id': None,
                'requires_reclass': False,
                'reset_student_no': False
            }
        ],
        'PURE_HIGH': [
            {
                'segment_name': '高中部',
                'segment_code': 'HIGH',
                'start_grade': '高一',
                'end_grade': '高三',
                'start_grade_code': '31',
                'end_grade_code': '33',
                'graduation_type': 'COMPLETE',
                'next_segment_id': None,
                'requires_reclass': False,
                'reset_student_no': False
            }
        ],
        'PRIMARY_MIDDLE': [
            {
                'segment_name': '小学部',
                'segment_code': 'PRIMARY',
                'start_grade': '一年级',
                'end_grade': '六年级',
                'start_grade_code': '11',
                'end_grade_code': '16',
                'graduation_type': 'SEGMENT',
                'next_segment_code': 'MIDDLE',
                'requires_reclass': True,
                'reset_student_no': True
            },
            {
                'segment_name': '初中部',
                'segment_code': 'MIDDLE',
                'start_grade': '七年级',
                'end_grade': '九年级',
                'start_grade_code': '21',
                'end_grade_code': '23',
                'graduation_type': 'COMPLETE',
                'next_segment_id': None,
                'requires_reclass': False,
                'reset_student_no': False
            }
        ],
        'MIDDLE_HIGH': [
            {
                'segment_name': '初中部',
                'segment_code': 'MIDDLE',
                'start_grade': '七年级',
                'end_grade': '九年级',
                'start_grade_code': '21',
                'end_grade_code': '23',
                'graduation_type': 'SEGMENT',
                'next_segment_code': 'HIGH',
                'requires_reclass': True,
                'reset_student_no': True
            },
            {
                'segment_name': '高中部',
                'segment_code': 'HIGH',
                'start_grade': '高一',
                'end_grade': '高三',
                'start_grade_code': '31',
                'end_grade_code': '33',
                'graduation_type': 'COMPLETE',
                'next_segment_id': None,
                'requires_reclass': False,
                'reset_student_no': False
            }
        ],
        'FULL_SCHOOL': [
            {
                'segment_name': '小学部',
                'segment_code': 'PRIMARY',
                'start_grade': '一年级',
                'end_grade': '六年级',
                'start_grade_code': '11',
                'end_grade_code': '16',
                'graduation_type': 'SEGMENT',
                'next_segment_code': 'MIDDLE',
                'requires_reclass': True,
                'reset_student_no': True
            },
            {
                'segment_name': '初中部',
                'segment_code': 'MIDDLE',
                'start_grade': '七年级',
                'end_grade': '九年级',
                'start_grade_code': '21',
                'end_grade_code': '23',
                'graduation_type': 'SEGMENT',
                'next_segment_code': 'HIGH',
                'requires_reclass': True,
                'reset_student_no': True
            },
            {
                'segment_name': '高中部',
                'segment_code': 'HIGH',
                'start_grade': '高一',
                'end_grade': '高三',
                'start_grade_code': '31',
                'end_grade_code': '33',
                'graduation_type': 'COMPLETE',
                'next_segment_id': None,
                'requires_reclass': False,
                'reset_student_no': False
            }
        ]
    }
    
    def initialize_school_segments(self, school_type: str, school_id: int = 1) -> Dict:
        """初始化学校学段配置"""
        try:
            if school_type not in self.SEGMENT_TEMPLATES:
                return {'success': False, 'error': f'不支持的学校类型: {school_type}'}
            
            # 清理现有配置
            self.db.execute(text("""
                DELETE FROM school_segments WHERE school_id = :school_id
            """), {'school_id': school_id})
            
            segments_config = self.SEGMENT_TEMPLATES[school_type]
            created_segments = []
            
            # 创建学段配置
            for i, segment_config in enumerate(segments_config):
                segment_id = self._create_segment(school_id, segment_config)
                if segment_id:
                    segment_config['id'] = segment_id
                    created_segments.append(segment_config)
            
            # 设置next_segment_id关联
            for i, segment in enumerate(created_segments):
                if segment.get('next_segment_code'):
                    next_segment = next((s for s in created_segments 
                                       if s['segment_code'] == segment['next_segment_code']), None)
                    if next_segment:
                        self.db.execute(text("""
                            UPDATE school_segments 
                            SET next_segment_id = :next_id 
                            WHERE id = :segment_id
                        """), {
                            'next_id': next_segment['id'],
                            'segment_id': segment['id']
                        })
            
            self.db.commit()
            
            return {
                'success': True,
                'school_type': school_type,
                'segments_created': len(created_segments),
                'segments': created_segments
            }
            
        except Exception as e:
            self.db.rollback()
            self.logger.error(f"初始化学校学段配置失败: {str(e)}")
            return {'success': False, 'error': str(e)}
    
    def _create_segment(self, school_id: int, config: Dict) -> Optional[int]:
        """创建单个学段配置"""
        try:
            result = self.db.execute(text("""
                INSERT INTO school_segments (
                    school_id, segment_name, segment_code, start_grade, end_grade,
                    start_grade_code, end_grade_code, graduation_type, requires_reclass,
                    reclass_strategy, archive_student_data, reset_student_no,
                    is_active, created_at
                ) VALUES (
                    :school_id, :segment_name, :segment_code, :start_grade, :end_grade,
                    :start_grade_code, :end_grade_code, :graduation_type, :requires_reclass,
                    'AUTO', 1, :reset_student_no, 1, :created_at
                )
            """), {
                'school_id': school_id,
                'segment_name': config['segment_name'],
                'segment_code': config['segment_code'],
                'start_grade': config['start_grade'],
                'end_grade': config['end_grade'],
                'start_grade_code': config['start_grade_code'],
                'end_grade_code': config['end_grade_code'],
                'graduation_type': config['graduation_type'],
                'requires_reclass': config['requires_reclass'],
                'reset_student_no': config['reset_student_no'],
                'created_at': datetime.now().isoformat()
            })
            
            return result.lastrowid
            
        except Exception as e:
            self.logger.error(f"创建学段配置失败: {str(e)}")
            return None
    
    def get_school_segments(self, school_id: int = 1) -> List[Dict]:
        """获取学校学段配置"""
        try:
            result = self.db.execute(text("""
                SELECT 
                    id, segment_name, segment_code, start_grade, end_grade,
                    start_grade_code, end_grade_code, graduation_type, next_segment_id,
                    requires_reclass, reclass_strategy, archive_student_data, reset_student_no
                FROM school_segments 
                WHERE school_id = :school_id AND is_active = 1
                ORDER BY start_grade_code
            """), {'school_id': school_id}).fetchall()
            
            segments = []
            for row in result:
                segments.append({
                    'id': row[0],
                    'segment_name': row[1],
                    'segment_code': row[2],
                    'start_grade': row[3],
                    'end_grade': row[4],
                    'start_grade_code': row[5],
                    'end_grade_code': row[6],
                    'graduation_type': row[7],
                    'next_segment_id': row[8],
                    'requires_reclass': bool(row[9]),
                    'reclass_strategy': row[10],
                    'archive_student_data': bool(row[11]),
                    'reset_student_no': bool(row[12])
                })
            
            return segments
            
        except Exception as e:
            self.logger.error(f"获取学校学段配置失败: {str(e)}")
            return []
    
    def analyze_segment_graduation_needs(self, academic_year: str, school_id: int = 1) -> Dict:
        """分析学段毕业需求"""
        try:
            segments = self.get_school_segments(school_id)
            if not segments:
                return {'success': False, 'error': '未找到学校学段配置'}
            
            graduation_analysis = {
                'segment_graduations': [],
                'complete_graduations': [],
                'internal_promotions': []
            }
            
            for segment in segments:
                # 查找该学段最后一年级的学生
                end_grade_students = self.db.execute(text("""
                    SELECT 
                        s.id, s.real_name, s.student_no,
                        c.id as class_id, c.class_name, c.grade
                    FROM students s
                    JOIN student_class_relations scr ON s.id = scr.student_id
                    JOIN classes c ON scr.class_id = c.id
                    WHERE scr.academic_year = :academic_year 
                    AND scr.is_current = 1
                    AND c.grade = :end_grade
                    AND s.status = 'active'
                """), {
                    'academic_year': academic_year,
                    'end_grade': segment['end_grade']
                }).fetchall()
                
                if end_grade_students:
                    student_list = [
                        {
                            'id': row[0],
                            'name': row[1],
                            'student_no': row[2],
                            'class_id': row[3],
                            'class_name': row[4],
                            'grade': row[5]
                        }
                        for row in end_grade_students
                    ]
                    
                    if segment['graduation_type'] == 'COMPLETE':
                        # 完全毕业
                        graduation_analysis['complete_graduations'].append({
                            'segment': segment,
                            'students': student_list
                        })
                    else:
                        # 学段毕业 - 查找下一学段
                        next_segment = None
                        if segment['next_segment_id']:
                            next_segment = next((s for s in segments if s['id'] == segment['next_segment_id']), None)
                        
                        graduation_analysis['segment_graduations'].append({
                            'segment': segment,
                            'next_segment': next_segment,
                            'students': student_list
                        })
            
            return {
                'success': True,
                'academic_year': academic_year,
                'analysis': graduation_analysis,
                'summary': {
                    'total_segment_graduates': sum(len(sg['students']) for sg in graduation_analysis['segment_graduations']),
                    'total_complete_graduates': sum(len(cg['students']) for cg in graduation_analysis['complete_graduations']),
                    'segments_with_graduates': len([sg for sg in graduation_analysis['segment_graduations'] if sg['students']]) + 
                                            len([cg for cg in graduation_analysis['complete_graduations'] if cg['students']])
                }
            }
            
        except Exception as e:
            self.logger.error(f"分析学段毕业需求失败: {str(e)}")
            return {'success': False, 'error': str(e)}
    
    def execute_segment_graduation(self, academic_year: str, new_academic_year: str, 
                                 school_id: int = 1, dry_run: bool = False) -> Dict:
        """执行学段毕业处理"""
        try:
            # 分析毕业需求
            analysis = self.analyze_segment_graduation_needs(academic_year, school_id)
            if not analysis['success']:
                return analysis
            
            graduation_results = {
                'segment_graduations': [],
                'complete_graduations': [],
                'errors': []
            }
            
            # 处理完全毕业
            for complete_grad in analysis['analysis']['complete_graduations']:
                for student in complete_grad['students']:
                    if not dry_run:
                        result = self._process_complete_graduation(
                            student, complete_grad['segment'], academic_year, new_academic_year
                        )
                    else:
                        result = {
                            'success': True,
                            'student_id': student['id'],
                            'student_name': student['name'],
                            'action': 'complete_graduation',
                            'from_segment': complete_grad['segment']['segment_name'],
                            'from_grade': student['grade'],
                            'dry_run': True
                        }
                    
                    graduation_results['complete_graduations'].append(result)
            
            # 处理学段毕业
            for segment_grad in analysis['analysis']['segment_graduations']:
                if not segment_grad['next_segment']:
                    # 没有下一学段，按完全毕业处理
                    for student in segment_grad['students']:
                        if not dry_run:
                            result = self._process_complete_graduation(
                                student, segment_grad['segment'], academic_year, new_academic_year
                            )
                        else:
                            result = {
                                'success': True,
                                'student_id': student['id'],
                                'student_name': student['name'],
                                'action': 'complete_graduation',
                                'from_segment': segment_grad['segment']['segment_name'],
                                'from_grade': student['grade'],
                                'dry_run': True,
                                'note': '无下一学段配置，按完全毕业处理'
                            }
                        
                        graduation_results['complete_graduations'].append(result)
                else:
                    # 学段内升学
                    for student in segment_grad['students']:
                        if not dry_run:
                            result = self._process_segment_graduation(
                                student, segment_grad['segment'], segment_grad['next_segment'],
                                academic_year, new_academic_year
                            )
                        else:
                            result = {
                                'success': True,
                                'student_id': student['id'],
                                'student_name': student['name'],
                                'action': 'segment_graduation',
                                'from_segment': segment_grad['segment']['segment_name'],
                                'to_segment': segment_grad['next_segment']['segment_name'],
                                'from_grade': student['grade'],
                                'to_grade': segment_grad['next_segment']['start_grade'],
                                'requires_reclass': segment_grad['next_segment']['requires_reclass'],
                                'reset_student_no': segment_grad['next_segment']['reset_student_no'],
                                'dry_run': True
                            }
                        
                        graduation_results['segment_graduations'].append(result)
            
            if not dry_run:
                self.db.commit()
            
            return {
                'success': True,
                'dry_run': dry_run,
                'academic_year': academic_year,
                'new_academic_year': new_academic_year,
                'graduation_results': graduation_results,
                'summary': {
                    'complete_graduates': len(graduation_results['complete_graduations']),
                    'segment_graduates': len(graduation_results['segment_graduations']),
                    'total_processed': len(graduation_results['complete_graduations']) + len(graduation_results['segment_graduations']),
                    'errors': len(graduation_results['errors'])
                }
            }
            
        except Exception as e:
            if not dry_run:
                self.db.rollback()
            self.logger.error(f"执行学段毕业失败: {str(e)}")
            return {'success': False, 'error': str(e)}
    
    def _process_complete_graduation(self, student: Dict, segment: Dict, 
                                   old_year: str, new_year: str) -> Dict:
        """处理完全毕业"""
        try:
            # 1. 结束当前学年关联
            self.db.execute(text("""
                UPDATE student_class_relations 
                SET is_current = 0, leave_date = :leave_date, status = 'graduated'
                WHERE student_id = :student_id 
                AND academic_year = :old_year
                AND is_current = 1
            """), {
                'student_id': student['id'],
                'old_year': old_year,
                'leave_date': f"{old_year.split('-')[1]}-07-31"
            })
            
            # 2. 更新学生状态
            self.db.execute(text("""
                UPDATE students 
                SET status = 'graduated', graduation_date = :graduation_date
                WHERE id = :student_id
            """), {
                'student_id': student['id'],
                'graduation_date': f"{old_year.split('-')[1]}-07-31"
            })
            
            # 3. 创建毕业记录
            self._create_graduation_record(
                student, segment, None, old_year, 'COMPLETE'
            )
            
            return {
                'success': True,
                'student_id': student['id'],
                'student_name': student['name'],
                'action': 'complete_graduation',
                'from_segment': segment['segment_name'],
                'from_grade': student['grade']
            }
            
        except Exception as e:
            self.logger.error(f"处理完全毕业失败 - 学生{student['name']}: {str(e)}")
            return {
                'success': False,
                'student_id': student['id'],
                'student_name': student['name'],
                'error': str(e)
            }
    
    def _process_segment_graduation(self, student: Dict, from_segment: Dict, 
                                  to_segment: Dict, old_year: str, new_year: str) -> Dict:
        """处理学段毕业（校内升学）"""
        try:
            # 1. 结束当前学年关联
            self.db.execute(text("""
                UPDATE student_class_relations 
                SET is_current = 0, leave_date = :leave_date, status = 'segment_graduated'
                WHERE student_id = :student_id 
                AND academic_year = :old_year
                AND is_current = 1
            """), {
                'student_id': student['id'],
                'old_year': old_year,
                'leave_date': f"{old_year.split('-')[1]}-07-31"
            })
            
            # 2. 查找或创建新学段的班级
            new_class_id = self._find_or_create_new_segment_class(
                to_segment, new_year, student
            )
            
            if not new_class_id:
                raise Exception(f"无法为学生创建新学段班级")
            
            # 3. 生成新学号（如果需要）
            new_student_no = student['student_no']
            if to_segment.get('reset_student_no', False):
                new_student_no = self._generate_new_student_no(to_segment, new_year, student)
            
            # 4. 创建新学年关联
            self.db.execute(text("""
                INSERT INTO student_class_relations (
                    student_id, class_id, academic_year, status,
                    join_date, is_current, created_at
                ) VALUES (
                    :student_id, :new_class_id, :new_year, 'active',
                    :join_date, 1, :created_at
                )
            """), {
                'student_id': student['id'],
                'new_class_id': new_class_id,
                'new_year': new_year,
                'join_date': f"{new_year.split('-')[0]}-09-01",
                'created_at': datetime.now().isoformat()
            })
            
            # 5. 更新学号（如果有变化）
            if new_student_no != student['student_no']:
                self.db.execute(text("""
                    UPDATE students SET student_no = :new_student_no 
                    WHERE id = :student_id
                """), {
                    'student_id': student['id'],
                    'new_student_no': new_student_no
                })
            
            # 6. 创建学段毕业记录
            self._create_graduation_record(
                student, from_segment, to_segment, old_year, 'SEGMENT',
                new_class_id, new_student_no
            )
            
            return {
                'success': True,
                'student_id': student['id'],
                'student_name': student['name'],
                'action': 'segment_graduation',
                'from_segment': from_segment['segment_name'],
                'to_segment': to_segment['segment_name'],
                'from_grade': student['grade'],
                'to_grade': to_segment['start_grade'],
                'new_class_id': new_class_id,
                'new_student_no': new_student_no,
                'student_no_changed': new_student_no != student['student_no']
            }
            
        except Exception as e:
            self.logger.error(f"处理学段毕业失败 - 学生{student['name']}: {str(e)}")
            return {
                'success': False,
                'student_id': student['id'],
                'student_name': student['name'],
                'error': str(e)
            }
    
    def _find_or_create_new_segment_class(self, to_segment: Dict, new_year: str, student: Dict) -> Optional[int]:
        """查找或创建新学段的班级"""
        try:
            # 先查找是否已有新学段的班级
            existing_class = self.db.execute(text("""
                SELECT id FROM classes 
                WHERE academic_year = :new_year 
                AND grade = :start_grade
                AND current_student_count < max_student_count
                ORDER BY current_student_count ASC
                LIMIT 1
            """), {
                'new_year': new_year,
                'start_grade': to_segment['start_grade']
            }).fetchone()
            
            if existing_class:
                return existing_class[0]
            
            # 创建新班级
            class_count = self.db.execute(text("""
                SELECT COUNT(*) FROM classes 
                WHERE academic_year = :new_year AND grade = :start_grade
            """), {
                'new_year': new_year,
                'start_grade': to_segment['start_grade']
            }).scalar()
            
            new_class_code = f"{new_year.split('-')[0][-2:]}{to_segment['start_grade_code']}{class_count + 1:02d}"
            new_class_name = f"{to_segment['start_grade']}{class_count + 1}班"
            
            result = self.db.execute(text("""
                INSERT INTO classes (
                    class_name, class_code, grade, grade_code, academic_year,
                    max_student_count, current_student_count, status,
                    start_date, created_at
                ) VALUES (
                    :class_name, :class_code, :grade, :grade_code, :academic_year,
                    40, 0, 'active', :start_date, :created_at
                )
            """), {
                'class_name': new_class_name,
                'class_code': new_class_code,
                'grade': to_segment['start_grade'],
                'grade_code': to_segment['start_grade_code'],
                'academic_year': new_year,
                'start_date': f"{new_year.split('-')[0]}-09-01",
                'created_at': datetime.now().isoformat()
            })
            
            return result.lastrowid
            
        except Exception as e:
            self.logger.error(f"创建新学段班级失败: {str(e)}")
            return None
    
    def _generate_new_student_no(self, to_segment: Dict, new_year: str, student: Dict) -> str:
        """生成新学号"""
        try:
            # 简单的学号生成策略：学年前缀 + 学段编码 + 序号
            year_prefix = new_year.split('-')[0][-2:]
            segment_prefix = to_segment['segment_code'][:1]  # P/M/H
            
            # 查找该学段已有的最大序号
            max_no = self.db.execute(text("""
                SELECT MAX(CAST(SUBSTR(student_no, -4) AS INTEGER)) 
                FROM students s
                JOIN student_class_relations scr ON s.id = scr.student_id
                JOIN classes c ON scr.class_id = c.id
                WHERE scr.academic_year = :new_year
                AND c.grade = :start_grade
                AND s.student_no LIKE :pattern
            """), {
                'new_year': new_year,
                'start_grade': to_segment['start_grade'],
                'pattern': f"{year_prefix}{segment_prefix}%"
            }).scalar()
            
            next_no = (max_no or 0) + 1
            return f"{year_prefix}{segment_prefix}{next_no:04d}"
            
        except Exception as e:
            self.logger.error(f"生成新学号失败: {str(e)}")
            # 降级方案：保持原学号
            return student['student_no']
    
    def _create_graduation_record(self, student: Dict, from_segment: Dict, 
                                to_segment: Optional[Dict], academic_year: str, 
                                graduation_type: str, new_class_id: Optional[int] = None,
                                new_student_no: Optional[str] = None):
        """创建毕业记录"""
        try:
            self.db.execute(text("""
                INSERT INTO segment_graduations (
                    student_id, from_segment_id, to_segment_id, graduation_academic_year,
                    graduation_date, graduation_type, original_class_id, original_student_no,
                    original_grade, new_class_id, new_student_no, new_grade, status, created_at
                ) VALUES (
                    :student_id, :from_segment_id, :to_segment_id, :academic_year,
                    :graduation_date, :graduation_type, :original_class_id, :original_student_no,
                    :original_grade, :new_class_id, :new_student_no, :new_grade, 'COMPLETED', :created_at
                )
            """), {
                'student_id': student['id'],
                'from_segment_id': from_segment['id'],
                'to_segment_id': to_segment['id'] if to_segment else None,
                'academic_year': academic_year,
                'graduation_date': f"{academic_year.split('-')[1]}-07-31",
                'graduation_type': graduation_type,
                'original_class_id': student['class_id'],
                'original_student_no': student['student_no'],
                'original_grade': student['grade'],
                'new_class_id': new_class_id,
                'new_student_no': new_student_no,
                'new_grade': to_segment['start_grade'] if to_segment else None,
                'created_at': datetime.now().isoformat()
            })
            
        except Exception as e:
            self.logger.error(f"创建毕业记录失败: {str(e)}")
            # 不抛出异常，避免影响主流程