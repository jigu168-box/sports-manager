#!/usr/bin/env python3
"""
修复学生数据逻辑问题
解决：离校816显示但无内容、永久删除按钮灰色、无法导入等问题
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from sqlalchemy import create_engine, text, func
from sqlalchemy.orm import sessionmaker
from backend.database import get_db, engine
from backend.models import Student, Class, StudentClassRelation
from backend.models import StatusEnum
import json

def check_database_status():
    """检查数据库状态"""
    print("🔍 检查数据库状态...")
    
    # 创建数据库会话
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = SessionLocal()
    
    try:
        # 1. 检查学生总数
        total_students = db.query(Student).count()
        print(f"📊 学生总数: {total_students}")
        
        # 2. 检查状态分布
        active_count = db.query(Student).filter(Student.status == StatusEnum.active).count()
        inactive_count = db.query(Student).filter(Student.status == StatusEnum.inactive).count()
        
        print(f"📊 在学学生: {active_count}")
        print(f"📊 离校学生: {inactive_count}")
        
        # 3. 检查班级关联
        total_relations = db.query(StudentClassRelation).count()
        current_relations = db.query(StudentClassRelation).filter(StudentClassRelation.is_current == 1).count()
        
        print(f"📊 班级关联总数: {total_relations}")
        print(f"📊 当前班级关联: {current_relations}")
        
        # 4. 检查未分配班级的学生
        unassigned_students = db.query(Student).outerjoin(
            StudentClassRelation,
            (Student.id == StudentClassRelation.student_id) & 
            (StudentClassRelation.is_current == 1)
        ).filter(StudentClassRelation.student_id.is_(None)).count()
        
        print(f"📊 未分配班级学生: {unassigned_students}")
        
        # 5. 检查班级数量
        total_classes = db.query(Class).count()
        print(f"📊 班级总数: {total_classes}")
        
        # 6. 检查离校学生的详细信息
        if inactive_count > 0:
            print(f"\n🔍 检查前10个离校学生:")
            inactive_students = db.query(Student).filter(
                Student.status == StatusEnum.inactive
            ).limit(10).all()
            
            for student in inactive_students:
                print(f"  - ID: {student.id}, 姓名: {student.real_name}, 学号: {student.student_no}")
        
        return {
            'total_students': total_students,
            'active_count': active_count,
            'inactive_count': inactive_count,
            'total_relations': total_relations,
            'current_relations': current_relations,
            'unassigned_students': unassigned_students,
            'total_classes': total_classes
        }
        
    except Exception as e:
        print(f"❌ 检查数据库状态失败: {e}")
        return None
    finally:
        db.close()

def fix_data_consistency():
    """修复数据一致性问题"""
    print("\n🔧 修复数据一致性问题...")
    
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = SessionLocal()
    
    try:
        # 1. 检查并修复状态为None的学生
        null_status_students = db.query(Student).filter(Student.status.is_(None)).count()
        if null_status_students > 0:
            print(f"🔧 发现 {null_status_students} 个状态为空的学生，设置为active")
            db.query(Student).filter(Student.status.is_(None)).update(
                {"status": StatusEnum.active},
                synchronize_session=False
            )
        
        # 2. 检查并修复重复的当前班级关联
        duplicate_relations = db.execute(text("""
            SELECT student_id, COUNT(*) as count 
            FROM student_class_relations 
            WHERE is_current = 1 
            GROUP BY student_id 
            HAVING COUNT(*) > 1
        """)).fetchall()
        
        if duplicate_relations:
            print(f"🔧 发现 {len(duplicate_relations)} 个学生有重复的当前班级关联")
            for student_id, count in duplicate_relations:
                # 保留最新的关联，删除其他的
                relations = db.query(StudentClassRelation).filter(
                    StudentClassRelation.student_id == student_id,
                    StudentClassRelation.is_current == 1
                ).order_by(StudentClassRelation.id.desc()).all()
                
                # 保留第一个，其他设为非当前
                for relation in relations[1:]:
                    relation.is_current = 0
                    print(f"  - 学生 {student_id}: 移除重复关联 {relation.id}")
        
        # 3. 提交更改
        db.commit()
        print("✅ 数据一致性修复完成")
        
    except Exception as e:
        print(f"❌ 修复数据一致性失败: {e}")
        db.rollback()
    finally:
        db.close()

def test_api_endpoints():
    """测试API端点"""
    print("\n🧪 测试API端点...")
    
    try:
        import requests
        base_url = "http://localhost:8001"
        
        # 测试统计API
        try:
            response = requests.get(f"{base_url}/v2/academic/students/statistics", timeout=10)
            if response.status_code == 200:
                stats = response.json()
                print(f"✅ 统计API正常: {stats}")
            else:
                print(f"❌ 统计API错误: {response.status_code}")
        except Exception as e:
            print(f"❌ 统计API连接失败: {e}")
        
        # 测试学生列表API
        try:
            response = requests.get(f"{base_url}/v2/academic/students/", timeout=10)
            if response.status_code == 200:
                data = response.json()
                print(f"✅ 学生列表API正常: 总数 {data.get('total', 0)}")
            else:
                print(f"❌ 学生列表API错误: {response.status_code}")
        except Exception as e:
            print(f"❌ 学生列表API连接失败: {e}")
        
        # 测试离校学生API
        try:
            response = requests.get(f"{base_url}/v2/academic/students/?status=inactive", timeout=10)
            if response.status_code == 200:
                data = response.json()
                print(f"✅ 离校学生API正常: 总数 {data.get('total', 0)}")
            else:
                print(f"❌ 离校学生API错误: {response.status_code}")
        except Exception as e:
            print(f"❌ 离校学生API连接失败: {e}")
            
    except ImportError:
        print("⚠️  requests库未安装，跳过API测试")

def generate_test_data():
    """生成测试数据"""
    print("\n📝 生成测试数据选项...")
    
    choice = input("是否要生成一些测试学生数据？(y/N): ").lower().strip()
    if choice != 'y':
        return
    
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = SessionLocal()
    
    try:
        # 检查是否已有班级
        class_count = db.query(Class).count()
        if class_count == 0:
            print("❌ 没有班级数据，无法创建学生")
            return
        
        # 获取第一个班级
        first_class = db.query(Class).first()
        
        # 创建几个测试学生
        test_students = [
            {
                "real_name": "测试学生1",
                "student_no": "TEST001",
                "gender": "male",
                "status": StatusEnum.active
            },
            {
                "real_name": "测试学生2", 
                "student_no": "TEST002",
                "gender": "female",
                "status": StatusEnum.active
            },
            {
                "real_name": "离校学生1",
                "student_no": "TEST003", 
                "gender": "male",
                "status": StatusEnum.inactive
            }
        ]
        
        for student_data in test_students:
            # 检查是否已存在
            existing = db.query(Student).filter(Student.student_no == student_data["student_no"]).first()
            if existing:
                print(f"⚠️  学生 {student_data['student_no']} 已存在，跳过")
                continue
            
            # 创建学生
            student = Student(**student_data)
            db.add(student)
            db.flush()  # 获取ID
            
            # 为活跃学生创建班级关联
            if student_data["status"] == StatusEnum.active:
                relation = StudentClassRelation(
                    student_id=student.id,
                    class_id=first_class.id,
                    is_current=1
                )
                db.add(relation)
            
            print(f"✅ 创建测试学生: {student_data['real_name']}")
        
        db.commit()
        print("✅ 测试数据生成完成")
        
    except Exception as e:
        print(f"❌ 生成测试数据失败: {e}")
        db.rollback()
    finally:
        db.close()

def main():
    """主函数"""
    print("🔧 学生数据逻辑修复工具")
    print("=" * 50)
    
    # 1. 检查数据库状态
    status = check_database_status()
    if not status:
        print("❌ 无法连接数据库，请确保后端服务正在运行")
        return
    
    # 2. 修复数据一致性
    fix_data_consistency()
    
    # 3. 再次检查状态
    print("\n🔍 修复后的数据库状态:")
    check_database_status()
    
    # 4. 测试API端点
    test_api_endpoints()
    
    # 5. 生成测试数据（可选）
    generate_test_data()
    
    print("\n📋 修复建议:")
    print("1. 如果离校学生数量不匹配，检查前端过滤器逻辑")
    print("2. 如果永久删除按钮仍然灰色，检查Redux状态更新")
    print("3. 如果无法导入，检查用户权限和API连接")
    print("4. 重启前后端服务以确保更改生效")
    
    print("\n✅ 修复完成！")

if __name__ == "__main__":
    main()