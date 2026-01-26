from sqlalchemy import text
from database import SessionLocal

db = SessionLocal()

# 更新班级学年格式: 2024 -> 2024-2025
result = db.execute(text("UPDATE classes SET academic_year = '2024-2025' WHERE academic_year = '2024'"))
print(f"班级更新: {result.rowcount} 条")

# 更新学生班级关联表学年格式
result2 = db.execute(text("UPDATE student_class_relations SET academic_year = '2024-2025' WHERE academic_year = '2024'"))
print(f"关联表更新: {result2.rowcount} 条")

db.commit()

# 同时更新系统当前学年
result3 = db.execute(text("UPDATE system_settings SET setting_value = '2024-2025' WHERE setting_key = 'current_academic_year'"))
db.commit()

print("完成！")
db.close()
