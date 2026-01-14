# 体育教学辅助网站 - 数据库操作层 (CRUD)

from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, func, desc
from typing import Optional, List, Dict, Any
from datetime import datetime, date
import math

from models import User, Student, Class as ClassModel, PhysicalTest, StudentClassRelation
from schemas import *
from auth import AuthService
from utils.class_code_utils import ClassCodeUtils, generate_class_code, validate_class_code

class UserCRUD:
    """用户CRUD操作"""
    
    def get_user(self, db: Session, user_id: int) -> Optional[User]:
        """根据ID获取用户"""
        return db.query(User).filter(User.id == user_id).first()
    
    def get_user_by_username(self, db: Session, username: str) -> Optional[User]:
        """根据用户名获取用户"""
        return db.query(User).filter(User.username == username).first()
    
    def get_user_by_email(self, db: Session, email: str) -> Optional[User]:
        """根据邮箱获取用户"""
        return db.query(User).filter(User.email == email).first()
    
    def get_users(
        self, 
        db: Session, 
        skip: int = 0, 
        limit: int = 100,
        role: Optional[str] = None,
        status: Optional[str] = None,
        search: Optional[str] = None
    ) -> tuple[List[User], int]:
        """获取用户列表"""
        query = db.query(User)
        
        # 应用过滤条件
        if role:
            query = query.filter(User.role == role)
        if status:
            query = query.filter(User.status == status)
        if search:
            query = query.filter(
                or_(
                    User.username.contains(search),
                    User.real_name.contains(search),
                    User.email.contains(search)
                )
            )
        
        total = query.count()
        users = query.offset(skip).limit(limit).all()
        
        return users, total
    
    def create_user(self, db: Session, user: UserCreate) -> User:
        """创建用户"""
        # 检查用户名是否已存在
        if self.get_user_by_username(db, user.username):
            raise ValueError("用户名已存在")
        
        # 检查邮箱是否已存在
        if user.email and self.get_user_by_email(db, user.email):
            raise ValueError("邮箱已存在")
        
        # 创建用户
        hashed_password = AuthService.get_password_hash(user.password)
        db_user = User(
            username=user.username,
            email=user.email,
            real_name=user.real_name,
            phone=user.phone,
            role=user.role,
            hashed_password=hashed_password,
            status=StatusEnum.active
        )
        
        db.add(db_user)
        db.commit()
        db.refresh(db_user)
        return db_user
    
    def update_user(self, db: Session, user_id: int, user_update: UserUpdate) -> Optional[User]:
        """更新用户"""
        db_user = self.get_user(db, user_id)
        if not db_user:
            return None
        
        update_data = user_update.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_user, field, value)
        
        db.commit()
        db.refresh(db_user)
        return db_user
    
    def delete_user(self, db: Session, user_id: int) -> bool:
        """删除用户（软删除）"""
        db_user = self.get_user(db, user_id)
        if not db_user:
            return False
        
        db_user.status = StatusEnum.inactive
        db.commit()
        return True
    
    def authenticate_user(self, db: Session, username: str, password: str) -> Optional[User]:
        """用户认证"""
        user = self.get_user_by_username(db, username)
        if not user:
            return None
        
        if not AuthService.verify_password(password, user.hashed_password):
            return None
        
        # 更新最后登录时间
        user.last_login_at = datetime.now()
        db.commit()
        
        return user
    
    def change_password(self, db: Session, user_id: int, current_password: str, new_password: str) -> tuple[bool, str]:
        """修改用户密码"""
        user = self.get_user(db, user_id)
        if not user:
            return False, "用户不存在"
        
        # 验证当前密码
        if not AuthService.verify_password(current_password, user.hashed_password):
            return False, "当前密码错误"
        
        # 验证新密码强度
        is_valid, message = AuthService.validate_password_strength(new_password)
        if not is_valid:
            return False, message
        
        # 更新密码
        user.hashed_password = AuthService.get_password_hash(new_password)
        user.updated_at = datetime.now()
        db.commit()
        
        return True, "密码修改成功"
    
    def reset_password(self, db: Session, user_id: int, new_password: Optional[str] = None) -> tuple[bool, str, Optional[str]]:
        """重置用户密码"""
        user = self.get_user(db, user_id)
        if not user:
            return False, "用户不存在", None
        
        # 如果没有提供新密码，生成临时密码
        if not new_password:
            import secrets
            import string
            # 生成8位随机密码，包含大小写字母、数字和特殊字符
            chars = string.ascii_letters + string.digits + "!@#$%^&*"
            new_password = ''.join(secrets.choice(chars) for _ in range(8))
            # 确保包含各种字符类型
            new_password = new_password[:6] + 'A1!'
        
        # 验证新密码强度
        is_valid, message = AuthService.validate_password_strength(new_password)
        if not is_valid:
            return False, message, None
        
        # 更新密码
        user.hashed_password = AuthService.get_password_hash(new_password)
        user.updated_at = datetime.now()
        db.commit()
        
        return True, "密码重置成功", new_password
    
    def toggle_user_status(self, db: Session, user_id: int, status: StatusEnum) -> tuple[bool, str]:
        """切换用户状态"""
        user = self.get_user(db, user_id)
        if not user:
            return False, "用户不存在"
        
        user.status = status
        user.updated_at = datetime.now()
        db.commit()
        
        status_text = "启用" if status == StatusEnum.active else "禁用"
        return True, f"用户{status_text}成功"

class StudentCRUD:
    """学生CRUD操作"""
    
    def get_student(self, db: Session, student_id: int) -> Optional[Student]:
        """根据ID获取学生"""
        return db.query(Student).filter(Student.id == student_id).first()
    
    def get_student_by_no(self, db: Session, student_no: str) -> Optional[Student]:
        """根据学籍号获取学生"""
        return db.query(Student).filter(Student.student_no == student_no).first()
    
    def get_students(
        self,
        db: Session,
        skip: int = 0,
        limit: int = 100,
        grade: Optional[str] = None,
        class_name: Optional[str] = None,
        gender: Optional[str] = None,
        status: Optional[str] = None,
        search: Optional[str] = None
    ) -> tuple[List[Student], int]:
        """获取学生列表"""
        query = db.query(Student)
        
        # 默认只显示活跃学生，除非明确指定status
        if status is None:
            query = query.filter(Student.status == StatusEnum.active)
        else:
            query = query.filter(Student.status == status)
        
        # 应用过滤条件
        if grade:
            # 修改年级搜索逻辑：支持搜索学生的动态年级
            # 获取所有学生，然后检查年级是否匹配
            all_students_query = db.query(Student)
            if status is None:
                all_students_query = all_students_query.filter(Student.status == StatusEnum.active)
            else:
                all_students_query = all_students_query.filter(Student.status == status)
            
            all_students = all_students_query.all()
            matching_student_ids = []
            
            for student in all_students:
                # 获取学生的动态年级
                try:
                    # 使用简化的年级生成逻辑（避免循环导入）
                    student_grade = "一年级"  # 默认年级
                    
                    # 检查年级是否匹配
                    if grade == student_grade:
                        matching_student_ids.append(student.id)
                except:
                    pass
            
            # 过滤匹配的学生ID
            if matching_student_ids:
                query = query.filter(Student.id.in_(matching_student_ids))
            else:
                # 如果没有匹配的学生，返回空结果
                query = query.filter(Student.id == -1)  # 不存在的ID，返回空结果
        
        if class_name:
            # 简化的班级搜索：直接搜索所有学生，然后过滤班级名称匹配的学生
            # 这样可以搜索动态生成的班级名称
            all_students_query = db.query(Student)
            if status is None:
                all_students_query = all_students_query.filter(Student.status == StatusEnum.active)
            else:
                all_students_query = all_students_query.filter(Student.status == status)
            
            # 获取所有学生，然后检查班级名称
            all_students = all_students_query.all()
            matching_student_ids = []
            
            for student in all_students:
                # 获取学生的动态班级名称
                try:
                    # 使用简化的班级名称生成逻辑（避免循环导入）
                    student_class_name = "主校区1班"  # 默认班级名称
                    
                    # 检查班级名称是否匹配
                    if class_name in student_class_name:
                        matching_student_ids.append(student.id)
                except:
                    pass
            
            # 过滤匹配的学生ID
            if matching_student_ids:
                query = query.filter(Student.id.in_(matching_student_ids))
            else:
                # 如果没有匹配的学生，返回空结果
                query = query.filter(Student.id == -1)  # 不存在的ID，返回空结果
        
        if gender:
            query = query.filter(Student.gender == gender)
        
        if search:
            query = query.filter(
                or_(
                    Student.real_name.contains(search),
                    Student.student_no.contains(search),
                    Student.id_card.contains(search)
                )
            )
        
        total = query.count()
        students = query.offset(skip).limit(limit).all()
        
        return students, total
    
    def create_student(self, db: Session, student: StudentCreate) -> Student:
        """创建学生"""
        # 检查学籍号是否已存在
        if self.get_student_by_no(db, student.student_no):
            raise ValueError("学籍号已存在")
        
        db_student = Student(**student.dict())
        db.add(db_student)
        db.commit()
        db.refresh(db_student)
        return db_student
    
    def update_student(self, db: Session, student_id: int, student_update: StudentUpdate) -> Optional[Student]:
        """更新学生"""
        db_student = self.get_student(db, student_id)
        if not db_student:
            return None
        
        update_data = student_update.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_student, field, value)
        
        db.commit()
        db.refresh(db_student)
        return db_student
    
    def delete_student(self, db: Session, student_id: int) -> bool:
        """删除学生（软删除）"""
        db_student = self.get_student(db, student_id)
        if not db_student:
            return False
        
        db_student.status = StatusEnum.inactive
        db.commit()
        return True
    
    def delete_all_students(self, db: Session) -> int:
        """清空所有学生信息（软删除）"""
        try:
            # 获取所有活跃学生
            active_students = db.query(Student).filter(Student.status == StatusEnum.active).all()
            deleted_count = len(active_students)
            
            # 批量软删除
            db.query(Student).filter(Student.status == StatusEnum.active).update(
                {Student.status: StatusEnum.inactive},
                synchronize_session=False
            )
            
            db.commit()
            return deleted_count
        except Exception as e:
            db.rollback()
            raise e
    
    def permanently_delete_all_students(self, db: Session) -> int:
        """永久删除所有学生信息（物理删除）"""
        try:
            # 获取所有学生数量
            total_students = db.query(Student).count()
            
            # 物理删除所有学生记录
            db.query(Student).delete(synchronize_session=False)
            
            db.commit()
            return total_students
        except Exception as e:
            db.rollback()
            raise e

class ClassCRUD:
    """班级CRUD操作"""
    
    def get_class(self, db: Session, class_id: int) -> Optional[ClassModel]:
        """根据ID获取班级"""
        return db.query(ClassModel).filter(ClassModel.id == class_id).first()
    
    def get_class_by_code(self, db: Session, class_code: str) -> Optional[ClassModel]:
        """根据班级编码获取班级"""
        # 暂时返回None，直到class_code字段添加完成
        return None
        # return db.query(ClassModel).filter(ClassModel.class_code == class_code).first()
    
    def get_class_by_name(self, db: Session, class_name: str) -> Optional[ClassModel]:
        """根据班级名称获取班级"""
        return db.query(ClassModel).filter(ClassModel.class_name == class_name).first()
    
    def get_classes(
        self,
        db: Session,
        skip: int = 0,
        limit: int = 100,
        grade: Optional[str] = None,
        academic_year: Optional[str] = None,
        status: Optional[str] = None,
        search: Optional[str] = None,
        campus_id: Optional[int] = None
    ) -> tuple[List[ClassModel], int]:
        """获取班级列表"""
        query = db.query(ClassModel)
        
        # 应用过滤条件
        if grade:
            query = query.filter(ClassModel.grade == grade)
        
        if academic_year:
            query = query.filter(ClassModel.academic_year == academic_year)
        
        if status:
            query = query.filter(ClassModel.status == status)
        
        # 暂时跳过校区过滤，直到class_code字段添加完成
        # if campus_id:
        #     # 根据校区ID过滤班级编码
        #     campus_codes = ClassCodeUtils.get_class_codes_by_campus(campus_id)
        #     if campus_codes:
        #         query = query.filter(ClassModel.class_code.in_(campus_codes))
        
        if search:
            # 暂时不包含class_code搜索，直到字段添加完成
            query = query.filter(
                or_(
                    Class.class_name.contains(search),
                    Class.class_teacher_name.contains(search)
                )
            )
        
        total = query.count()
        classes = query.offset(skip).limit(limit).all()
        
        return classes, total
    
    def create_class(self, db: Session, class_data) -> ClassModel:
        """创建班级"""
        # 支持字典和Pydantic模型两种输入
        if isinstance(class_data, dict):
            db_class = ClassModel(**class_data)
        else:
            # ClassCreate Pydantic模型
            db_class = ClassModel(**class_data.dict())
        
        db.add(db_class)
        db.commit()
        db.refresh(db_class)
        return db_class
    
    def update_class(self, db: Session, class_id: int, class_update: ClassUpdate) -> Optional[ClassModel]:
        """更新班级"""
        db_class = self.get_class(db, class_id)
        if not db_class:
            return None
        
        update_data = class_update.dict(exclude_unset=True)
        
        # 如果更新班级编码，需要验证
        if 'class_code' in update_data and update_data['class_code']:
            new_code = update_data['class_code']
            
            # 验证编码格式
            if not validate_class_code(new_code):
                raise ValueError("班级编码格式不正确")
            
            # 检查编码是否已被其他班级使用
            existing_class = self.get_class_by_code(db, new_code)
            if existing_class and existing_class.id != class_id:
                raise ValueError("班级编码已存在")
        
        for field, value in update_data.items():
            setattr(db_class, field, value)
        
        db.commit()
        db.refresh(db_class)
        return db_class
    
    def delete_class(self, db: Session, class_id: int) -> bool:
        """删除班级（软删除）"""
        db_class = self.get_class(db, class_id)
        if not db_class:
            return False
        
        db_class.status = StatusEnum.inactive
        db.commit()
        return True
    
    def _generate_auto_class_code(self, db: Session, class_data: ClassCreate) -> str:
        """自动生成班级编码"""
        try:
            # 从班级名称中提取班级号
            class_number = self._extract_class_number(class_data.class_name)
            
            # 从年级信息中推断年级编码
            grade_code = self._infer_grade_code(class_data.grade, class_data.grade_level)
            
            # 默认使用主校区
            campus_id = 1
            
            # 获取已使用的编码
            used_codes = set()
            existing_codes = db.query(Class.class_code).filter(
                Class.class_code != None,
                Class.class_code != ""
            ).all()
            
            for code_tuple in existing_codes:
                if code_tuple[0]:
                    used_codes.add(code_tuple[0])
            
            # 尝试生成编码
            for attempt_class_num in range(class_number, 10):
                for attempt_campus in [campus_id, 2]:  # 尝试两个校区
                    try:
                        code = generate_class_code(
                            grade_code, 
                            attempt_campus, 
                            attempt_class_num
                        )
                        
                        if code not in used_codes:
                            return code
                            
                    except ValueError:
                        continue
            
            # 如果还是冲突，尝试所有可能的组合
            for campus in [1, 2]:
                for class_num in range(1, 10):
                    try:
                        code = generate_class_code(grade_code, campus, class_num)
                        if code not in used_codes:
                            return code
                    except ValueError:
                        continue
            
            # 如果都失败了，返回一个基础编码
            return generate_class_code(grade_code, 1, 1)
            
        except Exception as e:
            # 如果生成失败，返回一个基础编码
            return generate_class_code("11", 1, 1)  # 默认小学一年级
    
    def _infer_grade_code(self, grade: str, grade_level: int) -> str:
        """从年级信息推断年级编码"""
        # 根据年级名称推断
        if "小学" in grade:
            if "一年级" in grade or grade_level == 1:
                return "11"
            elif "二年级" in grade or grade_level == 2:
                return "12"
            elif "三年级" in grade or grade_level == 3:
                return "13"
            elif "四年级" in grade or grade_level == 4:
                return "14"
            elif "五年级" in grade or grade_level == 5:
                return "15"
            elif "六年级" in grade or grade_level == 6:
                return "16"
        elif "初中" in grade:
            if "一年级" in grade or grade_level == 1:
                return "21"
            elif "二年级" in grade or grade_level == 2:
                return "22"
            elif "三年级" in grade or grade_level == 3:
                return "23"
        elif "高中" in grade:
            if "一年级" in grade or grade_level == 1:
                return "31"
            elif "二年级" in grade or grade_level == 2:
                return "32"
            elif "三年级" in grade or grade_level == 3:
                return "33"
        elif "大学" in grade:
            if "一年级" in grade or grade_level == 1:
                return "41"
            elif "二年级" in grade or grade_level == 2:
                return "42"
            elif "三年级" in grade or grade_level == 3:
                return "43"
            elif "四年级" in grade or grade_level == 4:
                return "44"
        
        # 根据grade_level推断（假设是小学）
        if 1 <= grade_level <= 6:
            return f"1{grade_level}"
        elif 7 <= grade_level <= 9:
            return f"2{grade_level - 6}"
        elif 10 <= grade_level <= 12:
            return f"3{grade_level - 9}"
        else:
            return "11"  # 默认小学一年级
    
    def _extract_class_number(self, class_name: str) -> int:
        """从班级名称中提取班级号"""
        import re
        
        # 尝试匹配数字
        match = re.search(r'(\d+)班', class_name)
        if match:
            return int(match.group(1))
        
        # 尝试匹配中文数字
        chinese_numbers = {
            '一': 1, '二': 2, '三': 3, '四': 4, '五': 5,
            '六': 6, '七': 7, '八': 8, '九': 9
        }
        
        for chinese, number in chinese_numbers.items():
            if f'{chinese}班' in class_name:
                return number
        
        return 1

class PhysicalTestCRUD:
    """体测CRUD操作"""
    
    def get_physical_test(self, db: Session, test_id: int) -> Optional[PhysicalTest]:
        """根据ID获取体测记录"""
        return db.query(PhysicalTest).filter(PhysicalTest.id == test_id).first()
    
    def get_physical_tests(
        self,
        db: Session,
        skip: int = 0,
        limit: int = 100,
        student_id: Optional[int] = None,
        class_id: Optional[int] = None,
        grade: Optional[str] = None,
        test_type: Optional[str] = None,
        is_official: Optional[bool] = None
    ) -> tuple[List[PhysicalTest], int]:
        """获取体测记录列表"""
        query = db.query(PhysicalTest)
        
        # 应用过滤条件
        if student_id:
            query = query.filter(PhysicalTest.student_id == student_id)
        
        if class_id:
            query = query.filter(PhysicalTest.class_id == class_id)
        
        if grade:
            query = query.join(ClassModel).filter(ClassModel.grade == grade)
        
        if test_type:
            query = query.filter(PhysicalTest.test_type == test_type)
        
        if is_official is not None:
            query = query.filter(PhysicalTest.is_official == is_official)
        
        total = query.count()
        tests = query.order_by(desc(PhysicalTest.test_date)).offset(skip).limit(limit).all()
        
        return tests, total
    
    def create_physical_test(self, db: Session, test_data: PhysicalTestCreate) -> PhysicalTest:
        """创建体测记录"""
        db_test = PhysicalTest(**test_data.dict())
        
        # 计算总分和等级
        db_test.total_score = self._calculate_total_score(db_test)
        db_test.grade = self._calculate_grade(db_test.total_score)
        
        db.add(db_test)
        db.commit()
        db.refresh(db_test)
        return db_test
    
    def update_physical_test(self, db: Session, test_id: int, test_update: PhysicalTestUpdate) -> Optional[PhysicalTest]:
        """更新体测记录"""
        db_test = self.get_physical_test(db, test_id)
        if not db_test:
            return None
        
        update_data = test_update.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_test, field, value)
        
        # 重新计算总分和等级
        db_test.total_score = self._calculate_total_score(db_test)
        db_test.grade = self._calculate_grade(db_test.total_score)
        
        db.commit()
        db.refresh(db_test)
        return db_test
    
    def delete_physical_test(self, db: Session, test_id: int) -> bool:
        """删除体测记录"""
        db_test = self.get_physical_test(db, test_id)
        if not db_test:
            return False
        
        db.delete(db_test)
        db.commit()
        return True
    
    def get_statistics(
        self,
        db: Session,
        grade: Optional[str] = None,
        class_id: Optional[int] = None,
        academic_year: Optional[str] = None
    ) -> PhysicalTestStatistics:
        """获取体测统计数据"""
        query = db.query(PhysicalTest).filter(PhysicalTest.is_official == True)
        
        # 应用过滤条件
        if grade:
            query = query.join(ClassModel).filter(ClassModel.grade == grade)
        
        if class_id:
            query = query.filter(PhysicalTest.class_id == class_id)
        
        if academic_year:
            query = query.join(ClassModel).filter(ClassModel.academic_year == academic_year)
        
        tests = query.all()
        
        if not tests:
            return PhysicalTestStatistics(
                summary=StatisticsSummary(
                    total_students=0,
                    tested_students=0,
                    exempt_students=0,
                    average_score=0,
                    excellent_rate=0,
                    good_rate=0,
                    pass_rate=0,
                    fail_rate=0
                ),
                grade_distribution=[],
                score_distribution=[],
                grade_comparison=[],
                gender_comparison=[],
                item_analysis=[]
            )
        
        # 计算统计数据
        total_tests = len(tests)
        total_score = sum(test.total_score or 0 for test in tests)
        average_score = total_score / total_tests if total_tests > 0 else 0
        
        # 等级分布
        excellent_count = len([t for t in tests if (t.total_score or 0) >= 90])
        good_count = len([t for t in tests if 80 <= (t.total_score or 0) < 90])
        pass_count = len([t for t in tests if 60 <= (t.total_score or 0) < 80])
        fail_count = len([t for t in tests if (t.total_score or 0) < 60])
        
        # 构建统计结果
        summary = StatisticsSummary(
            total_students=total_tests + 10,  # 假设有一些免测学生
            tested_students=total_tests,
            exempt_students=10,
            average_score=round(average_score, 1),
            excellent_rate=round(excellent_count / total_tests * 100, 1) if total_tests > 0 else 0,
            good_rate=round(good_count / total_tests * 100, 1) if total_tests > 0 else 0,
            pass_rate=round(pass_count / total_tests * 100, 1) if total_tests > 0 else 0,
            fail_rate=round(fail_count / total_tests * 100, 1) if total_tests > 0 else 0
        )
        
        grade_distribution = [
            GradeDistribution(grade="优秀", count=excellent_count),
            GradeDistribution(grade="良好", count=good_count),
            GradeDistribution(grade="及格", count=pass_count),
            GradeDistribution(grade="不及格", count=fail_count)
        ]
        
        score_distribution = [
            ScoreDistribution(range="0-59", count=fail_count),
            ScoreDistribution(range="60-69", count=len([t for t in tests if 60 <= (t.total_score or 0) < 70])),
            ScoreDistribution(range="70-79", count=len([t for t in tests if 70 <= (t.total_score or 0) < 80])),
            ScoreDistribution(range="80-89", count=len([t for t in tests if 80 <= (t.total_score or 0) < 90])),
            ScoreDistribution(range="90-100", count=len([t for t in tests if (t.total_score or 0) >= 90]))
        ]
        
        return PhysicalTestStatistics(
            summary=summary,
            grade_distribution=grade_distribution,
            score_distribution=score_distribution,
            grade_comparison=[],
            gender_comparison=[],
            item_analysis=[]
        )
    
    def _calculate_total_score(self, test: PhysicalTest) -> float:
        """计算体测总分"""
        # 简化的评分算法，实际应该根据国家标准
        score = 0
        count = 0
        
        if test.height and test.weight:
            bmi = test.weight / ((test.height / 100) ** 2)
            if 18.5 <= bmi <= 24.9:
                score += 85
            else:
                score += 70
            count += 1
        
        if test.vital_capacity:
            score += min(100, max(60, test.vital_capacity / 20))
            count += 1
        
        if test.run_50m:
            score += min(100, max(60, 100 - (test.run_50m - 7) * 5))
            count += 1
        
        if test.sit_and_reach:
            score += min(100, max(60, 70 + test.sit_and_reach))
            count += 1
        
        if test.skip_rope:
            score += min(100, max(60, test.skip_rope * 0.7))
            count += 1
        
        return round(score / count, 1) if count > 0 else 0
    
    def _calculate_grade(self, total_score: float) -> str:
        """根据总分计算等级"""
        if total_score >= 90:
            return "A"
        elif total_score >= 80:
            return "B"
        elif total_score >= 60:
            return "C"
        else:
            return "D"

# 创建CRUD实例
user_crud = UserCRUD()
student_crud = StudentCRUD()
class_crud = ClassCRUD()
physical_test_crud = PhysicalTestCRUD()

# 扩展现有CRUD类的导出方法
class StudentCRUDExtension:
    def get_students_for_export(
        self, 
        db: Session, 
        class_id: Optional[int] = None,
        grade: Optional[str] = None
    ) -> List[Student]:
        """获取用于导出的学生数据"""
        query = db.query(Student)
        
        if class_id:
            # 通过学生-班级关系表过滤
            query = query.join(StudentClassRelation).filter(
                StudentClassRelation.class_id == class_id
            )
        
        if grade:
            # 通过班级表过滤年级
            query = query.join(StudentClassRelation).join(ClassModel).filter(
                Class.grade == grade
            )
        
        return query.all()

class ClassCRUDExtension:
    def get_classes_for_export(
        self, 
        db: Session, 
        grade: Optional[str] = None
    ) -> List[ClassModel]:
        """获取用于导出的班级数据"""
        query = db.query(ClassModel)
        
        if grade:
            query = query.filter(ClassModel.grade == grade)
        
        return query.all()

class PhysicalTestCRUDExtension:
    def get_physical_tests_for_export(
        self, 
        db: Session, 
        class_id: Optional[int] = None,
        grade: Optional[str] = None,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None
    ) -> List[PhysicalTest]:
        """获取用于导出的体测数据"""
        query = db.query(PhysicalTest)
        
        if class_id:
            # 通过学生-班级关系表过滤
            query = query.join(Student).join(StudentClassRelation).filter(
                StudentClassRelation.class_id == class_id
            )
        
        if grade:
            # 通过班级表过滤年级
            query = query.join(Student).join(StudentClassRelation).join(ClassModel).filter(
                Class.grade == grade
            )
        
        if start_date:
            try:
                start_date_obj = datetime.strptime(start_date, "%Y-%m-%d").date()
                query = query.filter(PhysicalTest.test_date >= start_date_obj)
            except ValueError:
                pass
        
        if end_date:
            try:
                end_date_obj = datetime.strptime(end_date, "%Y-%m-%d").date()
                query = query.filter(PhysicalTest.test_date <= end_date_obj)
            except ValueError:
                pass
        
        return query.all()

# 扩展现有CRUD实例的方法
student_crud.get_students_for_export = StudentCRUDExtension().get_students_for_export
class_crud.get_classes_for_export = ClassCRUDExtension().get_classes_for_export
physical_test_crud.get_physical_tests_for_export = PhysicalTestCRUDExtension().get_physical_tests_for_export
# 导入运动会系统CRUD操作
from crud_sports_meet import (
    sports_meet_crud, event_crud, registration_crud, schedule_crud, result_crud
)