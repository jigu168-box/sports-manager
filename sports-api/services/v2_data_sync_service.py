#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
V2系统数据同步服务
实现体育系统与学术系统的数据同步
集成现有V2学生管理API、班级管理API和学年管理API
"""

from typing import Dict, List, Optional, Any
from sqlalchemy.orm import Session
from sqlalchemy import text, and_, or_
from datetime import datetime, date
import logging
import json
import asyncio
from dataclasses import dataclass

# 导入现有服务
from .academic_year_service_simple import AcademicYearService

# 配置日志
logger = logging.getLogger(__name__)

@dataclass
class SyncResult:
    """同步结果数据类"""
    success: bool
    total_processed: int
    success_count: int
    failed_count: int
    errors: List[str]
    sync_time: str
    details: Dict[str, Any]

class V2DataSyncService:
    """V2系统数据同步服务"""
    
    def __init__(self, db_session: Session):
        self.db = db_session
        self.academic_year_service = AcademicYearService(db_session)
        
    async def sync_all_systems(self) -> Dict[str, Any]:
        """
        同步所有系统数据
        
        集成现有V2学生管理API、班级管理API、学年管理API
        实现体育系统与学术系统的数据同步
        """
        try:
            logger.info("开始V2系统全量数据同步")
            
            sync_results = {
                "sync_id": f"sync_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                "start_time": datetime.now().isoformat(),
                "status": "in_progress",
                "results": {}
            }
            
            # 1. 同步学年管理数据
            logger.info("同步学年管理数据...")
            academic_year_result = await self._sync_academic_year_data()
            sync_results["results"]["academic_year"] = academic_year_result
            
            # 2. 同步学生管理数据
            logger.info("同步学生管理数据...")
            student_result = await self._sync_student_data()
            sync_results["results"]["students"] = student_result
            
            # 3. 同步班级管理数据
            logger.info("同步班级管理数据...")
            class_result = await self._sync_class_data()
            sync_results["results"]["classes"] = class_result
            
            # 4. 同步体育系统数据
            logger.info("同步体育系统数据...")
            sports_result = await self._sync_sports_data()
            sync_results["results"]["sports"] = sports_result
            
            # 5. 验证数据一致性
            logger.info("验证数据一致性...")
            consistency_result = await self._verify_data_consistency()
            sync_results["results"]["consistency"] = consistency_result
            
            # 计算总体结果
            total_success = all(
                result.get("success", False) 
                for result in sync_results["results"].values()
            )
            
            sync_results.update({
                "end_time": datetime.now().isoformat(),
                "status": "completed" if total_success else "completed_with_errors",
                "overall_success": total_success,
                "summary": self._generate_sync_summary(sync_results["results"])
            })
            
            logger.info(f"V2系统数据同步完成，总体状态: {sync_results['status']}")
            
            return sync_results
            
        except Exception as e:
            logger.error(f"V2系统数据同步失败: {str(e)}")
            return {
                "sync_id": f"sync_error_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                "status": "failed",
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
    
    async def _sync_academic_year_data(self) -> Dict[str, Any]:
        """
        同步学年管理数据
        
        集成现有V2学年管理API
        """
        try:
            # 获取当前学年信息
            current_year_info = self.academic_year_service.get_current_academic_year()
            
            if not current_year_info["success"]:
                logger.warning("无法获取当前学年，尝试设置默认学年")
                current_year = self.academic_year_service.generate_current_year()
                set_result = self.academic_year_service.set_current_academic_year(current_year)
                if not set_result["success"]:
                    raise Exception(f"设置默认学年失败: {set_result.get('error')}")
                current_year_info = {"success": True, "current_academic_year": current_year}
            
            # 迁移现有数据的学年信息
            migration_result = self.academic_year_service.migrate_existing_data()
            
            # 获取学年统计信息
            stats_result = self.academic_year_service.get_year_statistics()
            
            return {
                "success": True,
                "current_academic_year": current_year_info["current_academic_year"],
                "migration_result": migration_result,
                "statistics": stats_result.get("data", {}),
                "sync_time": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"学年数据同步失败: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "sync_time": datetime.now().isoformat()
            }
    
    async def _sync_student_data(self) -> Dict[str, Any]:
        """
        同步学生管理数据
        
        集成现有V2学生管理API
        确保学生数据与体育系统的一致性
        """
        try:
            # 获取学生统计信息
            student_stats = await self._get_student_statistics()
            
            # 检查学生-班级关联的一致性
            relation_check = await self._check_student_class_relations()
            
            # 更新学生数据的学年信息
            current_year_info = self.academic_year_service.get_current_academic_year()
            current_year = current_year_info.get("current_academic_year", "2024-2025")
            
            # 更新没有学年信息的学生关联记录
            updated_relations = self.db.execute(text("""
                UPDATE student_class_relations 
                SET academic_year = :year_code 
                WHERE academic_year IS NULL OR academic_year = ''
            """), {"year_code": current_year}).rowcount
            
            self.db.commit()
            
            return {
                "success": True,
                "student_statistics": student_stats,
                "relation_consistency": relation_check,
                "updated_relations": updated_relations,
                "current_academic_year": current_year,
                "sync_time": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"学生数据同步失败: {str(e)}")
            self.db.rollback()
            return {
                "success": False,
                "error": str(e),
                "sync_time": datetime.now().isoformat()
            }
    
    async def _sync_class_data(self) -> Dict[str, Any]:
        """
        同步班级管理数据
        
        集成现有V2班级管理API
        确保班级数据与体育系统的一致性
        """
        try:
            # 获取班级统计信息
            class_stats = await self._get_class_statistics()
            
            # 检查班级数据的完整性
            integrity_check = await self._check_class_data_integrity()
            
            # 更新班级数据的学年信息
            current_year_info = self.academic_year_service.get_current_academic_year()
            current_year = current_year_info.get("current_academic_year", "2024-2025")
            
            # 更新没有学年信息的班级记录
            updated_classes = self.db.execute(text("""
                UPDATE classes 
                SET academic_year = :year_code 
                WHERE academic_year IS NULL OR academic_year = ''
            """), {"year_code": current_year}).rowcount
            
            # 同步班级学生数统计
            sync_student_count_result = await self._sync_class_student_counts()
            
            self.db.commit()
            
            return {
                "success": True,
                "class_statistics": class_stats,
                "integrity_check": integrity_check,
                "updated_classes": updated_classes,
                "student_count_sync": sync_student_count_result,
                "current_academic_year": current_year,
                "sync_time": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"班级数据同步失败: {str(e)}")
            self.db.rollback()
            return {
                "success": False,
                "error": str(e),
                "sync_time": datetime.now().isoformat()
            }
    
    async def _sync_sports_data(self) -> Dict[str, Any]:
        """
        同步体育系统数据
        
        确保体测记录与学生、班级、学年数据的一致性
        """
        try:
            # 检查体测记录表是否存在
            table_exists = self.db.execute(text("""
                SELECT name FROM sqlite_master 
                WHERE type='table' AND name='physical_test_records'
            """)).fetchone()
            
            if not table_exists:
                logger.info("体测记录表不存在，创建基础表结构")
                await self._create_physical_test_tables()
            
            # 获取体测数据统计
            sports_stats = await self._get_sports_statistics()
            
            # 同步体测记录的学年信息
            current_year_info = self.academic_year_service.get_current_academic_year()
            current_year = current_year_info.get("current_academic_year", "2024-2025")
            
            updated_tests = 0
            if table_exists:
                updated_tests = self.db.execute(text("""
                    UPDATE physical_test_records 
                    SET academic_year = :year_code 
                    WHERE academic_year IS NULL OR academic_year = ''
                """), {"year_code": current_year}).rowcount
            
            # 验证体测记录与学生数据的关联
            orphaned_tests = await self._check_orphaned_test_records()
            
            # 同步体测项目配置
            test_items_sync = await self._sync_test_items_config()
            
            self.db.commit()
            
            return {
                "success": True,
                "table_exists": bool(table_exists),
                "sports_statistics": sports_stats,
                "updated_test_records": updated_tests,
                "orphaned_tests": orphaned_tests,
                "test_items_config": test_items_sync,
                "current_academic_year": current_year,
                "sync_time": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"体育数据同步失败: {str(e)}")
            self.db.rollback()
            return {
                "success": False,
                "error": str(e),
                "sync_time": datetime.now().isoformat()
            }
    
    async def _verify_data_consistency(self) -> Dict[str, Any]:
        """
        验证数据一致性
        
        检查各系统间数据的一致性和完整性
        """
        try:
            consistency_checks = {}
            
            # 1. 学生-班级关联一致性
            consistency_checks["student_class_relations"] = await self._check_student_class_consistency()
            
            # 2. 体测记录-学生关联一致性
            consistency_checks["physical_test_student_relations"] = await self._check_test_student_consistency()
            
            # 3. 学年数据一致性
            consistency_checks["academic_year_consistency"] = await self._check_academic_year_consistency()
            
            # 4. 数据完整性检查
            consistency_checks["data_integrity"] = await self._check_data_integrity()
            
            # 计算总体一致性分数
            total_checks = len(consistency_checks)
            passed_checks = sum(1 for check in consistency_checks.values() if check.get("consistent", False))
            consistency_score = (passed_checks / total_checks) * 100 if total_checks > 0 else 0
            
            return {
                "success": True,
                "consistency_score": round(consistency_score, 1),
                "total_checks": total_checks,
                "passed_checks": passed_checks,
                "failed_checks": total_checks - passed_checks,
                "detailed_checks": consistency_checks,
                "overall_consistent": consistency_score >= 90,
                "check_time": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"数据一致性验证失败: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "check_time": datetime.now().isoformat()
            }
    
    async def _get_student_statistics(self) -> Dict[str, Any]:
        """获取学生统计信息"""
        try:
            # 总学生数
            total_students = self.db.execute(text("SELECT COUNT(*) FROM students")).scalar()
            
            # 活跃学生数
            active_students = self.db.execute(text("""
                SELECT COUNT(*) FROM students WHERE status = 'active'
            """)).scalar()
            
            # 按年级统计
            grade_stats = self.db.execute(text("""
                SELECT c.grade_code, c.grade, COUNT(scr.student_id) as count
                FROM classes c
                LEFT JOIN student_class_relations scr ON c.id = scr.class_id AND scr.is_current = 1
                GROUP BY c.grade_code, c.grade
                ORDER BY c.grade_code
            """)).fetchall()
            
            # 按性别统计
            gender_stats = self.db.execute(text("""
                SELECT gender, COUNT(*) as count
                FROM students
                WHERE status = 'active'
                GROUP BY gender
            """)).fetchall()
            
            return {
                "total_students": total_students,
                "active_students": active_students,
                "inactive_students": total_students - active_students,
                "grade_distribution": [
                    {"grade_code": row[0], "grade_name": row[1], "count": row[2]}
                    for row in grade_stats
                ],
                "gender_distribution": [
                    {"gender": row[0], "count": row[1]}
                    for row in gender_stats
                ]
            }
            
        except Exception as e:
            logger.error(f"获取学生统计失败: {str(e)}")
            return {"error": str(e)}
    
    async def _get_class_statistics(self) -> Dict[str, Any]:
        """获取班级统计信息"""
        try:
            # 总班级数
            total_classes = self.db.execute(text("SELECT COUNT(*) FROM classes")).scalar()
            
            # 活跃班级数
            active_classes = self.db.execute(text("""
                SELECT COUNT(*) FROM classes WHERE status = 'active'
            """)).scalar()
            
            # 按年级统计班级数
            grade_class_stats = self.db.execute(text("""
                SELECT grade_code, grade, COUNT(*) as class_count
                FROM classes
                WHERE status = 'active'
                GROUP BY grade_code, grade
                ORDER BY grade_code
            """)).fetchall()
            
            # 班级学生数统计
            class_student_stats = self.db.execute(text("""
                SELECT 
                    AVG(student_count) as avg_students_per_class,
                    MIN(student_count) as min_students,
                    MAX(student_count) as max_students
                FROM (
                    SELECT c.id, COUNT(scr.student_id) as student_count
                    FROM classes c
                    LEFT JOIN student_class_relations scr ON c.id = scr.class_id AND scr.is_current = 1
                    WHERE c.status = 'active'
                    GROUP BY c.id
                )
            """)).fetchone()
            
            return {
                "total_classes": total_classes,
                "active_classes": active_classes,
                "inactive_classes": total_classes - active_classes,
                "grade_distribution": [
                    {"grade_code": row[0], "grade_name": row[1], "class_count": row[2]}
                    for row in grade_class_stats
                ],
                "student_distribution": {
                    "avg_students_per_class": round(class_student_stats[0] or 0, 1),
                    "min_students": class_student_stats[1] or 0,
                    "max_students": class_student_stats[2] or 0
                }
            }
            
        except Exception as e:
            logger.error(f"获取班级统计失败: {str(e)}")
            return {"error": str(e)}
    
    async def _get_sports_statistics(self) -> Dict[str, Any]:
        """获取体育系统统计信息"""
        try:
            # 检查体测记录表是否存在
            table_exists = self.db.execute(text("""
                SELECT name FROM sqlite_master 
                WHERE type='table' AND name='physical_test_records'
            """)).fetchone()
            
            if not table_exists:
                return {
                    "table_exists": False,
                    "total_records": 0,
                    "message": "体测记录表不存在"
                }
            
            # 总体测记录数
            total_records = self.db.execute(text("SELECT COUNT(*) FROM physical_test_records")).scalar()
            
            # 按学年统计
            year_stats = self.db.execute(text("""
                SELECT academic_year, COUNT(*) as count
                FROM physical_test_records
                GROUP BY academic_year
                ORDER BY academic_year DESC
            """)).fetchall()
            
            # 按年级统计
            grade_stats = self.db.execute(text("""
                SELECT grade, COUNT(*) as count
                FROM physical_test_records
                WHERE grade IS NOT NULL
                GROUP BY grade
                ORDER BY grade
            """)).fetchall()
            
            # 审核状态统计
            approval_stats = self.db.execute(text("""
                SELECT 
                    SUM(CASE WHEN is_approved = 1 THEN 1 ELSE 0 END) as approved,
                    SUM(CASE WHEN is_approved = 0 OR is_approved IS NULL THEN 1 ELSE 0 END) as pending
                FROM physical_test_records
            """)).fetchone()
            
            return {
                "table_exists": True,
                "total_records": total_records,
                "year_distribution": [
                    {"academic_year": row[0], "count": row[1]}
                    for row in year_stats
                ],
                "grade_distribution": [
                    {"grade": row[0], "count": row[1]}
                    for row in grade_stats
                ],
                "approval_status": {
                    "approved": approval_stats[0] or 0,
                    "pending": approval_stats[1] or 0
                }
            }
            
        except Exception as e:
            logger.error(f"获取体育统计失败: {str(e)}")
            return {"error": str(e)}
    
    async def _check_student_class_relations(self) -> Dict[str, Any]:
        """检查学生-班级关联的一致性"""
        try:
            # 检查孤立的学生关联记录（学生不存在）
            orphaned_relations = self.db.execute(text("""
                SELECT COUNT(*) FROM student_class_relations scr
                LEFT JOIN students s ON scr.student_id = s.id
                WHERE s.id IS NULL
            """)).scalar()
            
            # 检查孤立的班级关联记录（班级不存在）
            orphaned_class_relations = self.db.execute(text("""
                SELECT COUNT(*) FROM student_class_relations scr
                LEFT JOIN classes c ON scr.class_id = c.id
                WHERE c.id IS NULL
            """)).scalar()
            
            # 检查重复的当前关联记录
            duplicate_current_relations = self.db.execute(text("""
                SELECT student_id, COUNT(*) as count
                FROM student_class_relations
                WHERE is_current = 1
                GROUP BY student_id
                HAVING COUNT(*) > 1
            """)).fetchall()
            
            # 检查没有当前班级的活跃学生
            students_without_class = self.db.execute(text("""
                SELECT COUNT(*) FROM students s
                LEFT JOIN student_class_relations scr ON s.id = scr.student_id AND scr.is_current = 1
                WHERE s.status = 'active' AND scr.student_id IS NULL
            """)).scalar()
            
            return {
                "consistent": (orphaned_relations == 0 and orphaned_class_relations == 0 and 
                             len(duplicate_current_relations) == 0),
                "orphaned_student_relations": orphaned_relations,
                "orphaned_class_relations": orphaned_class_relations,
                "duplicate_current_relations": len(duplicate_current_relations),
                "students_without_class": students_without_class,
                "issues_found": orphaned_relations + orphaned_class_relations + len(duplicate_current_relations)
            }
            
        except Exception as e:
            logger.error(f"检查学生-班级关联失败: {str(e)}")
            return {"error": str(e)}
    
    async def _check_class_data_integrity(self) -> Dict[str, Any]:
        """检查班级数据完整性"""
        try:
            # 检查缺少必要字段的班级
            missing_grade_code = self.db.execute(text("""
                SELECT COUNT(*) FROM classes 
                WHERE grade_code IS NULL OR grade_code = ''
            """)).scalar()
            
            missing_class_code = self.db.execute(text("""
                SELECT COUNT(*) FROM classes 
                WHERE class_code IS NULL OR class_code = ''
            """)).scalar()
            
            missing_class_name = self.db.execute(text("""
                SELECT COUNT(*) FROM classes 
                WHERE class_name IS NULL OR class_name = ''
            """)).scalar()
            
            # 检查重复的班级编码
            duplicate_class_codes = self.db.execute(text("""
                SELECT class_code, COUNT(*) as count
                FROM classes
                WHERE class_code IS NOT NULL AND class_code != ''
                GROUP BY class_code
                HAVING COUNT(*) > 1
            """)).fetchall()
            
            return {
                "consistent": (missing_grade_code == 0 and missing_class_code == 0 and 
                             missing_class_name == 0 and len(duplicate_class_codes) == 0),
                "missing_grade_code": missing_grade_code,
                "missing_class_code": missing_class_code,
                "missing_class_name": missing_class_name,
                "duplicate_class_codes": len(duplicate_class_codes),
                "total_issues": missing_grade_code + missing_class_code + missing_class_name + len(duplicate_class_codes)
            }
            
        except Exception as e:
            logger.error(f"检查班级数据完整性失败: {str(e)}")
            return {"error": str(e)}
    
    async def _sync_class_student_counts(self) -> Dict[str, Any]:
        """同步班级学生数统计"""
        try:
            # 更新班级的当前学生数
            updated_count = self.db.execute(text("""
                UPDATE classes 
                SET current_student_count = (
                    SELECT COUNT(*)
                    FROM student_class_relations scr
                    JOIN students s ON scr.student_id = s.id
                    WHERE scr.class_id = classes.id 
                    AND scr.is_current = 1 
                    AND s.status = 'active'
                )
            """)).rowcount
            
            # 获取更新后的统计
            class_counts = self.db.execute(text("""
                SELECT 
                    COUNT(*) as total_classes,
                    AVG(current_student_count) as avg_students,
                    MIN(current_student_count) as min_students,
                    MAX(current_student_count) as max_students
                FROM classes
                WHERE status = 'active'
            """)).fetchone()
            
            return {
                "success": True,
                "updated_classes": updated_count,
                "statistics": {
                    "total_classes": class_counts[0],
                    "avg_students": round(class_counts[1] or 0, 1),
                    "min_students": class_counts[2] or 0,
                    "max_students": class_counts[3] or 0
                }
            }
            
        except Exception as e:
            logger.error(f"同步班级学生数失败: {str(e)}")
            return {"success": False, "error": str(e)}
    
    async def _create_physical_test_tables(self) -> None:
        """创建体测相关表结构"""
        try:
            # 创建体测记录表
            self.db.execute(text("""
                CREATE TABLE IF NOT EXISTS physical_test_records (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    student_id INTEGER NOT NULL,
                    class_id INTEGER,
                    academic_year TEXT,
                    test_date DATE,
                    test_type TEXT DEFAULT 'annual',
                    grade TEXT,
                    height REAL,
                    weight REAL,
                    vital_capacity INTEGER,
                    run_50m REAL,
                    run_800m REAL,
                    run_1000m REAL,
                    sit_and_reach REAL,
                    standing_long_jump INTEGER,
                    pull_up INTEGER,
                    skip_rope INTEGER,
                    total_score REAL,
                    grade_level TEXT,
                    is_official BOOLEAN DEFAULT 1,
                    is_approved BOOLEAN DEFAULT 0,
                    approved_by TEXT,
                    approved_time DATETIME,
                    tester_name TEXT,
                    test_notes TEXT,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (student_id) REFERENCES students (id),
                    FOREIGN KEY (class_id) REFERENCES classes (id)
                )
            """))
            
            # 创建体测项目配置表
            self.db.execute(text("""
                CREATE TABLE IF NOT EXISTS physical_test_items (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    item_name TEXT NOT NULL,
                    item_code TEXT UNIQUE NOT NULL,
                    item_type TEXT DEFAULT 'required',
                    unit TEXT,
                    min_value REAL,
                    max_value REAL,
                    weight INTEGER DEFAULT 0,
                    applicable_grades TEXT,
                    applicable_genders TEXT,
                    applicable_stages TEXT,
                    is_preset BOOLEAN DEFAULT 1,
                    description TEXT,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            """))
            
            self.db.commit()
            logger.info("体测表结构创建成功")
            
        except Exception as e:
            logger.error(f"创建体测表结构失败: {str(e)}")
            self.db.rollback()
            raise
    
    async def _check_orphaned_test_records(self) -> Dict[str, Any]:
        """检查孤立的体测记录"""
        try:
            # 检查体测记录表是否存在
            table_exists = self.db.execute(text("""
                SELECT name FROM sqlite_master 
                WHERE type='table' AND name='physical_test_records'
            """)).fetchone()
            
            if not table_exists:
                return {"table_exists": False, "orphaned_count": 0}
            
            # 检查引用不存在学生的体测记录
            orphaned_student_tests = self.db.execute(text("""
                SELECT COUNT(*) FROM physical_test_records ptr
                LEFT JOIN students s ON ptr.student_id = s.id
                WHERE s.id IS NULL
            """)).scalar()
            
            # 检查引用不存在班级的体测记录
            orphaned_class_tests = self.db.execute(text("""
                SELECT COUNT(*) FROM physical_test_records ptr
                LEFT JOIN classes c ON ptr.class_id = c.id
                WHERE ptr.class_id IS NOT NULL AND c.id IS NULL
            """)).scalar()
            
            return {
                "table_exists": True,
                "orphaned_student_tests": orphaned_student_tests,
                "orphaned_class_tests": orphaned_class_tests,
                "total_orphaned": orphaned_student_tests + orphaned_class_tests,
                "has_orphaned_records": (orphaned_student_tests + orphaned_class_tests) > 0
            }
            
        except Exception as e:
            logger.error(f"检查孤立体测记录失败: {str(e)}")
            return {"error": str(e)}
    
    async def _sync_test_items_config(self) -> Dict[str, Any]:
        """同步体测项目配置"""
        try:
            # 检查体测项目表是否存在
            table_exists = self.db.execute(text("""
                SELECT name FROM sqlite_master 
                WHERE type='table' AND name='physical_test_items'
            """)).fetchone()
            
            if not table_exists:
                return {"table_exists": False, "items_synced": 0}
            
            # 检查是否已有预设项目
            existing_items = self.db.execute(text("""
                SELECT COUNT(*) FROM physical_test_items WHERE is_preset = 1
            """)).scalar()
            
            if existing_items == 0:
                # 插入国家标准体测项目
                preset_items = [
                    ("身高体重", "height_weight", "required", "cm/kg", 15, "小学,初中,高中", "男,女", "基础测量项目"),
                    ("肺活量", "vital_capacity", "required", "ml", 15, "小学,初中,高中", "男,女", "心肺功能测试"),
                    ("50米跑", "run_50m", "required", "秒", 20, "小学,初中,高中", "男,女", "速度素质测试"),
                    ("坐位体前屈", "sit_and_reach", "required", "cm", 10, "小学,初中,高中", "男,女", "柔韧性测试"),
                    ("1分钟跳绳", "skip_rope", "required", "个", 20, "小学", "男,女", "协调性和耐力测试"),
                    ("立定跳远", "standing_long_jump", "required", "cm", 20, "小学,初中,高中", "男,女", "下肢爆发力测试")
                ]
                
                for item in preset_items:
                    self.db.execute(text("""
                        INSERT OR IGNORE INTO physical_test_items 
                        (item_name, item_code, item_type, unit, weight, applicable_stages, applicable_genders, description, is_preset)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, 1)
                    """), item)
                
                self.db.commit()
                synced_items = len(preset_items)
            else:
                synced_items = existing_items
            
            return {
                "table_exists": True,
                "items_synced": synced_items,
                "existing_items": existing_items,
                "preset_items_available": True
            }
            
        except Exception as e:
            logger.error(f"同步体测项目配置失败: {str(e)}")
            self.db.rollback()
            return {"error": str(e)}
    
    async def _check_student_class_consistency(self) -> Dict[str, Any]:
        """检查学生-班级关联一致性"""
        try:
            # 检查学生是否都有有效的班级关联
            students_without_class = self.db.execute(text("""
                SELECT COUNT(*) FROM students s
                LEFT JOIN student_class_relations scr ON s.id = scr.student_id AND scr.is_current = 1
                WHERE s.status = 'active' AND scr.student_id IS NULL
            """)).scalar()
            
            # 检查班级关联是否都指向有效的学生和班级
            invalid_relations = self.db.execute(text("""
                SELECT COUNT(*) FROM student_class_relations scr
                LEFT JOIN students s ON scr.student_id = s.id
                LEFT JOIN classes c ON scr.class_id = c.id
                WHERE s.id IS NULL OR c.id IS NULL
            """)).scalar()
            
            # 检查是否有学生有多个当前班级关联
            duplicate_relations = self.db.execute(text("""
                SELECT COUNT(*) FROM (
                    SELECT student_id
                    FROM student_class_relations
                    WHERE is_current = 1
                    GROUP BY student_id
                    HAVING COUNT(*) > 1
                )
            """)).scalar()
            
            total_issues = students_without_class + invalid_relations + duplicate_relations
            
            return {
                "consistent": total_issues == 0,
                "students_without_class": students_without_class,
                "invalid_relations": invalid_relations,
                "duplicate_relations": duplicate_relations,
                "total_issues": total_issues
            }
            
        except Exception as e:
            logger.error(f"检查学生-班级一致性失败: {str(e)}")
            return {"error": str(e)}
    
    async def _check_test_student_consistency(self) -> Dict[str, Any]:
        """检查体测记录-学生关联一致性"""
        try:
            # 检查体测记录表是否存在
            table_exists = self.db.execute(text("""
                SELECT name FROM sqlite_master 
                WHERE type='table' AND name='physical_test_records'
            """)).fetchone()
            
            if not table_exists:
                return {"consistent": True, "table_exists": False, "message": "体测记录表不存在"}
            
            # 检查体测记录是否都指向有效的学生
            invalid_student_refs = self.db.execute(text("""
                SELECT COUNT(*) FROM physical_test_records ptr
                LEFT JOIN students s ON ptr.student_id = s.id
                WHERE s.id IS NULL
            """)).scalar()
            
            # 检查体测记录是否都指向有效的班级（如果指定了班级）
            invalid_class_refs = self.db.execute(text("""
                SELECT COUNT(*) FROM physical_test_records ptr
                LEFT JOIN classes c ON ptr.class_id = c.id
                WHERE ptr.class_id IS NOT NULL AND c.id IS NULL
            """)).scalar()
            
            total_issues = invalid_student_refs + invalid_class_refs
            
            return {
                "consistent": total_issues == 0,
                "table_exists": True,
                "invalid_student_references": invalid_student_refs,
                "invalid_class_references": invalid_class_refs,
                "total_issues": total_issues
            }
            
        except Exception as e:
            logger.error(f"检查体测-学生一致性失败: {str(e)}")
            return {"error": str(e)}
    
    async def _check_academic_year_consistency(self) -> Dict[str, Any]:
        """检查学年数据一致性"""
        try:
            # 获取当前学年
            current_year_info = self.academic_year_service.get_current_academic_year()
            current_year = current_year_info.get("current_academic_year", "")
            
            # 检查各表中缺少学年信息的记录
            tables_to_check = [
                ("classes", "academic_year"),
                ("student_class_relations", "academic_year")
            ]
            
            missing_year_data = {}
            total_missing = 0
            
            for table_name, year_column in tables_to_check:
                try:
                    missing_count = self.db.execute(text(f"""
                        SELECT COUNT(*) FROM {table_name} 
                        WHERE {year_column} IS NULL OR {year_column} = ''
                    """)).scalar()
                    
                    missing_year_data[table_name] = missing_count
                    total_missing += missing_count
                    
                except Exception as e:
                    missing_year_data[table_name] = f"Error: {str(e)}"
            
            # 检查体测记录表（如果存在）
            table_exists = self.db.execute(text("""
                SELECT name FROM sqlite_master 
                WHERE type='table' AND name='physical_test_records'
            """)).fetchone()
            
            if table_exists:
                try:
                    missing_test_year = self.db.execute(text("""
                        SELECT COUNT(*) FROM physical_test_records 
                        WHERE academic_year IS NULL OR academic_year = ''
                    """)).scalar()
                    
                    missing_year_data["physical_test_records"] = missing_test_year
                    total_missing += missing_test_year
                    
                except Exception as e:
                    missing_year_data["physical_test_records"] = f"Error: {str(e)}"
            
            return {
                "consistent": total_missing == 0,
                "current_academic_year": current_year,
                "missing_year_data": missing_year_data,
                "total_missing_records": total_missing,
                "tables_checked": len(tables_to_check) + (1 if table_exists else 0)
            }
            
        except Exception as e:
            logger.error(f"检查学年一致性失败: {str(e)}")
            return {"error": str(e)}
    
    async def _check_data_integrity(self) -> Dict[str, Any]:
        """检查数据完整性"""
        try:
            integrity_checks = {}
            
            # 检查主要表的记录数
            tables = ["students", "classes", "student_class_relations"]
            for table in tables:
                try:
                    count = self.db.execute(text(f"SELECT COUNT(*) FROM {table}")).scalar()
                    integrity_checks[f"{table}_count"] = count
                except Exception as e:
                    integrity_checks[f"{table}_count"] = f"Error: {str(e)}"
            
            # 检查外键约束
            foreign_key_issues = 0
            
            # 学生-班级关联的外键检查
            try:
                orphaned_relations = self.db.execute(text("""
                    SELECT COUNT(*) FROM student_class_relations scr
                    LEFT JOIN students s ON scr.student_id = s.id
                    LEFT JOIN classes c ON scr.class_id = c.id
                    WHERE s.id IS NULL OR c.id IS NULL
                """)).scalar()
                
                integrity_checks["orphaned_relations"] = orphaned_relations
                foreign_key_issues += orphaned_relations
                
            except Exception as e:
                integrity_checks["orphaned_relations"] = f"Error: {str(e)}"
            
            # 检查数据类型一致性
            data_type_issues = 0
            
            # 检查学生性别字段
            try:
                invalid_genders = self.db.execute(text("""
                    SELECT COUNT(*) FROM students 
                    WHERE gender NOT IN ('male', 'female') AND gender IS NOT NULL
                """)).scalar()
                
                integrity_checks["invalid_genders"] = invalid_genders
                data_type_issues += invalid_genders
                
            except Exception as e:
                integrity_checks["invalid_genders"] = f"Error: {str(e)}"
            
            total_issues = foreign_key_issues + data_type_issues
            
            return {
                "consistent": total_issues == 0,
                "foreign_key_issues": foreign_key_issues,
                "data_type_issues": data_type_issues,
                "total_issues": total_issues,
                "detailed_checks": integrity_checks
            }
            
        except Exception as e:
            logger.error(f"检查数据完整性失败: {str(e)}")
            return {"error": str(e)}
    
    def _generate_sync_summary(self, results: Dict[str, Any]) -> Dict[str, Any]:
        """生成同步结果摘要"""
        try:
            summary = {
                "total_modules": len(results),
                "successful_modules": 0,
                "failed_modules": 0,
                "warnings": [],
                "recommendations": []
            }
            
            for module_name, result in results.items():
                if result.get("success", False):
                    summary["successful_modules"] += 1
                else:
                    summary["failed_modules"] += 1
                    summary["warnings"].append(f"{module_name}模块同步失败")
            
            # 生成建议
            if summary["failed_modules"] > 0:
                summary["recommendations"].append("建议检查失败模块的错误日志并重新同步")
            
            if "consistency" in results:
                consistency_result = results["consistency"]
                if not consistency_result.get("overall_consistent", True):
                    summary["warnings"].append("数据一致性检查发现问题")
                    summary["recommendations"].append("建议修复数据一致性问题")
            
            # 计算成功率
            success_rate = (summary["successful_modules"] / summary["total_modules"]) * 100 if summary["total_modules"] > 0 else 0
            summary["success_rate"] = round(success_rate, 1)
            
            return summary
            
        except Exception as e:
            logger.error(f"生成同步摘要失败: {str(e)}")
            return {"error": str(e)}
    
    async def get_sync_status(self) -> Dict[str, Any]:
        """获取同步状态信息"""
        try:
            # 获取各系统的基本状态
            status_info = {
                "timestamp": datetime.now().isoformat(),
                "systems": {}
            }
            
            # 学年管理系统状态
            academic_year_info = self.academic_year_service.get_current_academic_year()
            status_info["systems"]["academic_year"] = {
                "status": "healthy" if academic_year_info["success"] else "warning",
                "current_year": academic_year_info.get("current_academic_year", "unknown"),
                "source": academic_year_info.get("source", "unknown")
            }
            
            # 学生管理系统状态
            student_count = self.db.execute(text("SELECT COUNT(*) FROM students")).scalar()
            active_student_count = self.db.execute(text("SELECT COUNT(*) FROM students WHERE status = 'active'")).scalar()
            status_info["systems"]["students"] = {
                "status": "healthy",
                "total_students": student_count,
                "active_students": active_student_count
            }
            
            # 班级管理系统状态
            class_count = self.db.execute(text("SELECT COUNT(*) FROM classes")).scalar()
            active_class_count = self.db.execute(text("SELECT COUNT(*) FROM classes WHERE status = 'active'")).scalar()
            status_info["systems"]["classes"] = {
                "status": "healthy",
                "total_classes": class_count,
                "active_classes": active_class_count
            }
            
            # 体育系统状态
            sports_table_exists = self.db.execute(text("""
                SELECT name FROM sqlite_master 
                WHERE type='table' AND name='physical_test_records'
            """)).fetchone()
            
            if sports_table_exists:
                test_count = self.db.execute(text("SELECT COUNT(*) FROM physical_test_records")).scalar()
                status_info["systems"]["sports"] = {
                    "status": "healthy",
                    "table_exists": True,
                    "total_records": test_count
                }
            else:
                status_info["systems"]["sports"] = {
                    "status": "warning",
                    "table_exists": False,
                    "message": "体测记录表不存在"
                }
            
            # 计算总体健康状态
            healthy_systems = sum(1 for system in status_info["systems"].values() if system["status"] == "healthy")
            total_systems = len(status_info["systems"])
            
            status_info["overall_status"] = "healthy" if healthy_systems == total_systems else "warning"
            status_info["health_score"] = round((healthy_systems / total_systems) * 100, 1)
            
            return status_info
            
        except Exception as e:
            logger.error(f"获取同步状态失败: {str(e)}")
            return {
                "timestamp": datetime.now().isoformat(),
                "overall_status": "error",
                "error": str(e)
            }