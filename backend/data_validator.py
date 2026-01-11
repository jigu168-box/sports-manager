#!/usr/bin/env python3
"""
数据验证器 - 数据完整性检查和修复功能
实现需求 4.1, 4.2, 4.3, 4.4, 4.5
"""

from typing import List, Dict, Tuple, Optional, Set
from dataclasses import dataclass
from sqlalchemy.orm import Session
from sqlalchemy import func, and_, or_
import logging
from datetime import datetime

from models import Student, Class, StudentClassRelation, StatusEnum
from database import get_db

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class ValidationIssue:
    """数据验证问题"""
    type: str  # 'duplicate_student', 'orphaned_class', 'orphaned_student', 'missing_relation'
    severity: str  # 'critical', 'warning', 'info'
    description: str
    affected_records: List[Dict]
    suggested_fix: str

@dataclass
class ValidationReport:
    """数据验证报告"""
    total_students: int
    total_classes: int
    total_relations: int
    issues: List[ValidationIssue]
    validation_time: datetime
    
    @property
    def critical_issues_count(self) -> int:
        return len([issue for issue in self.issues if issue.severity == 'critical'])
    
    @property
    def warning_issues_count(self) -> int:
        return len([issue for issue in self.issues if issue.severity == 'warning'])
    
    @property
    def is_healthy(self) -> bool:
        return self.critical_issues_count == 0

class DataValidator:
    """数据验证器 - 检查数据完整性并提供修复建议"""
    
    def __init__(self, db: Session):
        self.db = db
        self.logger = logger
    
    def validate_all(self) -> ValidationReport:
        """执行完整的数据验证检查"""
        self.logger.info("🔍 开始数据完整性验证...")
        
        start_time = datetime.now()
        issues = []
        
        # 获取基础统计信息
        total_students = self.db.query(Student).count()
        total_classes = self.db.query(Class).count()
        total_relations = self.db.query(StudentClassRelation).count()
        
        self.logger.info(f"📊 数据统计: 学生 {total_students}, 班级 {total_classes}, 关联 {total_relations}")
        
        # 1. 检测重复学生记录
        duplicate_issues = self._check_duplicate_students()
        issues.extend(duplicate_issues)
        
        # 2. 检测孤立的班级记录
        orphaned_class_issues = self._check_orphaned_classes()
        issues.extend(orphaned_class_issues)
        
        # 3. 检测孤立的学生记录
        orphaned_student_issues = self._check_orphaned_students()
        issues.extend(orphaned_student_issues)
        
        # 4. 检测数据不一致问题
        inconsistency_issues = self._check_data_inconsistencies()
        issues.extend(inconsistency_issues)
        
        # 5. 检测无效的关联关系
        invalid_relation_issues = self._check_invalid_relations()
        issues.extend(invalid_relation_issues)
        
        validation_time = datetime.now()
        
        report = ValidationReport(
            total_students=total_students,
            total_classes=total_classes,
            total_relations=total_relations,
            issues=issues,
            validation_time=validation_time
        )
        
        self.logger.info(f"✅ 验证完成: 发现 {len(issues)} 个问题 "
                        f"(严重: {report.critical_issues_count}, 警告: {report.warning_issues_count})")
        
        return report
    
    def _check_duplicate_students(self) -> List[ValidationIssue]:
        """检测重复的学生记录 - 需求 4.1"""
        issues = []
        
        # 按学籍号检查重复
        if True:  # 检查学籍号重复
            duplicates = self.db.query(
                Student.student_no,
                func.count(Student.id).label('count')
            ).filter(
                Student.student_no.isnot(None),
                Student.student_no != ''
            ).group_by(
                Student.student_no
            ).having(
                func.count(Student.id) > 1
            ).all()
            
            for student_no, count in duplicates:
                duplicate_students = self.db.query(Student).filter(
                    Student.student_no == student_no
                ).all()
                
                issues.append(ValidationIssue(
                    type='duplicate_student',
                    severity='critical',
                    description=f"发现重复学籍号: {student_no} (共{count}条记录)",
                    affected_records=[{
                        'id': s.id,
                        'name': s.real_name,
                        'student_no': s.student_no,
                        'created_at': s.created_at
                    } for s in duplicate_students],
                    suggested_fix=f"保留最新记录，删除其他{count-1}条重复记录"
                ))
        
        # 按姓名+出生日期检查可能的重复
        if True:  # 检查姓名+出生日期重复
            potential_duplicates = self.db.query(
                Student.real_name,
                Student.birth_date,
                func.count(Student.id).label('count')
            ).filter(
                Student.real_name.isnot(None),
                Student.birth_date.isnot(None)
            ).group_by(
                Student.real_name,
                Student.birth_date
            ).having(
                func.count(Student.id) > 1
            ).all()
            
            for name, birth_date, count in potential_duplicates:
                duplicate_students = self.db.query(Student).filter(
                    Student.real_name == name,
                    Student.birth_date == birth_date
                ).all()
                
                # 只有当学籍号不同时才报告为潜在重复
                student_nos = set(s.student_no for s in duplicate_students if s.student_no)
                if len(student_nos) > 1:
                    issues.append(ValidationIssue(
                        type='potential_duplicate_student',
                        severity='warning',
                        description=f"发现可能重复的学生: {name} (出生日期: {birth_date}, 共{count}条记录)",
                        affected_records=[{
                            'id': s.id,
                            'name': s.real_name,
                            'student_no': s.student_no,
                            'birth_date': str(s.birth_date) if s.birth_date else None
                        } for s in duplicate_students],
                        suggested_fix="请人工检查是否为同一学生，如是则合并记录"
                    ))
        
        return issues
    
    def _check_orphaned_classes(self) -> List[ValidationIssue]:
        """检测孤立的班级记录（没有学生的班级） - 需求 4.2"""
        issues = []
        
        # 查找没有当前学生关联的班级
        orphaned_classes = self.db.query(Class).outerjoin(
            StudentClassRelation,
            and_(
                Class.id == StudentClassRelation.class_id,
                StudentClassRelation.is_current == 1
            )
        ).filter(
            StudentClassRelation.class_id.is_(None)
        ).all()
        
        if orphaned_classes:
            issues.append(ValidationIssue(
                type='orphaned_class',
                severity='warning',
                description=f"发现 {len(orphaned_classes)} 个没有学生的班级",
                affected_records=[{
                    'id': cls.id,
                    'class_code': cls.class_code,
                    'class_name': cls.class_name,
                    'grade_code': cls.grade_code,
                    'created_at': cls.created_at
                } for cls in orphaned_classes],
                suggested_fix="考虑删除这些空班级，或检查是否应该有学生分配到这些班级"
            ))
        
        return issues
    
    def _check_orphaned_students(self) -> List[ValidationIssue]:
        """检测孤立的学生记录（没有班级关联的学生） - 需求 4.3"""
        issues = []
        
        # 查找没有当前班级关联的活跃学生
        orphaned_students = self.db.query(Student).outerjoin(
            StudentClassRelation,
            and_(
                Student.id == StudentClassRelation.student_id,
                StudentClassRelation.is_current == 1
            )
        ).filter(
            StudentClassRelation.student_id.is_(None),
            Student.status == StatusEnum.active
        ).all()
        
        if orphaned_students:
            issues.append(ValidationIssue(
                type='orphaned_student',
                severity='critical',
                description=f"发现 {len(orphaned_students)} 个没有班级分配的活跃学生",
                affected_records=[{
                    'id': s.id,
                    'name': s.real_name,
                    'student_no': s.student_no,
                    'status': s.status.value if s.status else None
                } for s in orphaned_students],
                suggested_fix="为这些学生分配合适的班级，或检查其状态是否应该为非活跃"
            ))
        
        return issues
    
    def _check_data_inconsistencies(self) -> List[ValidationIssue]:
        """检测数据不一致问题 - 需求 4.4"""
        issues = []
        
        # 检查学生-班级关联中的无效班级ID
        invalid_class_relations = self.db.query(StudentClassRelation).outerjoin(
            Class, StudentClassRelation.class_id == Class.id
        ).filter(
            Class.id.is_(None)
        ).all()
        
        if invalid_class_relations:
            issues.append(ValidationIssue(
                type='invalid_class_relation',
                severity='critical',
                description=f"发现 {len(invalid_class_relations)} 个指向不存在班级的学生关联",
                affected_records=[{
                    'relation_id': rel.id,
                    'student_id': rel.student_id,
                    'class_id': rel.class_id,
                    'is_current': rel.is_current
                } for rel in invalid_class_relations],
                suggested_fix="删除这些无效的关联记录"
            ))
        
        # 检查学生-班级关联中的无效学生ID
        invalid_student_relations = self.db.query(StudentClassRelation).outerjoin(
            Student, StudentClassRelation.student_id == Student.id
        ).filter(
            Student.id.is_(None)
        ).all()
        
        if invalid_student_relations:
            issues.append(ValidationIssue(
                type='invalid_student_relation',
                severity='critical',
                description=f"发现 {len(invalid_student_relations)} 个指向不存在学生的班级关联",
                affected_records=[{
                    'relation_id': rel.id,
                    'student_id': rel.student_id,
                    'class_id': rel.class_id,
                    'is_current': rel.is_current
                } for rel in invalid_student_relations],
                suggested_fix="删除这些无效的关联记录"
            ))
        
        return issues
    
    def _check_invalid_relations(self) -> List[ValidationIssue]:
        """检测无效的关联关系"""
        issues = []
        
        # 检查一个学生是否有多个当前班级关联
        multiple_current_relations = self.db.query(
            StudentClassRelation.student_id,
            func.count(StudentClassRelation.id).label('count')
        ).filter(
            StudentClassRelation.is_current == 1
        ).group_by(
            StudentClassRelation.student_id
        ).having(
            func.count(StudentClassRelation.id) > 1
        ).all()
        
        if multiple_current_relations:
            for student_id, count in multiple_current_relations:
                student = self.db.query(Student).filter(Student.id == student_id).first()
                relations = self.db.query(StudentClassRelation).filter(
                    StudentClassRelation.student_id == student_id,
                    StudentClassRelation.is_current == 1
                ).all()
                
                issues.append(ValidationIssue(
                    type='multiple_current_relations',
                    severity='critical',
                    description=f"学生 {student.real_name if student else student_id} 有 {count} 个当前班级关联",
                    affected_records=[{
                        'student_id': student_id,
                        'student_name': student.real_name if student else 'Unknown',
                        'relations': [{
                            'relation_id': rel.id,
                            'class_id': rel.class_id,
                            'academic_year': rel.academic_year
                        } for rel in relations]
                    }],
                    suggested_fix="保留最新的关联，将其他关联标记为历史记录"
                ))
        
        return issues
    
    def get_repair_suggestions(self, report: ValidationReport) -> Dict[str, List[str]]:
        """获取修复建议 - 需求 4.4"""
        suggestions = {
            'critical': [],
            'warning': [],
            'info': []
        }
        
        for issue in report.issues:
            if issue.type == 'duplicate_student':
                suggestions['critical'].append(
                    f"重复学生记录: {issue.suggested_fix}"
                )
            elif issue.type == 'orphaned_student':
                suggestions['critical'].append(
                    f"孤立学生: {issue.suggested_fix}"
                )
            elif issue.type == 'invalid_class_relation':
                suggestions['critical'].append(
                    f"无效班级关联: {issue.suggested_fix}"
                )
            elif issue.type == 'orphaned_class':
                suggestions['warning'].append(
                    f"空班级: {issue.suggested_fix}"
                )
            elif issue.type == 'potential_duplicate_student':
                suggestions['warning'].append(
                    f"可能重复学生: {issue.suggested_fix}"
                )
        
        return suggestions
    
    def auto_fix_safe_issues(self, report: ValidationReport) -> Dict[str, int]:
        """自动修复安全的问题 - 需求 4.5"""
        fixed_counts = {
            'invalid_relations': 0,
            'orphaned_classes': 0,
            'duplicate_students': 0,
            'multiple_current_relations': 0
        }
        
        try:
            # 1. 修复无效的关联记录
            for issue in report.issues:
                if issue.type in ['invalid_class_relation', 'invalid_student_relation']:
                    for record in issue.affected_records:
                        relation = self.db.query(StudentClassRelation).filter(
                            StudentClassRelation.id == record['relation_id']
                        ).first()
                        if relation:
                            self.db.delete(relation)
                            fixed_counts['invalid_relations'] += 1
            
            # 2. 删除空班级（如果没有历史关联）
            for issue in report.issues:
                if issue.type == 'orphaned_class':
                    for record in issue.affected_records:
                        class_obj = self.db.query(Class).filter(
                            Class.id == record['id']
                        ).first()
                        if class_obj:
                            # 检查是否有历史关联
                            has_history = self.db.query(StudentClassRelation).filter(
                                StudentClassRelation.class_id == class_obj.id
                            ).first()
                            
                            if not has_history:
                                self.db.delete(class_obj)
                                fixed_counts['orphaned_classes'] += 1
            
            # 3. 修复重复学生记录（保留最新的）
            for issue in report.issues:
                if issue.type == 'duplicate_student':
                    records = issue.affected_records
                    if len(records) > 1:
                        # 按创建时间排序，保留最新的
                        sorted_records = sorted(records, key=lambda x: x.get('created_at', ''), reverse=True)
                        keep_record = sorted_records[0]
                        
                        for record in sorted_records[1:]:
                            student = self.db.query(Student).filter(
                                Student.id == record['id']
                            ).first()
                            if student:
                                # 转移关联关系到保留的学生
                                relations = self.db.query(StudentClassRelation).filter(
                                    StudentClassRelation.student_id == student.id
                                ).all()
                                
                                for relation in relations:
                                    # 检查保留的学生是否已有相同班级的关联
                                    existing = self.db.query(StudentClassRelation).filter(
                                        StudentClassRelation.student_id == keep_record['id'],
                                        StudentClassRelation.class_id == relation.class_id
                                    ).first()
                                    
                                    if not existing:
                                        relation.student_id = keep_record['id']
                                    else:
                                        self.db.delete(relation)
                                
                                # 删除重复的学生
                                self.db.delete(student)
                                fixed_counts['duplicate_students'] += 1
            
            # 4. 修复多个当前关联问题
            for issue in report.issues:
                if issue.type == 'multiple_current_relations':
                    for record in issue.affected_records:
                        relations = record['relations']
                        if len(relations) > 1:
                            # 保留最新的关联，其他标记为历史
                            sorted_relations = sorted(relations, key=lambda x: x.get('relation_id', 0), reverse=True)
                            
                            for rel_data in sorted_relations[1:]:
                                relation = self.db.query(StudentClassRelation).filter(
                                    StudentClassRelation.id == rel_data['relation_id']
                                ).first()
                                if relation:
                                    relation.is_current = 0
                                    fixed_counts['multiple_current_relations'] += 1
            
            self.db.commit()
            self.logger.info(f"✅ 自动修复完成: {fixed_counts}")
            
        except Exception as e:
            self.db.rollback()
            self.logger.error(f"❌ 自动修复失败: {str(e)}")
            raise
        
        return fixed_counts
    
    def manual_fix_orphaned_students(self, student_ids: List[int], target_class_id: int) -> int:
        """手动修复孤立学生 - 分配到指定班级"""
        fixed_count = 0
        
        try:
            # 验证目标班级存在
            target_class = self.db.query(Class).filter(Class.id == target_class_id).first()
            if not target_class:
                raise ValueError(f"目标班级 {target_class_id} 不存在")
            
            for student_id in student_ids:
                student = self.db.query(Student).filter(Student.id == student_id).first()
                if not student:
                    continue
                
                # 检查是否已有当前关联
                existing_relation = self.db.query(StudentClassRelation).filter(
                    StudentClassRelation.student_id == student_id,
                    StudentClassRelation.is_current == 1
                ).first()
                
                if not existing_relation:
                    # 创建新的关联
                    new_relation = StudentClassRelation(
                        student_id=student_id,
                        class_id=target_class_id,
                        is_current=1,
                        academic_year="2023-2024",  # 默认学年
                        join_date=datetime.now().date()
                    )
                    self.db.add(new_relation)
                    fixed_count += 1
            
            self.db.commit()
            self.logger.info(f"✅ 手动修复孤立学生完成: {fixed_count} 个")
            
        except Exception as e:
            self.db.rollback()
            self.logger.error(f"❌ 手动修复孤立学生失败: {str(e)}")
            raise
        
        return fixed_count
    
    def generate_data_quality_report(self, report: ValidationReport) -> Dict:
        """生成数据质量报告 - 需求 4.5"""
        
        # 计算数据质量分数
        total_records = report.total_students + report.total_classes + report.total_relations
        critical_weight = 10  # 严重问题权重
        warning_weight = 3   # 警告问题权重
        
        penalty_score = (report.critical_issues_count * critical_weight + 
                        report.warning_issues_count * warning_weight)
        
        # 质量分数 (0-100)
        if total_records == 0:
            quality_score = 100
        else:
            max_penalty = total_records * critical_weight  # 最大可能扣分
            quality_score = max(0, 100 - (penalty_score / max_penalty * 100))
        
        # 分类问题
        issues_by_type = {}
        for issue in report.issues:
            if issue.type not in issues_by_type:
                issues_by_type[issue.type] = []
            issues_by_type[issue.type].append(issue)
        
        # 生成建议
        recommendations = []
        if report.critical_issues_count > 0:
            recommendations.append("立即处理严重问题，这些问题可能影响系统正常运行")
        if report.warning_issues_count > 0:
            recommendations.append("关注警告问题，建议在维护窗口期间处理")
        if quality_score < 80:
            recommendations.append("数据质量较低，建议进行全面的数据清理")
        if quality_score >= 95:
            recommendations.append("数据质量良好，保持当前的数据管理实践")
        
        return {
            'summary': {
                'total_records': total_records,
                'total_issues': len(report.issues),
                'critical_issues': report.critical_issues_count,
                'warning_issues': report.warning_issues_count,
                'quality_score': round(quality_score, 2),
                'health_status': 'healthy' if report.is_healthy else 'needs_attention'
            },
            'details': {
                'students': {
                    'total': report.total_students,
                    'orphaned': len([i for i in report.issues if i.type == 'orphaned_student']),
                    'duplicated': len([i for i in report.issues if i.type == 'duplicate_student'])
                },
                'classes': {
                    'total': report.total_classes,
                    'orphaned': len([i for i in report.issues if i.type == 'orphaned_class'])
                },
                'relations': {
                    'total': report.total_relations,
                    'invalid': len([i for i in report.issues if 'relation' in i.type])
                }
            },
            'issues_by_type': {
                issue_type: len(issues) for issue_type, issues in issues_by_type.items()
            },
            'recommendations': recommendations,
            'validation_time': report.validation_time.isoformat()
        }

def create_data_validator(db: Session = None) -> DataValidator:
    """创建数据验证器实例"""
    if db is None:
        db = next(get_db())
    return DataValidator(db)

# 便捷函数
def validate_database() -> ValidationReport:
    """验证数据库完整性"""
    validator = create_data_validator()
    return validator.validate_all()

def auto_fix_database() -> Dict[str, int]:
    """自动修复数据库问题"""
    validator = create_data_validator()
    report = validator.validate_all()
    return validator.auto_fix_safe_issues(report)

def generate_quality_report() -> Dict:
    """生成数据质量报告"""
    validator = create_data_validator()
    report = validator.validate_all()
    return validator.generate_data_quality_report(report)

def fix_orphaned_students(student_ids: List[int], class_id: int) -> int:
    """修复孤立学生"""
    validator = create_data_validator()
    return validator.manual_fix_orphaned_students(student_ids, class_id)

if __name__ == "__main__":
    # 测试数据验证器
    print("🔍 开始数据库验证...")
    report = validate_database()
    
    print(f"\n📊 验证报告:")
    print(f"学生总数: {report.total_students}")
    print(f"班级总数: {report.total_classes}")
    print(f"关联总数: {report.total_relations}")
    print(f"问题总数: {len(report.issues)}")
    print(f"严重问题: {report.critical_issues_count}")
    print(f"警告问题: {report.warning_issues_count}")
    print(f"数据库健康: {'✅ 健康' if report.is_healthy else '❌ 有问题'}")
    
    if report.issues:
        print(f"\n🔍 问题详情:")
        for i, issue in enumerate(report.issues, 1):
            print(f"{i}. [{issue.severity.upper()}] {issue.description}")
            print(f"   修复建议: {issue.suggested_fix}")