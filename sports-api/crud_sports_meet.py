# 体育教学辅助系统 - 运动会系统数据库操作层 (CRUD)

from sqlalchemy.orm import Session, joinedload
from sqlalchemy import and_, or_, func, desc, asc
from typing import Optional, List, Dict, Any, Tuple
from datetime import datetime, date, timedelta
import json
import re

from models_sports_meet import (
    SportsMeet, Event, Registration, Schedule, Result, SportsMeetRecord, Venue, Referee
)
from models import StudentClassRelation, Class
from schemas_sports_meet import (
    SportsMeetCreate, SportsMeetUpdate, EventCreate, EventUpdate,
    RegistrationCreate, RegistrationUpdate, ScheduleCreate, ScheduleUpdate,
    ResultCreate, ResultUpdate, SportsMeetStatusEnum, RegistrationStatusEnum,
    ScheduleStatusEnum, VenueCreate, VenueUpdate, EventTypeEnum, ResultStatusEnum,
    RefereeCreate, RefereeUpdate
)

class SportsMeetCRUD:
    """运动会CRUD操作"""
    
    def get_sports_meet(self, db: Session, sports_meet_id: int) -> Optional[SportsMeet]:
        """根据ID获取运动会"""
        return db.query(SportsMeet).filter(SportsMeet.id == sports_meet_id).first()
    
    def get_sports_meets(
        self,
        db: Session,
        skip: int = 0,
        limit: int = 100,
        status: Optional[str] = None,
        school_id: Optional[int] = None,
        search: Optional[str] = None,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None
    ) -> Tuple[List[SportsMeet], int]:
        """获取运动会列表"""
        query = db.query(SportsMeet)
        
        # 应用过滤条件
        if status:
            query = query.filter(SportsMeet.status == status)
        if school_id:
            query = query.filter(SportsMeet.school_id == school_id)
        if search:
            query = query.filter(
                or_(
                    SportsMeet.name.contains(search),
                    SportsMeet.description.contains(search),
                    SportsMeet.organizer.contains(search)
                )
            )
        if start_date:
            query = query.filter(SportsMeet.start_date >= start_date)
        if end_date:
            query = query.filter(SportsMeet.end_date <= end_date)
        
        total = query.count()
        sports_meets = query.order_by(desc(SportsMeet.created_at)).offset(skip).limit(limit).all()
        
        return sports_meets, total
    
    def create_sports_meet(self, db: Session, sports_meet: SportsMeetCreate, created_by: str) -> SportsMeet:
        """创建运动会"""
        db_sports_meet = SportsMeet(
            **sports_meet.model_dump(),
            created_by=created_by
        )
        
        db.add(db_sports_meet)
        db.commit()
        db.refresh(db_sports_meet)
        return db_sports_meet
    
    def update_sports_meet(
        self, 
        db: Session, 
        sports_meet_id: int, 
        sports_meet_update: SportsMeetUpdate
    ) -> Optional[SportsMeet]:
        """更新运动会"""
        db_sports_meet = self.get_sports_meet(db, sports_meet_id)
        if not db_sports_meet:
            return None
        
        update_data = sports_meet_update.model_dump(exclude_unset=True, exclude_none=True)
        for field, value in update_data.items():
            setattr(db_sports_meet, field, value)
        
        db.commit()
        db.refresh(db_sports_meet)
        return db_sports_meet
    
    def delete_sports_meet(self, db: Session, sports_meet_id: int) -> bool:
        """删除运动会"""
        db_sports_meet = self.get_sports_meet(db, sports_meet_id)
        if not db_sports_meet:
            return False
        
        db.delete(db_sports_meet)
        db.commit()
        return True
    
    def update_sports_meet_statistics(self, db: Session, sports_meet_id: int):
        """更新运动会统计信息"""
        db_sports_meet = self.get_sports_meet(db, sports_meet_id)
        if not db_sports_meet:
            return
        
        # 更新项目总数
        total_events = db.query(Event).filter(
            Event.sports_meet_id == sports_meet_id,
            Event.is_active == True
        ).count()
        
        # 更新报名总数（所有非取消状态的报名）
        total_registrations = db.query(Registration).filter(
            Registration.sports_meet_id == sports_meet_id,
            Registration.status != RegistrationStatusEnum.cancelled
        ).count()
        
        db_sports_meet.total_events = total_events
        db_sports_meet.total_registrations = total_registrations
        
        db.commit()

class VenueCRUD:
    """场馆CRUD操作"""
    
    def get_venue(self, db: Session, venue_id: int) -> Optional[Venue]:
        """根据ID获取场馆"""
        return db.query(Venue).filter(Venue.id == venue_id).first()
    
    def get_venues(self, db: Session, sports_meet_id: int, skip: int = 0, limit: int = 100) -> List[Venue]:
        """获取场馆列表"""
        return db.query(Venue).filter(Venue.sports_meet_id == sports_meet_id).offset(skip).limit(limit).all()
        
    def create_venue(self, db: Session, venue: VenueCreate, sports_meet_id: int) -> Venue:
        """创建场馆"""
        db_venue = Venue(
            **venue.model_dump(),
            sports_meet_id=sports_meet_id
        )
        db.add(db_venue)
        db.commit()
        db.refresh(db_venue)
        return db_venue
    
    def update_venue(self, db: Session, venue_id: int, venue_update: VenueUpdate) -> Optional[Venue]:
        """更新场馆"""
        db_venue = self.get_venue(db, venue_id)
        if not db_venue:
            return None
        
        update_data = venue_update.model_dump(exclude_unset=True, exclude_none=True)
        for field, value in update_data.items():
            setattr(db_venue, field, value)
        
        db.commit()
        db.refresh(db_venue)
        return db_venue
        
    def delete_venue(self, db: Session, venue_id: int) -> bool:
        """删除场馆"""
        db_venue = self.get_venue(db, venue_id)
        if not db_venue:
            return False
            
        db.delete(db_venue)
        db.commit()
        return True

class RefereeCRUD:
    """裁判员CRUD操作"""
    
    def get_referee(self, db: Session, referee_id: int) -> Optional[Referee]:
        """根据ID获取裁判员"""
        return db.query(Referee).filter(Referee.id == referee_id).first()
    
    def get_referees(self, db: Session, sports_meet_id: int, skip: int = 0, limit: int = 100) -> List[Referee]:
        """获取裁判员列表"""
        return db.query(Referee).filter(Referee.sports_meet_id == sports_meet_id).offset(skip).limit(limit).all()
        
    def create_referee(self, db: Session, referee: RefereeCreate) -> Referee:
        """创建裁判员"""
        db_referee = Referee(**referee.model_dump())
        db.add(db_referee)
        db.commit()
        db.refresh(db_referee)
        return db_referee
    
    def update_referee(self, db: Session, referee_id: int, referee_update: RefereeUpdate) -> Optional[Referee]:
        """更新裁判员"""
        db_referee = self.get_referee(db, referee_id)
        if not db_referee:
            return None
        
        update_data = referee_update.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_referee, field, value)
        
        db.commit()
        db.refresh(db_referee)
        return db_referee
        
    def delete_referee(self, db: Session, referee_id: int) -> bool:
        """删除裁判员"""
        db_referee = self.get_referee(db, referee_id)
        if not db_referee:
            return False
            
        db.delete(db_referee)
        db.commit()
        return True

class EventCRUD:
    """比赛项目CRUD操作"""
    
    def get_event(self, db: Session, event_id: int) -> Optional[Event]:
        """根据ID获取比赛项目"""
        return db.query(Event).filter(Event.id == event_id).first()
    
    def get_events(
        self,
        db: Session,
        sports_meet_id: Optional[int] = None,
        skip: int = 0,
        limit: int = 100,
        category: Optional[str] = None,
        event_type: Optional[str] = None,
        gender: Optional[str] = None,
        is_active: Optional[bool] = None,
        search: Optional[str] = None
    ) -> Tuple[List[Event], int]:
        """获取比赛项目列表"""
        query = db.query(Event)
        
        # 应用过滤条件
        if sports_meet_id:
            query = query.filter(Event.sports_meet_id == sports_meet_id)
        if category:
            query = query.filter(Event.category == category)
        if event_type:
            query = query.filter(Event.event_type == event_type)
        if gender:
            query = query.filter(Event.gender == gender)
        if is_active is not None:
            query = query.filter(Event.is_active == is_active)
        if search:
            query = query.filter(
                or_(
                    Event.name.contains(search),
                    Event.description.contains(search),
                    Event.category.contains(search)
                )
            )
        
        total = query.count()
        events = query.order_by(Event.category, Event.name).offset(skip).limit(limit).all()
        
        return events, total
    
    def create_event(self, db: Session, event: EventCreate) -> Event:
        """创建比赛项目"""
        db_event = Event(**event.model_dump())
        
        db.add(db_event)
        db.commit()
        db.refresh(db_event)
        
        # 更新运动会统计
        sports_meet_crud.update_sports_meet_statistics(db, event.sports_meet_id)
        
        return db_event
    
    def update_event(self, db: Session, event_id: int, event_update: EventUpdate) -> Optional[Event]:
        """更新比赛项目"""
        db_event = self.get_event(db, event_id)
        if not db_event:
            return None
        
        update_data = event_update.model_dump(exclude_unset=True, exclude_none=True)
        for field, value in update_data.items():
            setattr(db_event, field, value)
        
        db.commit()
        db.refresh(db_event)
        return db_event
    
    def delete_event(self, db: Session, event_id: int) -> bool:
        """删除比赛项目"""
        db_event = self.get_event(db, event_id)
        if not db_event:
            return False
        
        sports_meet_id = db_event.sports_meet_id
        
        # 手动清理关联数据，防止出现孤儿记录 (bulk delete 不触发 cascade)
        from models_sports_meet import Registration, Schedule, Result
        db.query(Registration).filter(Registration.event_id == event_id).delete(synchronize_session=False)
        db.query(Result).filter(Result.event_id == event_id).delete(synchronize_session=False)
        db.query(Schedule).filter(Schedule.event_id == event_id).delete(synchronize_session=False)

        db.delete(db_event)
        db.commit()
        
        # 更新运动会统计
        sports_meet_crud.update_sports_meet_statistics(db, sports_meet_id)
        
        return True

    def delete_events_batch(self, db: Session, sports_meet_id: int, event_ids: List[int]) -> int:
        """批量删除比赛项目"""
        # 只删除属于该运动会的项目
        # 手动清理关联数据
        from models_sports_meet import Registration, Schedule, Result
        db.query(Registration).filter(Registration.event_id.in_(event_ids)).delete(synchronize_session=False)
        db.query(Result).filter(Result.event_id.in_(event_ids)).delete(synchronize_session=False)
        db.query(Schedule).filter(Schedule.event_id.in_(event_ids)).delete(synchronize_session=False) 
        
        query = db.query(Event).filter(
            Event.id.in_(event_ids),
            Event.sports_meet_id == sports_meet_id
        )
        count = query.delete(synchronize_session=False)
        db.commit()
        
        if count > 0:
            # 更新运动会统计
            sports_meet_crud.update_sports_meet_statistics(db, sports_meet_id)
            
        return count
    
    def update_event_registration_count(self, db: Session, event_id: int):
        """更新项目报名人数 - 统计所有有效报名（非取消状态）"""
        db_event = self.get_event(db, event_id)
        if not db_event:
            return
        
        # 统计所有非取消状态的报名
        registration_count = db.query(Registration).filter(
            Registration.event_id == event_id,
            Registration.status != RegistrationStatusEnum.cancelled
        ).count()
        
        db_event.registration_count = registration_count
        db.commit()

class RegistrationCRUD:
    """报名CRUD操作"""
    
    def get_registration(self, db: Session, registration_id: int) -> Optional[Registration]:
        """根据ID获取报名记录"""
        return db.query(Registration).filter(Registration.id == registration_id).first()
    
    def get_registrations(
        self,
        db: Session,
        sports_meet_id: Optional[int] = None,
        event_id: Optional[int] = None,
        student_id: Optional[int] = None,
        status: Optional[str] = None,
        grade: Optional[str] = None,
        gender: Optional[str] = None,
        skip: int = 0,
        limit: int = 100,
        search: Optional[str] = None
    ) -> Tuple[List[Registration], int]:
        """获取报名记录列表"""
        query = db.query(Registration)
        
        # 应用过滤条件
        if sports_meet_id:
            query = query.filter(Registration.sports_meet_id == sports_meet_id)
        if event_id:
            query = query.filter(Registration.event_id == event_id)
        if student_id:
            query = query.filter(Registration.student_id == student_id)
        if status:
            query = query.filter(Registration.status == status)
        if grade:
            query = query.filter(Registration.grade == grade)
        if gender:
            query = query.filter(Registration.gender == gender)
        if search:
            query = query.filter(
                or_(
                    Registration.student_name.contains(search),
                    Registration.student_no.contains(search),
                    Registration.class_name.contains(search),
                    Registration.athlete_number.contains(search)
                )
            )
        
        total = query.count()
        registrations = query.order_by(desc(Registration.registration_time)).offset(skip).limit(limit).all()
        
        return registrations, total
    
    def create_registration(self, db: Session, registration: RegistrationCreate) -> Registration:
        """创建报名记录"""
        # 检查是否已经报名该项目
        existing = db.query(Registration).filter(
            Registration.sports_meet_id == registration.sports_meet_id,
            Registration.event_id == registration.event_id,
            Registration.student_id == registration.student_id,
            Registration.status != RegistrationStatusEnum.cancelled
        ).first()
        
        if existing:
            raise ValueError("该学生已报名此项目")
        
        # 检查学生报名项目数量限制
        sports_meet = db.query(SportsMeet).filter(SportsMeet.id == registration.sports_meet_id).first()
        if sports_meet:
            student_registrations = db.query(Registration).filter(
                Registration.sports_meet_id == registration.sports_meet_id,
                Registration.student_id == registration.student_id,
                Registration.status == RegistrationStatusEnum.approved
            ).count()
            
            if student_registrations >= sports_meet.max_events_per_student:
                raise ValueError(f"每人最多只能报名{sports_meet.max_events_per_student}个项目")
        
        db_registration = Registration(**registration.model_dump())
        
        db.add(db_registration)
        db.commit()
        db.refresh(db_registration)
        
        # 更新项目报名人数
        event_crud.update_event_registration_count(db, registration.event_id)
        
        # 更新运动会统计
        sports_meet_crud.update_sports_meet_statistics(db, registration.sports_meet_id)
        
        return db_registration
    
    def update_registration(
        self, 
        db: Session, 
        registration_id: int, 
        registration_update: RegistrationUpdate,
        reviewed_by: Optional[str] = None
    ) -> Optional[Registration]:
        """更新报名记录"""
        db_registration = self.get_registration(db, registration_id)
        if not db_registration:
            return None
        
        update_data = registration_update.model_dump(exclude_unset=True, exclude_none=True)
        
        # 如果更新状态，记录审核信息
        if 'status' in update_data and reviewed_by:
            update_data['reviewed_by'] = reviewed_by
            update_data['reviewed_time'] = datetime.now()
        
        for field, value in update_data.items():
            setattr(db_registration, field, value)
        
        db.commit()
        db.refresh(db_registration)
        
        # 更新项目报名人数
        event_crud.update_event_registration_count(db, db_registration.event_id)
        
        return db_registration
    
    def auto_number_athletes(self, db: Session, sports_meet_id: int) -> dict:
        """
        自动生成运动员编号
        规则：1(年级) 1(班级) A(性别) 01(序号)
        Scope: 整个运动会
        """
        # 1. 获取该运动会所有报名记录
        # 1. 获取该运动会所有报名记录
        registrations = db.query(Registration).filter(
            Registration.sports_meet_id == sports_meet_id,
            Registration.status != RegistrationStatusEnum.cancelled,
            Registration.status != RegistrationStatusEnum.rejected
        ).all()
        
        if not registrations:
            return {"total": 0, "updated": 0}

        # 2. 按学生分组
        student_map = {} # student_id -> {registrations: [], info: {}}
        
        # 预加载学生当前班级信息，以防报名记录中缺失
        missing_info_student_ids = []
        for reg in registrations:
            if not reg.grade or not reg.class_name:
                missing_info_student_ids.append(reg.student_id)
        
        student_class_info = {}
        if missing_info_student_ids:
            # 批量查询学生班级信息
            relations = db.query(StudentClassRelation).filter(
                StudentClassRelation.student_id.in_(missing_info_student_ids),
                StudentClassRelation.is_current == True
            ).all()
            
            for rel in relations:
                if rel.class_:
                    student_class_info[rel.student_id] = {
                        "grade": rel.class_.grade,
                        "class_name": rel.class_.class_name
                    }

        for reg in registrations:
            # 如果报名记录缺少信息，尝试从最新学籍补全
            if (not reg.grade or not reg.class_name) and reg.student_id in student_class_info:
                info = student_class_info[reg.student_id]
                if not reg.grade:
                    reg.grade = info["grade"]
                if not reg.class_name:
                    reg.class_name = info["class_name"]
            
            if reg.student_id not in student_map:
                student_map[reg.student_id] = {
                    "registrations": [],
                    "info": {
                        "gender": reg.gender,
                        "grade": reg.grade,
                        "class_name": reg.class_name,
                        "student_name": reg.student_name
                    }
                }
            student_map[reg.student_id]["registrations"].append(reg)

        # 3. 解析信息并排序
        # 预编译正则用于提取班级数字
        class_num_pattern = re.compile(r'(\d+)')
        
        grade_mapping = {
            "一年级": 1, "二年级": 2, "三年级": 3, 
            "四年级": 4, "五年级": 5, "六年级": 6,
            "初一": 7, "初二": 8, "初三": 9 # 预留扩展
        }

        parsed_students = []
        for sid, data in student_map.items():
            info = data["info"]
            
            # 解析年级
            grade_num = grade_mapping.get(info["grade"], 0)
            
            # 解析班级
            class_matches = class_num_pattern.search(info["class_name"] or "")
            class_num = int(class_matches.group(1)) if class_matches else 0
            
            # 解析性别
            gender_code = "A" if info["gender"] == "male" else "B"
            
            parsed_students.append({
                "student_id": sid,
                "grade_num": grade_num,
                "class_num": class_num,
                "gender_code": gender_code,
                "student_name": info["student_name"],
                "registrations": data["registrations"]
            })

        # 排序：年级 -> 班级 -> 性别 -> 姓名
        parsed_students.sort(key=lambda x: (x["grade_num"], x["class_num"], x["gender_code"], x["student_name"]))

        # 4. 生成编号
        # 序号在 [年级+班级+性别] 组内递增
        current_group_key = None
        current_seq = 0
        
        updated_count = 0
        
        for p in parsed_students:
            # 组Key: 1-1-A
            group_key = (p["grade_num"], p["class_num"], p["gender_code"])
            
            if group_key != current_group_key:
                current_group_key = group_key
                current_seq = 1
            else:
                current_seq += 1
            
            # 格式化编号 11A01
            # 年级1位，班级1位（如果超过9怎么办？暂时假设1位），序号2位
            # 如果班级>9，则编号长度会变？用户示例是5位。假设班级<=9。
            # 如果grade_num=0 (未知)，用0？
            # 兼容处理：如果班级>9，直接拼接，变成6位。
            
            grade_str = str(p["grade_num"])
            class_str = str(p["class_num"])[-1] # 取最后一位？不，应该完整。用户说"1-班级"，通常个位数。
            # 如果是 10班，可能是 10A01 (5 chars? No 1+2+1+2=6).
            # 用户示例 11A01 -> Grade(1) Class(1) Gender(A) Seq(01).
            # 这里的Class 1占1位。
            # 我将使用 str(class_num)
            
            bib_number = f"{grade_str}{class_str}{p['gender_code']}{current_seq:02d}"
            
            # 更新该学生的所有报名记录
            for reg in p["registrations"]:
                if reg.athlete_number != bib_number:
                    reg.athlete_number = bib_number
                    updated_count += 1
        
        db.commit()
        return {"total": len(parsed_students), "updated": updated_count}

    def delete_registration(self, db: Session, registration_id: int) -> bool:
        """删除报名记录"""
        db_registration = self.get_registration(db, registration_id)
        if not db_registration:
            return False
        
        event_id = db_registration.event_id
        
        db.delete(db_registration)
        db.commit()
        
        # 更新项目报名人数
        event_crud.update_event_registration_count(db, event_id)

        # 更新运动会统计
        sports_meet_id = db_registration.sports_meet_id
        sports_meet_crud.update_sports_meet_statistics(db, sports_meet_id)
        
        return True
    
    def batch_approve_registrations(
        self, 
        db: Session, 
        registration_ids: List[int], 
        status: RegistrationStatusEnum,
        reviewed_by: str,
        review_notes: Optional[str] = None
    ) -> Dict[str, int]:
        """批量审核报名"""
        approved_count = 0
        rejected_count = 0
        failed_count = 0
        
        for registration_id in registration_ids:
            try:
                db_registration = self.get_registration(db, registration_id)
                if not db_registration:
                    failed_count += 1
                    continue
                
                db_registration.status = status
                db_registration.reviewed_by = reviewed_by
                db_registration.reviewed_time = datetime.now()
                if review_notes:
                    db_registration.review_notes = review_notes
                
                if status == RegistrationStatusEnum.approved:
                    approved_count += 1
                elif status == RegistrationStatusEnum.rejected:
                    rejected_count += 1
                
                # 更新项目报名人数
                event_crud.update_event_registration_count(db, db_registration.event_id)
                
            except Exception:
                failed_count += 1
        
        db.commit()
        
        return {
            "approved": approved_count,
            "rejected": rejected_count,
            "failed": failed_count
        }

class ScheduleCRUD:
    """赛程CRUD操作"""
    
    def get_schedule(self, db: Session, schedule_id: int) -> Optional[Schedule]:
        """根据ID获取赛程"""
        return db.query(Schedule).filter(Schedule.id == schedule_id).first()
    
    def get_schedules(
        self,
        db: Session,
        sports_meet_id: Optional[int] = None,
        event_id: Optional[int] = None,
        scheduled_date: Optional[date] = None,
        status: Optional[str] = None,
        skip: int = 0,
        limit: int = 100
    ) -> Tuple[List[Schedule], int]:
        """获取赛程列表"""
        query = db.query(Schedule).options(joinedload(Schedule.event))
        
        # 应用过滤条件
        if sports_meet_id:
            query = query.filter(Schedule.sports_meet_id == sports_meet_id)
        if event_id:
            query = query.filter(Schedule.event_id == event_id)
        if scheduled_date:
            query = query.filter(Schedule.scheduled_date == scheduled_date)
        if status:
            query = query.filter(Schedule.status == status)
        
        total = query.count()
        schedules = query.order_by(Schedule.scheduled_time).offset(skip).limit(limit).all()
        
        return schedules, total
    
    def create_schedule(self, db: Session, schedule: ScheduleCreate, commit: bool = True) -> Schedule:
        """创建赛程"""
        db_schedule = Schedule(**schedule.model_dump())
        
        # 设置参赛人数
        if schedule.participants:
            db_schedule.participant_count = len(schedule.participants)
        
        db.add(db_schedule)
        if commit:
            db.commit()
            db.refresh(db_schedule)
        return db_schedule
    
    def update_schedule(
        self, 
        db: Session, 
        schedule_id: int, 
        schedule_update: ScheduleUpdate
    ) -> Optional[Schedule]:
        """更新赛程"""
        db_schedule = self.get_schedule(db, schedule_id)
        if not db_schedule:
            return None
        
        update_data = schedule_update.model_dump(exclude_unset=True, exclude_none=True)
        
        # 更新参赛人数
        if 'participants' in update_data:
            participants = update_data['participants']
            update_data['participant_count'] = len(participants) if participants else 0
        
        for field, value in update_data.items():
            setattr(db_schedule, field, value)
        
        db.commit()
        db.refresh(db_schedule)
        return db_schedule
    
    def delete_schedule(self, db: Session, schedule_id: int) -> bool:
        """删除赛程"""
        db_schedule = self.get_schedule(db, schedule_id)
        if not db_schedule:
            return False
        
        db.delete(db_schedule)
        db.commit()
        return True
    
    def auto_generate_schedules(
        self, 
        db: Session, 
        sports_meet_id: int, 
        event_id: int,
        schedule_date: date,
        start_time: datetime,
        participants_per_heat: int = 8,
        venue: Optional[str] = None
    ) -> List[Schedule]:
        """自动生成赛程"""
        # 获取已通过审核的报名记录
        registrations, _ = registration_crud.get_registrations(
            db=db,
            sports_meet_id=sports_meet_id,
            event_id=event_id,
            status=RegistrationStatusEnum.approved.value,
            limit=1000
        )
        
        if not registrations:
            return []
        
        if not registrations:
            return []
            
        # 获取项目信息
        event_obj = db.query(Event).filter(Event.id == event_id).first()
        if not event_obj:
            return []
            
        is_team_event = event_obj.event_type in [EventTypeEnum.team, EventTypeEnum.relay] or event_obj.team_size > 1
        is_mixed_gender = event_obj.gender == 'mixed'
        
        # 获取当天已有的赛程，用于避免时间冲突
        existing_schedules, _ = self.get_schedules(
            db=db,
            sports_meet_id=sports_meet_id,
            scheduled_date=schedule_date,
            limit=1000
        )
        # 将查询结果转换为列表，确保可以修改
        existing_schedules = list(existing_schedules)
        
        # 计算下一个可用的时间槽和场地
        current_time, available_venue = self._find_next_available_time_and_venue(
            start_time, existing_schedules, schedule_date, venue
        )
        
        schedules = []
        
        # 如果是团队项目，使用团队编排逻辑
        if is_team_event:
            # 团队项目通常按班级分组，且可能混合性别
            # 即使不是混合性别，团队项目也不应该简单地拆分后再按人数分组，而是应该按"队"分组
            
            # 如果是混合性别，直接全部一起编排
            if is_mixed_gender:
                team_schedules = self._generate_team_heats(
                    db, sports_meet_id, event_id, registrations,
                    schedule_date, current_time, "混合组", participants_per_heat, available_venue,
                    existing_schedules=existing_schedules
                )
                schedules.extend(team_schedules)
            else:
                # 如果区分性别，则分别编排
                male_participants = [r for r in registrations if r.gender == 'male']
                female_participants = [r for r in registrations if r.gender == 'female']
                
                if male_participants:
                    male_schedules = self._generate_team_heats(
                        db, sports_meet_id, event_id, male_participants,
                        schedule_date, current_time, "男子组", participants_per_heat, available_venue,
                        existing_schedules=existing_schedules
                    )
                    schedules.extend(male_schedules)
                    
                    if male_schedules:
                        last_male_schedule = male_schedules[-1]
                        current_time = last_male_schedule.scheduled_time + timedelta(
                            minutes=last_male_schedule.estimated_duration or 30
                        )
                        current_time, available_venue = self._find_next_available_time_and_venue(
                            current_time, existing_schedules, schedule_date, venue
                        )
                
                if female_participants:
                    female_schedules = self._generate_team_heats(
                        db, sports_meet_id, event_id, female_participants,
                        schedule_date, current_time, "女子组", participants_per_heat, available_venue,
                        existing_schedules=existing_schedules
                    )
                    schedules.extend(female_schedules)

        # 个人项目逻辑 (原有逻辑)
        else:
            if is_mixed_gender:
                # 混合个人项目
                mixed_schedules = self._generate_heats(
                    db, sports_meet_id, event_id, registrations,
                    schedule_date, current_time, "混合组", participants_per_heat, available_venue,
                    existing_schedules=existing_schedules
                )
                schedules.extend(mixed_schedules)
            else:
                # 按性别分组
                male_participants = [r for r in registrations if r.gender == 'male']
                female_participants = [r for r in registrations if r.gender == 'female']
                
                # 为男子组生成赛程
                if male_participants:
                    male_schedules = self._generate_heats(
                        db, sports_meet_id, event_id, male_participants,
                        schedule_date, current_time, "男子组", participants_per_heat, available_venue,
                        existing_schedules=existing_schedules  # 传入现有赛程列表
                    )
                    schedules.extend(male_schedules)
            
                    # 更新时间，为女子组预留时间
                    if male_schedules:
                        last_male_schedule = male_schedules[-1]
                        current_time = last_male_schedule.scheduled_time + timedelta(
                            minutes=last_male_schedule.estimated_duration or 30
                        )
                        # 使用更新后的 existing_schedules (包含刚才生成的男子组赛程)，不再重新查询
                        current_time, available_venue = self._find_next_available_time_and_venue(
                            current_time, existing_schedules, schedule_date, venue
                        )
                
                # 为女子组生成赛程
                if female_participants:
                    # 再次检查时间冲突，使用内存中最新的 existing_schedules
                    current_time, available_venue = self._find_next_available_time_and_venue(
                        current_time, existing_schedules, schedule_date, venue
                    )
                    
                    female_schedules = self._generate_heats(
                        db, sports_meet_id, event_id, female_participants,
                        schedule_date, current_time, "女子组", participants_per_heat, available_venue,
                        existing_schedules=existing_schedules  # 传入现有赛程列表
                    )
                    schedules.extend(female_schedules)
    
        # 统一提交事务
        if schedules:
            db.commit()
            # 刷新所有对象以获取ID
            for schedule in schedules:
                db.refresh(schedule)
                
        return schedules
    
    def _find_next_available_time_and_venue(
        self, 
        preferred_time: datetime, 
        existing_schedules: List[Schedule],
        schedule_date: date,
        preferred_venue: Optional[str] = None
    ) -> Tuple[datetime, str]:
        """找到下一个可用的时间槽和场地，避免与现有赛程冲突"""
        if not existing_schedules:
            return preferred_time, preferred_venue or "主赛场"
        
        # 按时间排序现有赛程
        sorted_schedules = sorted(existing_schedules, key=lambda x: x.scheduled_time)
        
        current_time = preferred_time
        available_venues = ["主赛场", "副赛场", "训练场A", "训练场B"]
        
        # 如果指定了首选场地，优先使用
        if preferred_venue and preferred_venue not in available_venues:
            available_venues.insert(0, preferred_venue)
        elif preferred_venue:
            # 将首选场地移到列表前面
            available_venues.remove(preferred_venue)
            available_venues.insert(0, preferred_venue)
        
        # 尝试找到可用的时间和场地组合
        for venue in available_venues:
            test_time = current_time
            has_conflict = True
            
            # 最多尝试调整10次时间
            for attempt in range(10):
                has_conflict = False
                
                for schedule in sorted_schedules:
                    if (schedule.scheduled_date != schedule_date or 
                        schedule.venue != venue):
                        continue
                        
                    schedule_start = schedule.scheduled_time
                    schedule_end = schedule_start + timedelta(
                        minutes=schedule.estimated_duration or 30
                    )
                    
                    test_end = test_time + timedelta(minutes=30)
                    
                    # 检查时间重叠
                    if (test_time < schedule_end and test_end > schedule_start):
                        has_conflict = True
                        # 调整到该赛程结束后
                        test_time = schedule_end + timedelta(minutes=5)
                        break
                
                if not has_conflict:
                    return test_time, venue
        
        # 如果所有场地都有冲突，返回最晚的时间和第一个场地
        latest_end_time = preferred_time
        for schedule in sorted_schedules:
            if schedule.scheduled_date == schedule_date:
                schedule_end = schedule.scheduled_time + timedelta(
                    minutes=schedule.estimated_duration or 30
                )
                if schedule_end > latest_end_time:
                    latest_end_time = schedule_end
        
        return latest_end_time + timedelta(minutes=5), available_venues[0]
    
    def _find_next_available_time(
        self, 
        preferred_time: datetime, 
        existing_schedules: List[Schedule],
        schedule_date: date
    ) -> datetime:
        """找到下一个可用的时间槽，避免与现有赛程冲突"""
        time_slot, _ = self._find_next_available_time_and_venue(
            preferred_time, existing_schedules, schedule_date
        )
        return time_slot
    
    def _generate_heats(
        self, 
        db: Session, 
        sports_meet_id: int, 
        event_id: int,
        participants: List[Registration],
        schedule_date: date,
        start_time: datetime,
        group_name: str,
        participants_per_heat: int,
        venue: str = "主赛场",
        existing_schedules: List[Schedule] = None
    ) -> List[Schedule]:
        """生成分组赛程"""
        schedules = []
        current_time = start_time
        
        # 如果没有传入现有赛程列表，则从数据库获取
        if existing_schedules is None:
            existing_schedules, _ = self.get_schedules(
                db=db,
                sports_meet_id=sports_meet_id,
                scheduled_date=schedule_date,
                limit=1000
            )
        
        # 获取该项目的编排规则
        max_per_class = 1
        event_obj = db.query(Event).filter(Event.id == event_id).first()
        if event_obj and event_obj.scheduling_rules:
            max_per_class = event_obj.scheduling_rules.get('max_per_class', 1)

        # 1. 按班级分组
        class_buckets = {}
        for p in participants:
            c = p.class_name or "Unknown"
            if c not in class_buckets:
                class_buckets[c] = []
            class_buckets[c].append(p)
            
        # 2. 按班级人数降序排序（优先处理大班级）
        sorted_classes = sorted(class_buckets.keys(), key=lambda k: len(class_buckets[k]), reverse=True)
        
        # 3. 分配到组
        heats_participants = [] # List[List[Registration]]
        
        for c in sorted_classes:
            students = class_buckets[c]
            for student in students:
                placed = False
                # 尝试放入现有组
                for heat in heats_participants:
                    if len(heat) < participants_per_heat:
                        # 检查该组是否已达到该班级人数上限
                        class_count_in_heat = sum(1 for s in heat if s.class_name == c)
                        
                        if class_count_in_heat < max_per_class:
                            heat.append(student)
                            placed = True
                            break
                # 如果无法放入现有组，创建新组
                if not placed:
                    heats_participants.append([student])
        
        # 4. 生成赛程对象
        for i, heat_participants in enumerate(heats_participants):
            heat_number = i + 1
            
            # 使用内存中的 existing_schedules 检查场地可用性
            available_time, available_venue = self._find_next_available_time_and_venue(
                current_time, existing_schedules, schedule_date, venue
            )
            
            lane_assignments = []
            for idx, p in enumerate(heat_participants):
                lane_assignments.append({
                    "lane": idx + 1,
                    "registration_id": p.id,  # 报名记录ID
                    "student_id": p.student_id,
                    "student_name": p.student_name,
                    "athlete_number": p.athlete_number,
                    "class_name": p.class_name,
                    "grade": p.grade,
                    "gender": p.gender
                })

            schedule_data = ScheduleCreate(
                sports_meet_id=sports_meet_id,
                event_id=event_id,
                round_name="预赛" if len(heats_participants) > 1 else "决赛",
                group_name=f"第{heat_number}组",
                heat_number=heat_number,
                scheduled_date=schedule_date,
                scheduled_time=available_time,
                estimated_duration=30,
                venue=available_venue,
                participants=[p.student_id for p in heat_participants],
                lane_assignments=lane_assignments
            )
            
            schedule = self.create_schedule(db, schedule_data, commit=False)
            schedules.append(schedule)
            
            # 将新创建的赛程加入到 existing_schedules
            existing_schedules.append(schedule)
            
            # 为下一个组预留时间
            current_time = available_time + timedelta(minutes=35)
        
        return schedules
    
    def _generate_team_heats(
        self, 
        db: Session, 
        sports_meet_id: int, 
        event_id: int,
        participants: List[Registration],
        schedule_date: date,
        start_time: datetime,
        group_name: str,
        teams_per_heat: int,
        venue: str = "主赛场",
        existing_schedules: List[Schedule] = None
    ) -> List[Schedule]:
        """生成团队项目赛程（按班级/队伍分组）"""
        schedules = []
        current_time = start_time
        
        # 如果没有传入现有赛程列表，则从数据库获取
        if existing_schedules is None:
            existing_schedules, _ = self.get_schedules(
                db=db,
                sports_meet_id=sports_meet_id,
                scheduled_date=schedule_date,
                limit=1000
            )
        
        # 1. 按班级/队伍分组
        class_buckets = {}
        for p in participants:
            c = p.class_name or "Unknown"
            if c not in class_buckets:
                class_buckets[c] = []
            class_buckets[c].append(p)
            
        # 2. 获取所有参赛队伍（班级）
        teams = list(class_buckets.keys())
        # 可以按班级名称或者年级排序
        teams.sort()
        
        # 3. 分配到组
        # teams_per_heat 代表每组有多少个队（多少个道次）
        # 将队伍分块
        team_chunks = [teams[i:i + teams_per_heat] for i in range(0, len(teams), teams_per_heat)]
        
        for i, chunk_teams in enumerate(team_chunks):
            heat_number = i + 1
            
            # 查找可用时间和场地
            available_time, available_venue = self._find_next_available_time_and_venue(
                current_time, existing_schedules, schedule_date, venue
            )
            
            # 收集该组所有参赛学生
            heat_participants_list = []
            lane_assignments = []
            
            for lane_idx, team_name in enumerate(chunk_teams):
                team_members = class_buckets[team_name]
                heat_participants_list.extend(team_members)
                
                # 分配道次 - 这里道次对应一个班级所有学生
                lane_assignments.append({
                    "lane": lane_idx + 1,
                    "class_name": team_name,
                    "student_count": len(team_members),
                    "students": [
                        {
                            "registration_id": p.id,  # 报名记录ID
                            "id": p.student_id, 
                            "student_id": p.student_id,
                            "name": p.student_name,
                            "number": p.athlete_number
                        } for p in team_members
                    ]
                })

            participant_ids = [p.id for p in heat_participants_list]
            
            schedule_data = ScheduleCreate(
                sports_meet_id=sports_meet_id,
                event_id=event_id,
                round_name="预赛", # 默认为预赛
                group_name=group_name,
                heat_number=heat_number,
                scheduled_date=schedule_date,
                scheduled_time=available_time,
                estimated_duration=30, # 默认30分钟
                venue=available_venue,
                ticket_count=0,
                status=ScheduleStatusEnum.scheduled,
                participants=participant_ids, 
                participant_count=len(participant_ids),
                lane_assignments=lane_assignments
            )
            
            schedule = self.create_schedule(db, schedule_data, commit=False)
            schedules.append(schedule)
            
            # 将新创建的赛程加入到 existing_schedules
            existing_schedules.append(schedule)
            
            # 为下一个组预留时间
            current_time = available_time + timedelta(minutes=35)
            
        return schedules

    def generate_next_round(
        self,
        db: Session,
        event_id: int,
        round_name: str,
        participant_limit: int,
        scheduled_date: date,
        scheduled_time: datetime,
        venue: str,
        qualification_rule: str = "rank", # rank (Q), time (q)
    ) -> Schedule:
        """
        生成下一轮赛程 (如决赛)
        :param participant_limit: 晋级人数
        :param qualification_rule: 晋级规则 (目前主要支持按名次晋级)
        """
        # 1. 获取该项目所有已完成的成绩，按排名排序
        # 排除已淘汰、犯规的
        results = db.query(Result).filter(
            Result.event_id == event_id,
            Result.rank.isnot(None),
            Result.is_disqualified == False
        ).order_by(Result.rank.asc()).limit(participant_limit).all()
        
        if not results:
            return None
            
        qualifiers = []
        for r in results:
             qualifiers.append({
                 "registration_id": r.registration_id,  # 报名记录ID
                 "student_id": r.student_id,
                 "student_name": r.student_name,
                 "athlete_number": r.athlete_number,
                 "rank": r.rank,
                 "prev_performance": r.performance,
                 "grade": r.registration.grade if r.registration else "",
                 "gender": r.registration.gender if r.registration else ""
             })
             
        # 2. 生成道次分配 (蛇形编排或随机，这里简化为按排名顺序分配道次1-N)
        # 更好的做法是中间道次给第一名 (e.g. 4, 5, 3, 6, 2, 7, 1, 8)
        # 假设8条跑道
        lane_priority = [4, 5, 3, 6, 2, 7, 1, 8]
        lane_assignments = []
        
        for i, q in enumerate(qualifiers):
            lane = lane_priority[i] if i < len(lane_priority) else i + 1
            lane_assignments.append({
                "lane": lane,
                "registration_id": q["registration_id"],  # 报名记录ID
                "student_id": q["student_id"],
                "student_name": q["student_name"],
                "athlete_number": q["athlete_number"],
                "qualification_rank": q["rank"]
            })
            
        participant_ids = [q["student_id"] for q in qualifiers]
        
        # 3. 创建赛程
        schedule_data = ScheduleCreate(
            sports_meet_id=results[0].sports_meet_id,
            event_id=event_id,
            round_name=round_name, # "决赛"
            group_name="决1组",
            heat_number=1,
            scheduled_date=scheduled_date,
            scheduled_time=scheduled_time,
            estimated_duration=30,
            venue=venue,
            participants=participant_ids,
            lane_assignments=lane_assignments,
            participant_count=len(participant_ids)
        )
        
        schedule = self.create_schedule(db, schedule_data)
        return schedule

class ResultCRUD:
    """成绩CRUD操作"""
    
    def get_result(self, db: Session, result_id: int) -> Optional[Result]:
        """根据ID获取成绩记录"""
        return db.query(Result).filter(Result.id == result_id).first()
    
    def get_results(
        self,
        db: Session,
        sports_meet_id: Optional[int] = None,
        event_id: Optional[int] = None,
        schedule_id: Optional[int] = None,
        student_id: Optional[int] = None,
        is_final: Optional[bool] = None,
        status: Optional[str] = None,
        skip: int = 0,
        limit: int = 100
    ) -> Tuple[List[Result], int]:
        """获取成绩记录列表"""
        query = db.query(Result).options(joinedload(Result.registration))
        
        # 应用过滤条件
        if sports_meet_id:
            query = query.filter(Result.sports_meet_id == sports_meet_id)
        if event_id:
            query = query.filter(Result.event_id == event_id)
        if schedule_id:
            query = query.filter(Result.schedule_id == schedule_id)
        if student_id:
            query = query.filter(Result.student_id == student_id)
        if is_final is not None:
            query = query.filter(Result.is_final == is_final)
        if status:
            query = query.filter(Result.status == status)
        
        total = query.count()
        results = query.order_by(Result.rank.asc().nullslast(), desc(Result.recorded_time)).offset(skip).limit(limit).all()
        
        return results, total
    
    def create_result(self, db: Session, result: ResultCreate, recorded_by: str) -> Result:
        """创建成绩记录"""
        db_result = Result(
            **result.model_dump(),
            recorded_by=recorded_by
        )
        
        db.add(db_result)
        db.commit()
        db.refresh(db_result)
        return db_result
    
    def update_result(
        self, 
        db: Session, 
        result_id: int, 
        result_update: ResultUpdate,
        verified_by: Optional[str] = None
    ) -> Optional[Result]:
        """更新成绩记录"""
        db_result = self.get_result(db, result_id)
        if not db_result:
            return None
        
        update_data = result_update.model_dump(exclude_unset=True, exclude_none=True)
        
        # 如果验证成绩，记录验证信息
        if 'verified' in update_data and update_data['verified'] and verified_by:
            update_data['verified_by'] = verified_by
            update_data['verified_time'] = datetime.now()
        
        for field, value in update_data.items():
            setattr(db_result, field, value)
        
        db.commit()
        db.refresh(db_result)
        return db_result
    
    def delete_result(self, db: Session, result_id: int) -> bool:
        """删除成绩记录"""
        db_result = self.get_result(db, result_id)
        if not db_result:
            return False
        
        db.delete(db_result)
        db.commit()
        return True
    
    def calculate_rankings(self, db: Session, event_id: int, schedule_id: Optional[int] = None):
        """
        计算排名和积分
        - 支持并列排名 (1, 2, 2, 4)
        - 根据项目类型自动判断排序方向 (时间:ASC, 距离/分数:DESC)
        - 从运动会配置读取积分规则
        - 支持接力/团体项目倍数
        - 支持参与分
        """
        query = db.query(Result).filter(
            Result.event_id == event_id,
            Result.is_final == True,
            Result.is_disqualified == False,
            Result.performance_value.isnot(None)
        )
        
        if schedule_id:
            query = query.filter(Result.schedule_id == schedule_id)
        
        # 获取项目信息判断排序方式
        event = db.query(Event).filter(Event.id == event_id).first()
        if not event:
            return
        
        # 获取运动会配置中的积分规则
        meet = db.query(SportsMeet).filter(SportsMeet.id == event.sports_meet_id).first()
        scoring_config = self._get_scoring_config(meet)
        
        # 判断排序方向
        # 时间类单位 -> 升序 (数值越小越好)
        # 距离/分数类 -> 降序 (数值越大越好)
        unit = None
        if event.scoring_rules and isinstance(event.scoring_rules, dict):
            unit = event.scoring_rules.get('unit')
            
        if not unit:
            first_result = query.first()
            if first_result:
                unit = first_result.performance_unit
        
        time_units = ['秒', 's', '分', 'min', 'h', '小时', '"', 'Run']
        is_asc = any(u in (unit or '') for u in time_units) or \
                 any(k in event.name for k in ['跑', '跨栏', '竞走'])
        
        if is_asc:
            results = query.order_by(asc(Result.performance_value)).all()
        else:
            results = query.order_by(desc(Result.performance_value)).all()
        
        # 构建积分映射
        point_map = self._build_point_map(event, scoring_config)
        
        # 计算项目类型倍数
        multiplier = self._get_event_multiplier(event, scoring_config)
        
        # 参与分
        participation_points = scoring_config.get('participation_points', 0.0)
        
        # 更新排名 (处理并列)
        current_rank = 1
        previous_value = None
        gap = 0 
        
        for i, result in enumerate(results):
            value = result.performance_value
            
            if previous_value is not None:
                if abs(value - previous_value) < 0.0001:  # 浮点数相等判断
                    # 并列，排名不变，gap+1
                    gap += 1
                else:
                    # 数值不同，排名跳过gap
                    current_rank += 1 + gap
                    gap = 0
            
            result.rank = current_rank
            # 计算积分（基础积分 × 项目类型倍数 + 参与分）
            base_points = point_map.get(current_rank, 0.0)
            result.points = round(base_points * multiplier + participation_points, 2)
            
            previous_value = value
            
        db.commit()
    
    def _get_scoring_config(self, meet: Optional[SportsMeet]) -> Dict[str, Any]:
        """获取运动会的积分配置，如果没有则返回默认配置"""
        default_config = {
            'enabled': True,
            'point_system': 'standard_8',
            'individual_points': [9.0, 7.0, 6.0, 5.0, 4.0, 3.0, 2.0, 1.0],
            'relay_multiplier': 1.5,
            'team_event_multiplier': 2.0,
            'participation_points': 0.0
        }
        
        if not meet or not meet.rules:
            return default_config
            
        team_scoring = meet.rules.get('teamScoring', {})
        if not team_scoring:
            return default_config
            
        # 合并配置，用户配置优先
        config = {**default_config, **team_scoring}
        return config
    
    def _build_point_map(self, event: Event, scoring_config: Dict[str, Any]) -> Dict[int, float]:
        """
        构建积分映射表
        优先级：项目配置 > 运动会配置 > 默认配置
        """
        # 1. 先检查项目是否有自定义积分规则
        if event.scoring_rules and isinstance(event.scoring_rules, dict):
            if 'points' in event.scoring_rules:
                try:
                    custom_points = event.scoring_rules['points']
                    # 兼容 {"1": 9} 格式
                    return {int(k): float(v) for k, v in custom_points.items()}
                except Exception:
                    pass  # 格式错误则使用运动会配置
        
        # 2. 使用运动会配置的积分数组
        individual_points = scoring_config.get('individual_points', [9.0, 7.0, 6.0, 5.0, 4.0, 3.0, 2.0, 1.0])
        return {i + 1: float(p) for i, p in enumerate(individual_points)}
    
    def _get_event_multiplier(self, event: Event, scoring_config: Dict[str, Any]) -> float:
        """根据项目类型获取积分倍数"""
        if event.event_type == EventTypeEnum.relay:
            return scoring_config.get('relay_multiplier', 1.5)
        elif event.event_type == EventTypeEnum.team:
            return scoring_config.get('team_event_multiplier', 2.0)
        else:
            return 1.0

    
    def get_event_rankings(
        self, 
        db: Session, 
        event_id: int, 
        gender: Optional[str] = None,
        limit: int = 10
    ) -> List[Result]:
        """获取项目排名"""
        query = db.query(Result).filter(
            Result.event_id == event_id,
            Result.is_final == True,
            Result.is_disqualified == False,
            Result.rank.isnot(None)
        )
        
        if gender:
            # 通过关联查询获取学生性别信息
            from models import Student
            query = query.join(Student).filter(Student.gender == gender)
        
        return query.order_by(asc(Result.rank)).limit(limit).all()

class RefereeCRUD:
    """裁判员CRUD操作"""
    
    def get_referee(self, db: Session, referee_id: int) -> Optional[Referee]:
        """根据ID获取裁判员"""
        return db.query(Referee).filter(Referee.id == referee_id).first()
    
    def get_referees(self, db: Session, sports_meet_id: int, skip: int = 0, limit: int = 100) -> List[Referee]:
        """获取裁判员列表"""
        return db.query(Referee).filter(Referee.sports_meet_id == sports_meet_id).offset(skip).limit(limit).all()
        
    def create_referee(self, db: Session, referee: RefereeCreate) -> Referee:
        """创建裁判员"""
        db_referee = Referee(**referee.model_dump())
        db.add(db_referee)
        db.commit()
        db.refresh(db_referee)
        return db_referee
    
    def update_referee(self, db: Session, referee_id: int, referee_update: RefereeUpdate) -> Optional[Referee]:
        """更新裁判员"""
        db_referee = self.get_referee(db, referee_id)
        if not db_referee:
            return None
        
        update_data = referee_update.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_referee, field, value)
        
        db.commit()
        db.refresh(db_referee)
        return db_referee
        
    def delete_referee(self, db: Session, referee_id: int) -> bool:
        """删除裁判员"""
        db_referee = self.get_referee(db, referee_id)
        if not db_referee:
            return False
            
        db.delete(db_referee)
        db.commit()
        return True

# 实例化操作类
sports_meet_crud = SportsMeetCRUD()
venue_crud = VenueCRUD()
event_crud = EventCRUD()
registration_crud = RegistrationCRUD()
schedule_crud = ScheduleCRUD()
result_crud = ResultCRUD()
referee_crud = RefereeCRUD()