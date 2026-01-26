
# This function is extracted from create_registration to be shared with batch_create_registrations
from models_sports_meet import EventTypeEnum

def validate_registration_rules(db, sports_meet, event, student, qualification_errors):
    # 检查性别要求
    if event.gender and event.gender != "mixed":
        if student.gender.value != event.gender:
            qualification_errors.append(f"该项目仅限{event.gender}参加")
    
    # 检查年级要求
    if event.grade_range:
        from models import StudentClassRelation
        student_relations = db.query(StudentClassRelation).filter(
            StudentClassRelation.student_id == student.id,
            StudentClassRelation.is_current == True
        ).first()
        
        if student_relations and student_relations.class_:
            student_grade = student_relations.class_.grade
            if student_grade not in event.grade_range:
                qualification_errors.append(f"该项目不适用于{student_grade}")
    
    # 检查年龄要求
    if event.min_age or event.max_age:
        if student.birth_date:
            from datetime import date
            today = date.today()
            age = today.year - student.birth_date.year - ((today.month, today.day) < (student.birth_date.month, student.birth_date.day))
            
            if event.min_age and age < event.min_age:
                qualification_errors.append(f"年龄不足{event.min_age}岁")
            if event.max_age and age > event.max_age:
                qualification_errors.append(f"年龄超过{event.max_age}岁")
    
    # 检查每人限报项目数 (仅针对个人项目)
    if sports_meet.max_events_per_student and event.event_type == EventTypeEnum.individual:
        from models_sports_meet import Registration, Event
        from schemas_sports_meet import RegistrationStatusEnum
        
        student_registration_count = db.query(Registration).join(Event).filter(
            Registration.sports_meet_id == sports_meet.id,
            Registration.student_id == student.id,
            Registration.status != RegistrationStatusEnum.cancelled,
            Event.event_type == EventTypeEnum.individual
        ).count()
        
        if student_registration_count >= sports_meet.max_events_per_student:
             qualification_errors.append(f"每人最多报名{sports_meet.max_events_per_student}个个人项目")

    # 检查每班每性别报名限制
    check_limit = 0
    limit_msg = ""
    
    if student.gender.value == "male" and event.max_participants_per_class_male:
        check_limit = event.max_participants_per_class_male
        limit_msg = f"该项目每班限报{check_limit}名男生"
    elif student.gender.value == "female" and event.max_participants_per_class_female:
        check_limit = event.max_participants_per_class_female
        limit_msg = f"该项目每班限报{check_limit}名女生"
        
    if check_limit > 0:
        from models import StudentClassRelation, Student
        from models_sports_meet import Registration
        from schemas_sports_meet import RegistrationStatusEnum
        # 获取学生班级
        current_class_rel = db.query(StudentClassRelation).filter(
            StudentClassRelation.student_id == student.id,
            StudentClassRelation.is_current == True
        ).first()
        
        if current_class_rel:
            # 统计该班级该性别已报名人数
            class_gender_count = db.query(Registration).join(Student, Registration.student_id == Student.id).join(StudentClassRelation, Student.id == StudentClassRelation.student_id).filter(
                Registration.event_id == event.id,
                Registration.status != RegistrationStatusEnum.cancelled,
                Student.gender == student.gender,
                StudentClassRelation.class_id == current_class_rel.class_id,
                StudentClassRelation.is_current == True
            ).count()
            
            if class_gender_count >= check_limit:
                 qualification_errors.append(limit_msg)

    # 检查项目参赛人数限制
    if event.max_participants:
        from models_sports_meet import Registration
        from schemas_sports_meet import RegistrationStatusEnum
        
        current_registrations = db.query(Registration).filter(
            Registration.event_id == event.id,
            Registration.status == RegistrationStatusEnum.approved
        ).count()
        
        if current_registrations >= event.max_participants:
            qualification_errors.append("该项目报名人数已满")

