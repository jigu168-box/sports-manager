import sys
sys.path.insert(0, 'sports-api')

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from models import PhysicalTest, Student, Class as ClassModel
from crud import physical_test_crud

# 创建数据库连接
engine = create_engine('sqlite:///sports-api/sports_teaching.db')
SessionLocal = sessionmaker(bind=engine)
db = SessionLocal()

try:
    # 获取统计数据
    print("正在获取统计数据...")
    statistics = physical_test_crud.get_statistics(db)
    
    print(f"\n=== 统计摘要 ===")
    print(f"总学生数: {statistics.summary.total_students}")
    print(f"已测试: {statistics.summary.tested_students}")
    print(f"平均分: {statistics.summary.average_score}")
    
    print(f"\n=== 年级对比 ===")
    print(f"数据条数: {len(statistics.grade_comparison)}")
    for item in statistics.grade_comparison:
        print(f"  {item.grade}: {item.score}分")
    
    print(f"\n=== 性别对比 ===")
    print(f"数据条数: {len(statistics.gender_comparison)}")
    for item in statistics.gender_comparison:
        gender_name = "男生" if item.gender == "male" else "女生"
        print(f"  {gender_name}: {item.score}分")
    
    print(f"\n=== 项目分析 ===")
    print(f"数据条数: {len(statistics.item_analysis)}")
    for item in statistics.item_analysis:
        print(f"  {item.item}: {item.score}分")
    
    # 检查原始数据
    print(f"\n=== 原始数据检查 ===")
    tests = db.query(PhysicalTest).filter(PhysicalTest.is_official == True).limit(5).all()
    print(f"体测记录数: {db.query(PhysicalTest).filter(PhysicalTest.is_official == True).count()}")
    
    for test in tests:
        print(f"\n记录ID: {test.id}")
        print(f"  学生ID: {test.student_id}")
        print(f"  班级ID: {test.class_id}")
        print(f"  总分: {test.total_score}")
        
        # 检查关联
        if hasattr(test, 'student') and test.student:
            print(f"  学生姓名: {test.student.real_name}")
            print(f"  学生性别: {test.student.gender}")
        else:
            print(f"  学生: 未关联")
        
        if hasattr(test, 'class_obj') and test.class_obj:
            print(f"  班级: {test.class_obj.name}")
            print(f"  年级: {test.class_obj.grade}")
        else:
            print(f"  班级: 未关联")
    
except Exception as e:
    print(f"错误: {e}")
    import traceback
    traceback.print_exc()
finally:
    db.close()
