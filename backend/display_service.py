# 显示服务 - 学生班级关联查询和显示格式化
# Display Service - Student-class association queries and display formatting

import logging
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass
from enum import Enum
from datetime import datetime

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DisplayStatus(Enum):
    """显示状态枚举"""
    ASSIGNED = "assigned"      # 已分配班级
    UNASSIGNED = "unassigned"  # 未分配班级
    ERROR = "error"           # 显示错误

@dataclass
class StudentDisplayInfo:
    """学生显示信息"""
    student_id: int
    student_number: str
    name: str
    gender: Optional[str]
    class_id: Optional[int]
    class_name: Optional[str]
    grade_name: Optional[str]
    grade_code: Optional[str]
    class_number: Optional[int]
    display_status: DisplayStatus
    formatted_class_info: str
    error_message: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典格式"""
        return {
            "student_id": self.student_id,
            "student_number": self.student_number,
            "name": self.name,
            "gender": self.gender,
            "class_id": self.class_id,
            "class_name": self.class_name,
            "grade_name": self.grade_name,
            "grade_code": self.grade_code,
            "class_number": self.class_number,
            "display_status": self.display_status.value,
            "formatted_class_info": self.formatted_class_info,
            "error_message": self.error_message
        }

@dataclass
class ClassDisplayInfo:
    """班级显示信息"""
    class_id: int
    class_name: str
    grade_code: str
    grade_name: str
    class_number: int
    school_level: str
    student_count: int
    formatted_display: str
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典格式"""
        return {
            "class_id": self.class_id,
            "class_name": self.class_name,
            "grade_code": self.grade_code,
            "grade_name": self.grade_name,
            "class_number": self.class_number,
            "school_level": self.school_level,
            "student_count": self.student_count,
            "formatted_display": self.formatted_display
        }

@dataclass
class DisplayQueryResult:
    """显示查询结果"""
    students: List[StudentDisplayInfo]
    classes: List[ClassDisplayInfo]
    total_students: int
    assigned_students: int
    unassigned_students: int
    total_classes: int
    success: bool
    errors: List[str]
    
    def get_summary(self) -> str:
        """获取显示结果摘要"""
        if self.success:
            return f"查询成功: {self.assigned_students}/{self.total_students} 学生已分配班级, {self.total_classes} 个班级"
        else:
            return f"查询失败: {len(self.errors)} 个错误"

class ClassDisplayFormatter:
    """班级信息显示格式化器"""
    
    def __init__(self):
        """初始化格式化器"""
        self.grade_name_map = {
            "11": "一年级", "12": "二年级", "13": "三年级", 
            "14": "四年级", "15": "五年级", "16": "六年级",
            "21": "七年级", "22": "八年级", "23": "九年级",
            "31": "高一", "32": "高二", "33": "高三"
        }
        
        self.school_level_map = {
            "11": "小学", "12": "小学", "13": "小学", 
            "14": "小学", "15": "小学", "16": "小学",
            "21": "初中", "22": "初中", "23": "初中",
            "31": "高中", "32": "高中", "33": "高中"
        }
        
        # 班级编码映射 (根据V1编码规则: 011=主校区1班, 012=主校区2班等)
        self.class_code_map = {
            "011": "主校区1班", "012": "主校区2班", "013": "主校区3班",
            "014": "主校区4班", "015": "主校区5班", "016": "主校区6班",
            "021": "分校区1班", "022": "分校区2班", "023": "分校区3班",
            "024": "分校区4班", "025": "分校区5班", "026": "分校区6班"
        }
    
    def parse_class_code(self, class_code: str) -> Tuple[str, str, str]:
        """解析班级编码
        
        Args:
            class_code: 班级编码 (如 "11011")
            
        Returns:
            Tuple[str, str, str]: (年级代码, 班级编码, 完整班级名称)
        """
        if len(class_code) != 5:
            return class_code, "000", "未知班级"
        
        grade_code = class_code[:2]  # 前两位是年级代码
        class_part = class_code[2:]  # 后三位是班级编码
        
        # 获取年级名称
        grade_name = self.grade_name_map.get(grade_code, f"年级{grade_code}")
        
        # 获取班级名称
        class_name = self.class_code_map.get(class_part, f"班级{class_part}")
        
        # 组合完整班级名称
        full_class_name = f"{grade_name}{class_name}"
        
        return grade_code, class_part, full_class_name
    
    def format_grade_display(self, grade_code: str) -> str:
        """格式化年级显示
        
        Args:
            grade_code: 年级代码
            
        Returns:
            str: 格式化的年级名称
        """
        return self.grade_name_map.get(grade_code, f"年级{grade_code}")
    
    def format_class_display(self, class_code: str) -> str:
        """格式化班级显示
        
        Args:
            class_code: 完整班级编码 (如 "11011")
            
        Returns:
            str: 格式化的班级显示信息
        """
        grade_code, class_part, full_class_name = self.parse_class_code(class_code)
        return full_class_name
    
    def format_student_class_info(self, student_number: str, class_code: Optional[str] = None) -> Dict[str, str]:
        """格式化学生班级信息
        
        Args:
            student_number: 学籍号
            class_code: 班级编码（可选，如果不提供则从学籍号推断）
            
        Returns:
            Dict[str, str]: 包含格式化班级信息的字典
        """
        if not class_code and len(student_number) >= 5:
            # 从学籍号前5位提取班级编码
            class_code = student_number[:5]
        
        if not class_code:
            return {
                "grade_code": "未知",
                "grade_name": "未分配",
                "class_code": "未知",
                "class_name": "未分配",
                "full_display": "未分配",
                "status": "unassigned"
            }
        
        grade_code, class_part, full_class_name = self.parse_class_code(class_code)
        grade_name = self.format_grade_display(grade_code)
        class_name = self.class_code_map.get(class_part, f"班级{class_part}")
        
        return {
            "grade_code": grade_code,
            "grade_name": grade_name,
            "class_code": class_part,
            "class_name": class_name,
            "full_display": full_class_name,
            "status": "assigned"
        }
    
    def validate_class_code(self, class_code: str) -> bool:
        """验证班级编码格式
        
        Args:
            class_code: 班级编码
            
        Returns:
            bool: 是否为有效的班级编码
        """
        if len(class_code) != 5:
            return False
        
        grade_part = class_code[:2]
        class_part = class_code[2:]
        
        # 检查年级代码是否有效
        if grade_part not in self.grade_name_map:
            return False
        
        # 检查班级编码是否为数字
        if not class_part.isdigit():
            return False
        
        return True
    
    def get_school_level(self, grade_code: str) -> str:
        """获取学段信息
        
        Args:
            grade_code: 年级代码
            
        Returns:
            str: 学段名称
        """
        return self.school_level_map.get(grade_code, "未知学段")

class DisplayService:
    """显示服务 - 处理学生班级关联查询和显示格式化"""
    
    def __init__(self, database_manager):
        """初始化显示服务
        
        Args:
            database_manager: 数据库管理器实例
        """
        self.db_manager = database_manager
        self.formatter = ClassDisplayFormatter()  # 添加格式化器
    
    def query_students_with_class_info(self, filters: Optional[Dict[str, Any]] = None) -> DisplayQueryResult:
        """查询学生及其班级信息
        
        Args:
            filters: 查询过滤条件，可包含 grade_code, class_id, student_number 等
            
        Returns:
            DisplayQueryResult: 查询结果
        """
        try:
            # 模拟数据库查询（实际实现需要真实的数据库操作）
            students_data = self._mock_query_students(filters)
            classes_data = self._mock_query_classes(filters)
            
            # 处理学生显示信息
            students = []
            assigned_count = 0
            unassigned_count = 0
            
            for student_data in students_data:
                display_info = self._format_student_display_info(student_data, classes_data)
                students.append(display_info)
                
                if display_info.display_status == DisplayStatus.ASSIGNED:
                    assigned_count += 1
                elif display_info.display_status == DisplayStatus.UNASSIGNED:
                    unassigned_count += 1
            
            # 处理班级显示信息
            classes = []
            for class_data in classes_data:
                display_info = self._format_class_display_info(class_data, students_data)
                classes.append(display_info)
            
            return DisplayQueryResult(
                students=students,
                classes=classes,
                total_students=len(students),
                assigned_students=assigned_count,
                unassigned_students=unassigned_count,
                total_classes=len(classes),
                success=True,
                errors=[]
            )
            
        except Exception as e:
            logger.error(f"查询学生班级信息失败: {e}")
            return DisplayQueryResult(
                students=[],
                classes=[],
                total_students=0,
                assigned_students=0,
                unassigned_students=0,
                total_classes=0,
                success=False,
                errors=[f"查询失败: {e}"]
            )
    
    def _mock_query_students(self, filters: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """模拟学生数据查询"""
        # 模拟学生数据 - 使用正确的V1编码规则
        mock_students = [
            {
                "id": 1,
                "student_number": "1101101",  # 一年级主校区1班第1号学生
                "name": "张三",
                "gender": "男",
                "class_id": 1,
                "created_at": datetime.now()
            },
            {
                "id": 2,
                "student_number": "1101102",  # 一年级主校区1班第2号学生
                "name": "李四",
                "gender": "女",
                "class_id": 1,
                "created_at": datetime.now()
            },
            {
                "id": 3,
                "student_number": "2201101",  # 八年级主校区1班第1号学生
                "name": "王五",
                "gender": "男",
                "class_id": 2,
                "created_at": datetime.now()
            },
            {
                "id": 4,
                "student_number": "9999999",  # 无效学籍号
                "name": "未分配学生",
                "gender": "女",
                "class_id": None,  # 未分配班级
                "created_at": datetime.now()
            }
        ]
        
        # 应用过滤条件
        if filters:
            filtered_students = []
            for student in mock_students:
                match = True
                
                if 'grade_code' in filters:
                    # 从学籍号提取年级代码进行过滤
                    if len(student['student_number']) >= 2:
                        student_grade = student['student_number'][:2]
                        if student_grade != filters['grade_code']:
                            match = False
                
                if 'class_id' in filters and student['class_id'] != filters['class_id']:
                    match = False
                
                if 'student_number' in filters and student['student_number'] != filters['student_number']:
                    match = False
                
                if match:
                    filtered_students.append(student)
            
            return filtered_students
        
        return mock_students
    
    def _mock_query_classes(self, filters: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """模拟班级数据查询"""
        # 模拟班级数据 - 使用正确的V1编码规则
        mock_classes = [
            {
                "id": 1,
                "class_name": "一年级主校区1班",
                "class_code": "11011",  # 完整班级编码
                "grade_code": "11",
                "grade_name": "一年级",
                "class_number": 1,
                "school_level": "小学",
                "academic_year": 2024,
                "created_at": datetime.now()
            },
            {
                "id": 2,
                "class_name": "八年级主校区1班",
                "class_code": "22011",  # 完整班级编码
                "grade_code": "22",
                "grade_name": "八年级",
                "class_number": 1,
                "school_level": "初中",
                "academic_year": 2024,
                "created_at": datetime.now()
            }
        ]
        
        # 应用过滤条件
        if filters:
            filtered_classes = []
            for class_data in mock_classes:
                match = True
                
                if 'grade_code' in filters and class_data['grade_code'] != filters['grade_code']:
                    match = False
                
                if 'class_id' in filters and class_data['id'] != filters['class_id']:
                    match = False
                
                if match:
                    filtered_classes.append(class_data)
            
            return filtered_classes
        
        return mock_classes
    
    def _format_student_display_info(self, student_data: Dict[str, Any], 
                                   classes_data: List[Dict[str, Any]]) -> StudentDisplayInfo:
        """格式化学生显示信息
        
        Args:
            student_data: 学生数据
            classes_data: 班级数据列表
            
        Returns:
            StudentDisplayInfo: 格式化的学生显示信息
        """
        # 查找学生对应的班级信息
        class_info = None
        if student_data.get('class_id'):
            for class_data in classes_data:
                if class_data['id'] == student_data['class_id']:
                    class_info = class_data
                    break
        
        # 如果没有找到班级信息，尝试从学籍号推断
        if not class_info and student_data.get('student_number'):
            class_format_info = self.formatter.format_student_class_info(student_data['student_number'])
            
            if class_format_info['status'] == 'assigned':
                # 使用推断的班级信息
                display_status = DisplayStatus.ASSIGNED
                formatted_class_info = class_format_info['full_display']
                class_name = class_format_info['full_display']
                grade_name = class_format_info['grade_name']
                grade_code = class_format_info['grade_code']
                class_number = int(class_format_info['class_code'][-1]) if class_format_info['class_code'].isdigit() else 0
                class_id = student_data.get('class_id')
                error_message = "从学籍号推断班级信息"
            else:
                # 无法推断班级信息
                display_status = DisplayStatus.UNASSIGNED
                formatted_class_info = "未分配"
                class_name = None
                grade_name = None
                grade_code = None
                class_number = None
                class_id = student_data.get('class_id')
                error_message = "无法从学籍号推断班级信息"
        elif class_info:
            # 使用数据库中的班级信息
            display_status = DisplayStatus.ASSIGNED
            
            # 如果班级有class_code字段，使用格式化器处理
            if 'class_code' in class_info and class_info['class_code']:
                class_format_info = self.formatter.format_student_class_info(
                    student_data['student_number'], 
                    class_info['class_code']
                )
                formatted_class_info = class_format_info['full_display']
                grade_name = class_format_info['grade_name']
                grade_code = class_format_info['grade_code']
            else:
                # 使用原有的班级信息
                formatted_class_info = f"{class_info['grade_name']}{class_info['class_number']}班"
                grade_name = class_info['grade_name']
                grade_code = class_info['grade_code']
            
            class_name = class_info['class_name']
            class_number = class_info['class_number']
            class_id = class_info['id']
            error_message = None
        else:
            # 完全未分配
            display_status = DisplayStatus.UNASSIGNED
            formatted_class_info = "未分配"
            class_name = None
            grade_name = None
            grade_code = None
            class_number = None
            class_id = student_data.get('class_id')
            error_message = "学生未分配到任何班级" if student_data.get('class_id') is None else "找不到对应的班级信息"
        
        return StudentDisplayInfo(
            student_id=student_data['id'],
            student_number=student_data['student_number'],
            name=student_data['name'],
            gender=student_data.get('gender'),
            class_id=class_id,
            class_name=class_name,
            grade_name=grade_name,
            grade_code=grade_code,
            class_number=class_number,
            display_status=display_status,
            formatted_class_info=formatted_class_info,
            error_message=error_message
        )
    
    def _format_class_display_info(self, class_data: Dict[str, Any], 
                                 students_data: List[Dict[str, Any]]) -> ClassDisplayInfo:
        """格式化班级显示信息
        
        Args:
            class_data: 班级数据
            students_data: 学生数据列表
            
        Returns:
            ClassDisplayInfo: 格式化的班级显示信息
        """
        # 统计班级学生数量
        student_count = sum(1 for student in students_data 
                          if student.get('class_id') == class_data['id'])
        
        # 使用格式化器处理班级显示
        if 'class_code' in class_data and class_data['class_code']:
            # 使用班级编码格式化
            formatted_display_name = self.formatter.format_class_display(class_data['class_code'])
            formatted_display = f"{formatted_display_name} ({student_count}人)"
            
            # 解析班级编码获取详细信息
            grade_code, class_part, full_class_name = self.formatter.parse_class_code(class_data['class_code'])
            grade_name = self.formatter.format_grade_display(grade_code)
        else:
            # 使用原有的班级信息
            formatted_display = f"{class_data['grade_name']}{class_data['class_number']}班 ({student_count}人)"
            grade_name = class_data['grade_name']
            grade_code = class_data['grade_code']
        
        return ClassDisplayInfo(
            class_id=class_data['id'],
            class_name=class_data['class_name'],
            grade_code=grade_code,
            grade_name=grade_name,
            class_number=class_data['class_number'],
            school_level=class_data.get('school_level', self.formatter.get_school_level(grade_code)),
            student_count=student_count,
            formatted_display=formatted_display
        )
    
    def format_class_info_display(self, class_code: str) -> str:
        """格式化班级信息显示
        
        Args:
            class_code: 完整班级编码 (如 "11011")
            
        Returns:
            str: 格式化的班级显示信息
        """
        return self.formatter.format_class_display(class_code)
    
    def format_class_info_display_legacy(self, grade_code: str, class_number: int, 
                                       grade_name: Optional[str] = None) -> str:
        """格式化班级信息显示（兼容旧版本）
        
        Args:
            grade_code: 年级代码
            class_number: 班级号
            grade_name: 年级名称（可选）
            
        Returns:
            str: 格式化的班级显示信息
        """
        if grade_name:
            return f"{grade_name}{class_number}班"
        else:
            grade_name = self.formatter.format_grade_display(grade_code)
            return f"{grade_name}{class_number}班"
    
    def get_unassigned_students(self) -> List[StudentDisplayInfo]:
        """获取未分配班级的学生
        
        Returns:
            List[StudentDisplayInfo]: 未分配班级的学生列表
        """
        result = self.query_students_with_class_info()
        return [student for student in result.students 
                if student.display_status == DisplayStatus.UNASSIGNED]
    
    def get_class_student_list(self, class_id: int) -> List[StudentDisplayInfo]:
        """获取指定班级的学生列表
        
        Args:
            class_id: 班级ID
            
        Returns:
            List[StudentDisplayInfo]: 班级学生列表
        """
        filters = {"class_id": class_id}
        result = self.query_students_with_class_info(filters)
        return result.students
    
    def get_grade_statistics(self) -> Dict[str, Any]:
        """获取年级统计信息
        
        Returns:
            Dict: 年级统计信息
        """
        result = self.query_students_with_class_info()
        
        grade_stats = {}
        for student in result.students:
            if student.grade_code:
                grade_key = student.grade_code
                if grade_key not in grade_stats:
                    grade_stats[grade_key] = {
                        "grade_code": grade_key,
                        "grade_name": student.grade_name,
                        "total_students": 0,
                        "assigned_students": 0,
                        "classes": set()
                    }
                
                grade_stats[grade_key]["total_students"] += 1
                if student.display_status == DisplayStatus.ASSIGNED:
                    grade_stats[grade_key]["assigned_students"] += 1
                    if student.class_id:
                        grade_stats[grade_key]["classes"].add(student.class_id)
        
        # 转换集合为数量
        for grade_key in grade_stats:
            grade_stats[grade_key]["class_count"] = len(grade_stats[grade_key]["classes"])
            del grade_stats[grade_key]["classes"]
        
        return {
            "grade_statistics": list(grade_stats.values()),
            "total_grades": len(grade_stats),
            "overall_assigned": result.assigned_students,
            "overall_unassigned": result.unassigned_students,
            "overall_total": result.total_students
        }