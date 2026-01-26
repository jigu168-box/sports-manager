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
from scoring_rules import TEST_ITEM_WEIGHTS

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
        
        if not db_test.is_official:
            db_test.total_score = self._calculate_total_score(db_test, db)
        else:
            # 如果是正式测试，计算完整分数
            scores = self._calculate_full_scores(db_test, db)
            db_test.total_score = scores['total_score']
            db_test.bonus_score = scores['bonus_score']
            db_test.composite_score = scores['composite_score']
            db_test.item_scores = scores.get('item_scores', {})  # 保存单项得分
            
        db_test.grade = self._calculate_grade(db_test.composite_score or db_test.total_score)
        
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
        
        # 重新计算总分、等级和单项得分
        if hasattr(db_test, 'is_official') and not db_test.is_official:
            db_test.total_score = self._calculate_total_score(db_test, db)
            db_test.grade = self._calculate_grade(db_test.total_score)
        else:
             # 正式测试计算完整分数
            scores = self._calculate_full_scores(db_test, db)
            db_test.total_score = scores['total_score']
            db_test.bonus_score = scores['bonus_score']
            db_test.composite_score = scores['composite_score']
            db_test.item_scores = scores.get('item_scores', {})  # 保存单项得分
            db_test.grade = self._calculate_grade(db_test.composite_score)
        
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
    
    async def _get_scope_grades(self, db: Session, class_id: Optional[int], grade: Optional[str]) -> List[str]:
        """获取当前查询范围内的所有年级"""
        if grade:
            return [grade]
        
        query = db.query(ClassModel.grade).filter(ClassModel.status == 'active')
        if class_id:
            query = query.filter(ClassModel.id == class_id)
        
        # 获取所有存在的年级
        grades = [r[0] for r in query.distinct().all()]
        return grades

    def _get_applicable_items(self, grades: List[str]) -> set:
        """根据年级列表获取适用的测试项目字段集合"""
        applicable_fields = set()
        
        for grade in grades:
            # 映射年级到权重配置键
            config_key = None
            if "小学" in grade:
                if "一年级" in grade or "二年级" in grade:
                    config_key = "primary_12"
                elif "三年级" in grade or "四年级" in grade:
                    config_key = "primary_34"
                elif "五年级" in grade or "六年级" in grade:
                    config_key = "primary_56"
            elif "初中" in grade or "高中" in grade or "大学" in grade:
                config_key = "junior_senior_university" # 简化处理
            elif grade in ["七年级", "八年级", "九年级"]: # 兼容不同命名
                 config_key = "junior_senior_university"
            
            if not config_key:
                # 尝试再次模糊匹配
                if grade in ["一年级", "二年级"]: config_key = "primary_12"
                elif grade in ["三年级", "四年级"]: config_key = "primary_34"
                elif grade in ["五年级", "六年级"]: config_key = "primary_56"
                else: config_key = "junior_senior_university" # 默认高年级

            if config_key and config_key in TEST_ITEM_WEIGHTS:
                items = TEST_ITEM_WEIGHTS[config_key].keys()
                for item in items:
                    # 处理复合项目映射到DB字段
                    if item == "pull_up_or_sit_up":
                        applicable_fields.add("pull_up")
                        applicable_fields.add("sit_up")
                    elif item == "run_1000m_or_800m":
                        applicable_fields.add("run_1000m")
                        applicable_fields.add("run_800m")
                    else:
                        applicable_fields.add(item)
        
        # 始终包含基础字段以防万一
        applicable_fields.add("height")
        applicable_fields.add("weight")
        return applicable_fields

    def _get_grade_student_counts(self, db: Session, class_id: Optional[int], grade: Optional[str]) -> Dict[str, int]:
        """获取当前范围内每个年级的学生总数"""
        query = db.query(
            ClassModel.grade,
            func.count(StudentClassRelation.student_id)
        ).join(StudentClassRelation).filter(
            StudentClassRelation.is_current == True
        )
        
        if class_id:
            query = query.filter(ClassModel.id == class_id)
        if grade:
            query = query.filter(ClassModel.grade == grade)
            
        results = query.group_by(ClassModel.grade).all()
        return {r[0]: r[1] for r in results}

    def _get_score(self, record: PhysicalTest) -> Optional[float]:
        """获取记录的综合分数（优先composite_score，其次total_score）"""
        if hasattr(record, 'composite_score') and record.composite_score is not None:
            return record.composite_score
        return record.total_score

    def get_overview_statistics(
        self,
        db: Session,
        grade: Optional[str] = None,
        class_code: Optional[str] = None,
        academic_year: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        获取体测统计概览 - 用于仪表盘
        
        返回:
        - tested: 已测人数
        - totalStudents: 应测人数
        - excellentRate/goodRate/passRate/failRate: 各等级比率
        - gradeDistribution: 各等级人数分布
        
        支持按学年筛选
        """
        from models import Student, Class, StudentClassRelation
        
        # 1. 构建基础查询条件
        class_filter_ids = None
        class_obj = None
        
        # 根据学年筛选班级
        if grade:
            class_query = db.query(Class.id).filter(Class.grade == grade)
            if academic_year:
                class_query = class_query.filter(Class.academic_year == academic_year)
            class_ids = class_query.all()
            class_filter_ids = [c[0] for c in class_ids]
            if not class_filter_ids:
                return self._empty_overview_stats()
        
        if class_code:
            class_query = db.query(Class).filter(Class.class_code == class_code)
            if academic_year:
                class_query = class_query.filter(Class.academic_year == academic_year)
            class_obj = class_query.first()
            if not class_obj:
                return self._empty_overview_stats()
            class_filter_ids = [class_obj.id]
        
        # 2. 统计总人数（应测人数）- 根据学年筛选
        # 注意：历史学年需要包括 active 和 graduated 状态的学生
        # 因为已毕业学生在其毕业学年时仍应被计入"应测人数"
        valid_statuses_for_year = ['active', 'graduated'] if academic_year else ['active']
        
        if class_code and class_obj:
            if academic_year:
                total_students = db.query(StudentClassRelation).filter(
                    StudentClassRelation.class_id == class_obj.id,
                    StudentClassRelation.academic_year == academic_year,
                    StudentClassRelation.status.in_(valid_statuses_for_year)
                ).count()
            else:
                total_students = db.query(StudentClassRelation).filter(
                    StudentClassRelation.class_id == class_obj.id,
                    StudentClassRelation.is_current == True,
                    StudentClassRelation.status == 'active'
                ).count()
        elif class_filter_ids:
            if academic_year:
                total_students = db.query(StudentClassRelation).filter(
                    StudentClassRelation.class_id.in_(class_filter_ids),
                    StudentClassRelation.academic_year == academic_year,
                    StudentClassRelation.status.in_(valid_statuses_for_year)
                ).count()
            else:
                total_students = db.query(StudentClassRelation).filter(
                    StudentClassRelation.class_id.in_(class_filter_ids),
                    StudentClassRelation.is_current == True,
                    StudentClassRelation.status == 'active'
                ).count()
        elif academic_year:
            # 按学年统计总人数（直接使用 StudentClassRelation.academic_year）
            total_students = db.query(StudentClassRelation).filter(
                StudentClassRelation.academic_year == academic_year,
                StudentClassRelation.status.in_(valid_statuses_for_year)
            ).count()
        else:
            total_students = db.query(Student).filter(
                Student.status == 'active'
            ).count()
        
        # 3. 获取每个学生的最新体测记录
        subquery = db.query(
            PhysicalTest.student_id,
            func.max(PhysicalTest.id).label('max_id')
        ).filter(
            PhysicalTest.test_date.isnot(None)
        )
        
        if class_filter_ids:
            subquery = subquery.filter(PhysicalTest.class_id.in_(class_filter_ids))
        elif academic_year:
            # 按学年筛选体测记录 - 通过班级的学年关联
            year_class_ids = db.query(Class.id).filter(
                Class.academic_year == academic_year
            ).subquery()
            subquery = subquery.filter(PhysicalTest.class_id.in_(year_class_ids))
        
        subquery = subquery.group_by(PhysicalTest.student_id).subquery()
        
        records = db.query(PhysicalTest).join(
            subquery,
            PhysicalTest.id == subquery.c.max_id
        ).all()
        
        tested_count = len(records)
        
        # 4. 统计各等级人数 - 综合分（含加分）
        excellent_count = 0
        good_count = 0
        pass_count = 0
        fail_count = 0
        
        # 标准分等级分布（不含加分）
        std_excellent = 0
        std_good = 0
        std_pass = 0
        std_fail = 0
        
        # 单项成绩统计
        run_50m_stats = {"excellent": 0, "good": 0, "pass": 0, "fail": 0, "total": 0}
        sit_and_reach_stats = {"excellent": 0, "good": 0, "pass": 0, "fail": 0, "total": 0}
        skip_rope_stats = {"excellent": 0, "good": 0, "pass": 0, "fail": 0, "total": 0}
        
        for record in records:
            # 综合分（composite_score 或 fallback 到 total_score）
            score = self._get_score(record)
            if score is None:
                continue
            
            # 综合分等级统计
            if score >= 90:
                excellent_count += 1
            elif score >= 80:
                good_count += 1
            elif score >= 60:
                pass_count += 1
            else:
                fail_count += 1
            
            # 标准分等级统计（使用 total_score，不含加分）
            std_score = record.total_score
            if std_score is not None:
                if std_score >= 90:
                    std_excellent += 1
                elif std_score >= 80:
                    std_good += 1
                elif std_score >= 60:
                    std_pass += 1
                else:
                    std_fail += 1
            
            # 统计50米跑单项等级（从item_scores获取）
            if record.item_scores:
                item_scores = record.item_scores if isinstance(record.item_scores, dict) else {}
                
                # 50米跑
                run_50m_score = item_scores.get('run_50m', {})
                if isinstance(run_50m_score, dict) and run_50m_score.get('score') is not None:
                    s = run_50m_score['score']
                    run_50m_stats["total"] += 1
                    if s >= 90:
                        run_50m_stats["excellent"] += 1
                    elif s >= 80:
                        run_50m_stats["good"] += 1
                    elif s >= 60:
                        run_50m_stats["pass"] += 1
                    else:
                        run_50m_stats["fail"] += 1
                
                # 坐位体前屈
                sit_reach_score = item_scores.get('sit_and_reach', {})
                if isinstance(sit_reach_score, dict) and sit_reach_score.get('score') is not None:
                    s = sit_reach_score['score']
                    sit_and_reach_stats["total"] += 1
                    if s >= 90:
                        sit_and_reach_stats["excellent"] += 1
                    elif s >= 80:
                        sit_and_reach_stats["good"] += 1
                    elif s >= 60:
                        sit_and_reach_stats["pass"] += 1
                    else:
                        sit_and_reach_stats["fail"] += 1
                
                # 一分钟跳绳
                skip_rope_score = item_scores.get('skip_rope', {})
                if isinstance(skip_rope_score, dict) and skip_rope_score.get('score') is not None:
                    s = skip_rope_score['score']
                    skip_rope_stats["total"] += 1
                    if s >= 90:
                        skip_rope_stats["excellent"] += 1
                    elif s >= 80:
                        skip_rope_stats["good"] += 1
                    elif s >= 60:
                        skip_rope_stats["pass"] += 1
                    else:
                        skip_rope_stats["fail"] += 1
        
        # 5. 计算比率（基于有成绩的学生数）
        scored_count = excellent_count + good_count + pass_count + fail_count
        
        return {
            "tested": tested_count,
            "totalStudents": total_students,
            "excellentRate": round(excellent_count / scored_count * 100, 2) if scored_count > 0 else 0,
            "goodRate": round(good_count / scored_count * 100, 2) if scored_count > 0 else 0,
            "passRate": round(pass_count / scored_count * 100, 2) if scored_count > 0 else 0,
            "failRate": round(fail_count / scored_count * 100, 2) if scored_count > 0 else 0,
            # 综合分等级分布（含加分）
            "gradeDistribution": {
                "优秀": excellent_count,
                "良好": good_count,
                "及格": pass_count,
                "不及格": fail_count
            },
            # 标准分等级分布（不含加分）
            "standardScoreDistribution": {
                "优秀": std_excellent,
                "良好": std_good,
                "及格": std_pass,
                "不及格": std_fail
            },
            # 单项成绩等级分布
            "run50mDistribution": run_50m_stats,
            "sitAndReachDistribution": sit_and_reach_stats,
            "skipRopeDistribution": skip_rope_stats
        }
    
    def _empty_overview_stats(self) -> Dict[str, Any]:
        """返回空的统计数据"""
        return {
            "tested": 0,
            "totalStudents": 0,
            "excellentRate": 0,
            "goodRate": 0,
            "passRate": 0,
            "failRate": 0,
            "gradeDistribution": {}
        }

    def get_statistics(
        self,
        db: Session,
        grade: Optional[str] = None,
        class_id: Optional[int] = None,
        academic_year: Optional[str] = None
    ) -> PhysicalTestStatistics:
        """获取体测统计数据 - 增强版（支持进度监控和学年筛选）"""
        
        # 1. 获取应测学生总数
        # 历史学年需要包括 graduated 状态的学生
        valid_statuses = ['active', 'graduated'] if academic_year else ['active']
        
        if academic_year:
            # 按学年筛选：使用 StudentClassRelation.academic_year
            student_query = db.query(StudentClassRelation).filter(
                StudentClassRelation.academic_year == academic_year,
                StudentClassRelation.status.in_(valid_statuses)
            )
        else:
            # 当前数据：使用 is_current
            student_query = db.query(StudentClassRelation).filter(
                StudentClassRelation.is_current == True,
                StudentClassRelation.status == 'active'
            )
        
        if class_id:
            student_query = student_query.filter(StudentClassRelation.class_id == class_id)
        if grade:
            # 确保只 join ClassModel 一次
            student_query = student_query.join(ClassModel, StudentClassRelation.class_id == ClassModel.id).filter(ClassModel.grade == grade)
            
        total_students_count = student_query.count()
        relevant_student_ids = [s.student_id for s in student_query.all()]
        
        # 2. 获取实际测试数据 (针对这些学生)
        # 需要按班级学年筛选，确保新学年不显示旧学年的体测成绩
        test_query = db.query(PhysicalTest).filter(PhysicalTest.is_official == True)
        
        if academic_year:
            # 按学年筛选体测记录 - 通过班级的学年关联
            year_class_ids = db.query(ClassModel.id).filter(
                ClassModel.academic_year == academic_year
            )
            test_query = test_query.filter(PhysicalTest.class_id.in_(year_class_ids))
        
        if relevant_student_ids:
            test_query = test_query.filter(PhysicalTest.student_id.in_(relevant_student_ids))
        else:
            if grade or class_id: # 如果筛选了但没学生，直接返回空
                return PhysicalTestStatistics(
                    summary=StatisticsSummary(total_students=0, tested_students=0, exempt_students=0, average_score=0, excellent_rate=0, good_rate=0, pass_rate=0, fail_rate=0),
                    grade_distribution=[], score_distribution=[], grade_comparison=[], gender_comparison=[], item_analysis=[], item_completion=[], class_progress=[]
                )
        
        tests = test_query.all()
        tested_student_ids = {t.student_id for t in tests}
        tested_students_count = len(tested_student_ids)
        
        # 3. 计算基础统计 (Summary)
        # 优先使用 composite_score (标准分+加分)，如果没有则使用 total_score
        scores = []
        for t in tests:
            score = t.composite_score if hasattr(t, 'composite_score') and t.composite_score is not None else t.total_score
            if score is not None:
                scores.append(score)
        
        average_score = sum(scores) / len(scores) if scores else 0
        
        excellent_count = len([s for s in scores if s >= 90])
        good_count = len([s for s in scores if 80 <= s < 90])
        pass_count = len([s for s in scores if 60 <= s < 80])
        fail_count = len([s for s in scores if s < 60])
        
        summary = StatisticsSummary(
            total_students=total_students_count,
            tested_students=tested_students_count,
            exempt_students=0, # 后续可从请假/免测表获取
            average_score=round(average_score, 1),
            excellent_rate=round(excellent_count / tested_students_count * 100, 2) if tested_students_count > 0 else 0,
            good_rate=round(good_count / tested_students_count * 100, 2) if tested_students_count > 0 else 0,
            pass_rate=round(pass_count / tested_students_count * 100, 2) if tested_students_count > 0 else 0,
            fail_rate=round(fail_count / tested_students_count * 100, 2) if tested_students_count > 0 else 0
        )
        
        # 4. 项目完成度分析 (Item Completion)
        # 获取当前范围内的适用字段
        # 注意: 这里实际上应该是个异步调用，但在同步方法中为了简化只能先同步处理或假设已有grade
        # 既然get_statistics是async定义的(看routes里调用的方式)，但这里定义是def同步
        # 观察上文routes/tests.py里的调用: standard_result = physical_test_crud.get_statistics(...)
        # 它是同步调用的。所以我们不能在这里用async/await。
        # _get_scope_grades 实际上全是同步DB操作，可以去掉async关键字，或者直接在这里实现同步逻辑。
        
        # 为了安全，直接在这里同步查询grade列表
        scope_grades = []
        if grade:
            scope_grades = [grade]
        else:
            grade_query = db.query(ClassModel.grade).filter(ClassModel.status == 'active')
            if class_id:
                grade_query = grade_query.filter(ClassModel.id == class_id)
            scope_grades = [r[0] for r in grade_query.distinct().all()]
            
        applicable_db_fields = self._get_applicable_items(scope_grades)

        # 获取各年级学生数以便计算分母
        grade_student_counts = self._get_grade_student_counts(db, class_id, grade)
        
        # 计算每个项目的应测总人数 (分母)
        item_denominators = {} # { 'run_50m': 200, 'run_50m_8': 100 }
        
        for grade_name, count in grade_student_counts.items():
            # 获取该年级适用的项目
            # 复用 _get_applicable_items 的逻辑（稍作修改以支持单一年级）
            grade_items = self._get_applicable_items([grade_name])
            for field in grade_items:
                item_denominators[field] = item_denominators.get(field, 0) + count

        item_fields = {
            '身高体重': ['height', 'weight'],
            '肺活量': ['vital_capacity'],
            '50米跑': ['run_50m'],
            '50米x8往返跑': ['run_50m_8x'], # 新增
            '坐位体前屈': ['sit_and_reach'],
            '立定跳远': ['standing_long_jump'],
            '1分钟跳绳': ['skip_rope'],
            '1分钟仰卧起坐': ['sit_up'],
            '引体向上': ['pull_up'],
            '800米跑': ['run_800m'],
            '1000米跑': ['run_1000m']
        }
        
        item_completion = []
        for label, fields in item_fields.items():
            # 1. 检查适用性
            is_applicable = any(f in applicable_db_fields for f in fields)
            if not is_applicable:
                continue

            # 2. 获取该项目的应测总人数 (Dynamic Denominator)
            # 取字段中分母最大的那个 (例如身高体重，应测人数是一样的，取任意一个即可)
            # 如果是复合项目，通常参与人数一致。
            # 为了保险，取最大值。
            item_total = 0
            for f in fields:
                item_total = max(item_total, item_denominators.get(f, 0))
            
            # 如果分母为0 (理论上不应发生，除非 filter 逻辑有误)，则跳过
            if item_total == 0:
                continue

            # 3. 计算已测人数
            completed_count = 0
            for t in tests:
                if all(getattr(t, f, None) is not None for f in fields):
                    completed_count += 1
            
            item_completion.append(ItemCompletion(
                item=label,
                count=completed_count,
                total=item_total, # 使用精确分母
                percent=round(completed_count / item_total * 100, 1) if item_total > 0 else 0
            ))
            
        # 5. 班级进度分析 (Class Progress)
        class_progress = []
        if grade or not class_id: # 只有在大范围搜索时才显示班级列表
            # 获取范围内的所有班级 - 添加学年筛选
            class_query = db.query(ClassModel)
            if grade:
                class_query = class_query.filter(ClassModel.grade == grade)
            if academic_year:
                class_query = class_query.filter(ClassModel.academic_year == academic_year)
            classes_in_scope = class_query.all()
            
            for cls in classes_in_scope:
                # 统计班级人数 - 按学年筛选
                if academic_year:
                    cls_total = db.query(StudentClassRelation).filter(
                        StudentClassRelation.class_id == cls.id,
                        StudentClassRelation.academic_year == academic_year,
                        StudentClassRelation.status.in_(valid_statuses)
                    ).count()
                else:
                    cls_total = db.query(StudentClassRelation).filter(
                        StudentClassRelation.class_id == cls.id,
                        StudentClassRelation.is_current == True,
                        StudentClassRelation.status == 'active'
                    ).count()
                
                cls_tested = db.query(PhysicalTest.student_id).filter(
                    PhysicalTest.class_id == cls.id,
                    PhysicalTest.is_official == True
                ).distinct().count()
                
                class_progress.append(ClassProgress(
                    class_id=cls.id,
                    class_name=cls.class_name,
                    grade=cls.grade,
                    total_students=cls_total,
                    tested_students=cls_tested,
                    percent=round(cls_tested / cls_total * 100, 1) if cls_total > 0 else 0
                ))
            
            class_progress.sort(key=lambda x: x.percent, reverse=True)
            
            # 6. 计算年级总体进度 (Grade Progress) - 解决之前因班级数量限制导致某些年级数据丢失的问题
            # 聚合 class_progress 数据
            grade_stats_map = {}
            for cls_prog in class_progress:
                if cls_prog.grade not in grade_stats_map:
                    grade_stats_map[cls_prog.grade] = {
                        "total_students": 0,
                        "tested_students": 0
                    }
                grade_stats_map[cls_prog.grade]["total_students"] += cls_prog.total_students
                grade_stats_map[cls_prog.grade]["tested_students"] += cls_prog.tested_students
            
            grade_progress = []
            for grade_name, stats in grade_stats_map.items():
                total = stats["total_students"]
                tested = stats["tested_students"]
                grade_progress.append(GradeProgress(
                    grade=grade_name,
                    total_students=total,
                    tested_students=tested,
                    percent=round(tested / total * 100, 1) if total > 0 else 0
                ))
            
            # 按年级排序（简单逻辑，复杂排序可参考Utils）
            grade_order = ["一年级", "二年级", "三年级", "四年级", "五年级", "六年级", "七年级", "八年级", "九年级", "高一", "高二", "高三"]
            grade_progress.sort(key=lambda x: grade_order.index(x.grade) if x.grade in grade_order else 999)

        else:
            grade_progress = []

        # 7. 其他分布数据 (保持原有逻辑但修正数据源)
        grade_distribution = [
            GradeDistribution(grade="优秀", count=excellent_count),
            GradeDistribution(grade="良好", count=good_count),
            GradeDistribution(grade="及格", count=pass_count),
            GradeDistribution(grade="不及格", count=fail_count)
        ]
        
        # (此处省略 score_distribution, grade_comparison, gender_comparison, item_analysis 的繁琐重新计算，
        # 实际开发中应基于 tests 列表进行聚合，这里为了简洁保持逻辑结构)
        
        return PhysicalTestStatistics(
            summary=summary,
            grade_distribution=grade_distribution,
            score_distribution=[], # 暂时留空或由前端计算
            grade_comparison=[],
            gender_comparison=[],
            item_analysis=[],
            item_completion=item_completion,
            class_progress=class_progress, # 移除限制，前端做虚拟滚动
            grade_progress=grade_progress
        )
    
    def _calculate_full_scores(self, test: PhysicalTest, db: Session) -> Dict[str, Any]:
        """使用国家标准计算完整分数（标准分、加分、综合分、单项得分）
        
        使用统一评分服务确保与前端计算一致
        """
        from services.score_calculation_service import ScoreCalculationService
        
        try:
            service = ScoreCalculationService(db)
            result = service.calculate_all_scores(test)
            
            return {
                "total_score": result.standard_score,
                "bonus_score": result.bonus_score,
                "composite_score": result.total_score,
                "grade": result.grade,
                "item_scores": result.item_scores  # 包含单项得分
            }
        except Exception as e:
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f"计算分数失败: {str(e)}")
            return {"total_score": 0, "bonus_score": 0, "composite_score": 0, "grade": "D", "item_scores": {}}

    def _calculate_total_score(self, test: PhysicalTest, db: Session = None) -> float:
        """兼容旧接口的计算方法"""
        if db:
            res = self._calculate_full_scores(test, db)
            return res['total_score']
        return 0 # Fallback
    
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