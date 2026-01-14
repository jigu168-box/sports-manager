#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
学年管理服务 - 精简版
专注核心功能，快速实现
"""

from typing import Dict, List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import text
from datetime import datetime
import re

class AcademicYearService:
    """学年管理服务 - 精简版"""
    
    def __init__(self, db_session: Session):
        self.db = db_session
    
    @staticmethod
    def generate_current_year() -> str:
        """生成当前学年编码"""
        now = datetime.now()
        current_year = now.year
        current_month = now.month
        
        # 9月开始新学年
        start_year = current_year if current_month >= 9 else current_year - 1
        return f"{start_year}-{start_year + 1}"
    
    @staticmethod
    def validate_year_code(year_code: str) -> bool:
        """验证学年编码格式"""
        if not year_code:
            return False
            
        pattern = r'^\d{4}-\d{4}$'
        if not re.match(pattern, year_code):
            return False
        
        try:
            start_year, end_year = map(int, year_code.split('-'))
            return end_year == start_year + 1
        except:
            return False
    
    def get_current_academic_year(self) -> Dict:
        """获取当前学年"""
        try:
            # 从系统设置获取
            result = self.db.execute(text("""
                SELECT setting_value FROM system_settings 
                WHERE setting_key = 'current_academic_year'
            """)).scalar()
            
            if result and self.validate_year_code(result):
                return {
                    'success': True,
                    'current_academic_year': result,
                    'year_name': f'{result}学年',
                    'source': 'system_settings'
                }
            
            # 降级处理：自动生成
            current_year = self.generate_current_year()
            
            # 尝试设置到数据库
            try:
                self.set_current_academic_year(current_year)
            except:
                pass  # 设置失败也不影响返回
            
            return {
                'success': True,
                'current_academic_year': current_year,
                'year_name': f'{current_year}学年',
                'source': 'auto_generated'
            }
            
        except Exception as e:
            # 完全降级：返回计算出的当前学年
            current_year = self.generate_current_year()
            return {
                'success': False,
                'current_academic_year': current_year,
                'year_name': f'{current_year}学年',
                'source': 'fallback',
                'error': str(e)
            }
    
    def set_current_academic_year(self, year_code: str, user_id: Optional[int] = None) -> Dict:
        """设置当前学年"""
        if not self.validate_year_code(year_code):
            return {
                'success': False,
                'error': f"无效的学年格式: {year_code}，应为 YYYY-YYYY 格式"
            }
        
        try:
            # 确保system_settings表存在
            self.db.execute(text("""
                CREATE TABLE IF NOT EXISTS system_settings (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    setting_key TEXT UNIQUE NOT NULL,
                    setting_value TEXT NOT NULL,
                    setting_type TEXT DEFAULT 'string',
                    category TEXT DEFAULT 'general',
                    description TEXT,
                    is_active INTEGER DEFAULT 1,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                    updated_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
            """))
            
            # 更新系统设置
            self.db.execute(text("""
                INSERT OR REPLACE INTO system_settings 
                (setting_key, setting_value, setting_type, category, description, updated_at) 
                VALUES (:setting_key, :setting_value, :setting_type, :category, :description, :updated_at)
            """), {
                'setting_key': 'current_academic_year',
                'setting_value': year_code,
                'setting_type': 'string',
                'category': 'academic',
                'description': '当前学年设置',
                'updated_at': datetime.now().isoformat()
            })
            
            self.db.commit()
            
            return {
                'success': True,
                'current_academic_year': year_code,
                'message': f'学年已更新为 {year_code}'
            }
            
        except Exception as e:
            self.db.rollback()
            return {
                'success': False,
                'error': f'设置学年失败: {str(e)}'
            }
    
    def generate_year_options(self, current_year: Optional[str] = None) -> List[Dict]:
        """生成学年选项"""
        if not current_year:
            current_year_info = self.get_current_academic_year()
            current_year = current_year_info['current_academic_year']
        
        try:
            base_year = int(current_year.split('-')[0])
        except:
            # 如果解析失败，使用当前年份
            now = datetime.now()
            base_year = now.year if now.month >= 9 else now.year - 1
        
        options = []
        
        for i in range(-2, 4):  # 前2年到后3年
            start_year = base_year + i
            year_code = f"{start_year}-{start_year + 1}"
            
            options.append({
                'value': year_code,
                'label': f'{year_code}学年',
                'is_current': year_code == current_year,
                'is_recommended': i == 0
            })
        
        return options
    
    def migrate_existing_data(self) -> Dict:
        """迁移现有数据的学年信息"""
        migration_result = {
            'success': False,
            'classes_updated': 0,
            'relations_updated': 0,
            'physical_tests_updated': 0,
            'errors': []
        }
        
        try:
            current_year_info = self.get_current_academic_year()
            if not current_year_info['success']:
                migration_result['errors'].append('无法获取当前学年')
                return migration_result
            
            current_year = current_year_info['current_academic_year']
            
            # 1. 更新班级表中的空学年
            try:
                result = self.db.execute(text("""
                    UPDATE classes 
                    SET academic_year = :year_code 
                    WHERE academic_year IS NULL OR academic_year = ''
                """), {'year_code': current_year})
                migration_result['classes_updated'] = result.rowcount
            except Exception as e:
                migration_result['errors'].append(f"班级表更新失败: {str(e)}")
            
            # 2. 更新学生-班级关联表中的空学年
            try:
                result = self.db.execute(text("""
                    UPDATE student_class_relations 
                    SET academic_year = :year_code 
                    WHERE academic_year IS NULL OR academic_year = ''
                """), {'year_code': current_year})
                migration_result['relations_updated'] = result.rowcount
            except Exception as e:
                migration_result['errors'].append(f"学生关联表更新失败: {str(e)}")
            
            # 3. 更新体测记录中的空学年（如果表存在）
            try:
                # 先检查表是否存在
                table_exists = self.db.execute(text("""
                    SELECT name FROM sqlite_master 
                    WHERE type='table' AND name='physical_test_records'
                """)).fetchone()
                
                if table_exists:
                    result = self.db.execute(text("""
                        UPDATE physical_test_records 
                        SET academic_year = :year_code 
                        WHERE academic_year IS NULL OR academic_year = ''
                    """), {'year_code': current_year})
                    migration_result['physical_tests_updated'] = result.rowcount
                else:
                    migration_result['errors'].append("体测记录表不存在，跳过更新")
            except Exception as e:
                migration_result['errors'].append(f"体测记录更新失败: {str(e)}")
            
            self.db.commit()
            migration_result['success'] = True
            
        except Exception as e:
            self.db.rollback()
            migration_result['errors'].append(f"迁移过程失败: {str(e)}")
        
        return migration_result
    
    def get_year_statistics(self) -> Dict:
        """获取学年数据统计"""
        try:
            stats = {
                'current_year': None,
                'tables_status': {},
                'data_consistency': {}
            }
            
            # 获取当前学年
            current_year_info = self.get_current_academic_year()
            stats['current_year'] = current_year_info
            
            # 检查各表的学年数据状态
            tables_to_check = [
                ('classes', 'academic_year'),
                ('student_class_relations', 'academic_year'),
                ('physical_test_records', 'academic_year')
            ]
            
            for table_name, year_column in tables_to_check:
                try:
                    # 检查表是否存在
                    table_exists = self.db.execute(text(f"""
                        SELECT name FROM sqlite_master 
                        WHERE type='table' AND name='{table_name}'
                    """)).fetchone()
                    
                    if table_exists:
                        # 统计数据
                        total_count = self.db.execute(text(f"SELECT COUNT(*) FROM {table_name}")).scalar()
                        empty_count = self.db.execute(text(f"""
                            SELECT COUNT(*) FROM {table_name} 
                            WHERE {year_column} IS NULL OR {year_column} = ''
                        """)).scalar()
                        
                        stats['tables_status'][table_name] = {
                            'exists': True,
                            'total_records': total_count,
                            'empty_year_records': empty_count,
                            'data_quality': 1.0 - (empty_count / max(total_count, 1))
                        }
                    else:
                        stats['tables_status'][table_name] = {
                            'exists': False,
                            'total_records': 0,
                            'empty_year_records': 0,
                            'data_quality': 1.0
                        }
                        
                except Exception as e:
                    stats['tables_status'][table_name] = {
                        'exists': False,
                        'error': str(e)
                    }
            
            return {'success': True, 'data': stats}
            
        except Exception as e:
            return {'success': False, 'error': str(e)}