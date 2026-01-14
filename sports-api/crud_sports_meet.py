# 体育教学辅助系统 - 运动会系统数据库操作层 (CRUD)

from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, func, desc, asc
from typing import Optional, List, Dict, Any, Tuple
from datetime import datetime, date, timedelta
import json

from models_sports_meet import (
    SportsMeet, Event, Registration, Schedule, Result, SportsMeetRecord
)
from schemas_sports_meet import (
    SportsMeetCreate, SportsMeetUpdate, EventCreate, EventUpdate,
    RegistrationCreate, RegistrationUpdate, ScheduleCreate, ScheduleUpdate,
    ResultCreate, ResultUpdate, SportsMeetStatusEnum, RegistrationStatusEnum,
    ScheduleStatusEnum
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
            created_by=created_by,
            status=SportsMeetStatusEnum.planning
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
        
        # 更新报名总数
        total_registrations = db.query(Registration).filter(
            Registration.sports_meet_id == sports_meet_id,
            Registration.status == RegistrationStatusEnum.approved
        ).count()
        
        db_sports_meet.total_events = total_events
        db_sports_meet.total_registrations = total_registrations
        
        db.commit()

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
        
        db.delete(db_event)
        db.commit()
        
        # 更新运动会统计
        sports_meet_crud.update_sports_meet_statistics(db, sports_meet_id)
        
        return True
    
    def update_event_registration_count(self, db: Session, event_id: int):
        """更新项目报名人数"""
        db_event = self.get_event(db, event_id)
        if not db_event:
            return
        
        registration_count = db.query(Registration).filter(
            Registration.event_id == event_id,
            Registration.status == RegistrationStatusEnum.approved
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
        query = db.query(Schedule)
        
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
    
    def create_schedule(self, db: Session, schedule: ScheduleCreate) -> Schedule:
        """创建赛程"""
        db_schedule = Schedule(**schedule.model_dump())
        
        # 设置参赛人数
        if schedule.participants:
            db_schedule.participant_count = len(schedule.participants)
        
        db.add(db_schedule)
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
        
        # 按性别分组
        male_participants = [r for r in registrations if r.gender == 'male']
        female_participants = [r for r in registrations if r.gender == 'female']
        
        schedules = []
        
        # 获取当天已有的赛程，用于避免时间冲突
        existing_schedules, _ = self.get_schedules(
            db=db,
            sports_meet_id=sports_meet_id,
            scheduled_date=schedule_date,
            limit=1000
        )
        
        # 计算下一个可用的时间槽和场地
        current_time, available_venue = self._find_next_available_time_and_venue(
            start_time, existing_schedules, schedule_date, venue
        )
        
        # 为男子组生成赛程
        if male_participants:
            male_schedules = self._generate_heats(
                db, sports_meet_id, event_id, male_participants,
                schedule_date, current_time, "男子组", participants_per_heat, available_venue
            )
            schedules.extend(male_schedules)
            
            # 更新时间，为女子组预留时间
            if male_schedules:
                last_male_schedule = male_schedules[-1]
                current_time = last_male_schedule.scheduled_time + timedelta(
                    minutes=last_male_schedule.estimated_duration or 30
                )
                # 重新获取可用场地
                existing_schedules, _ = self.get_schedules(
                    db=db,
                    sports_meet_id=sports_meet_id,
                    scheduled_date=schedule_date,
                    limit=1000
                )
                current_time, available_venue = self._find_next_available_time_and_venue(
                    current_time, existing_schedules, schedule_date, venue
                )
        
        # 为女子组生成赛程
        if female_participants:
            # 再次检查时间冲突，因为可能有其他赛程在此期间创建
            existing_schedules, _ = self.get_schedules(
                db=db,
                sports_meet_id=sports_meet_id,
                scheduled_date=schedule_date,
                limit=1000
            )
            
            current_time, available_venue = self._find_next_available_time_and_venue(
                current_time, existing_schedules, schedule_date, venue
            )
            
            female_schedules = self._generate_heats(
                db, sports_meet_id, event_id, female_participants,
                schedule_date, current_time, "女子组", participants_per_heat, available_venue
            )
            schedules.extend(female_schedules)
        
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
        venue: str = "主赛场"
    ) -> List[Schedule]:
        """生成分组赛程"""
        schedules = []
        current_time = start_time
        
        # 按参赛人数分组
        for i in range(0, len(participants), participants_per_heat):
            heat_participants = participants[i:i + participants_per_heat]
            heat_number = (i // participants_per_heat) + 1
            
            # 为每个组别检查场地可用性
            existing_schedules, _ = self.get_schedules(
                db=db,
                sports_meet_id=sports_meet_id,
                scheduled_date=schedule_date,
                limit=1000
            )
            
            # 找到可用的时间和场地
            available_time, available_venue = self._find_next_available_time_and_venue(
                current_time, existing_schedules, schedule_date, venue
            )
            
            schedule_data = ScheduleCreate(
                sports_meet_id=sports_meet_id,
                event_id=event_id,
                round_name="预赛" if len(participants) > participants_per_heat else "决赛",
                group_name=group_name,
                heat_number=heat_number,
                scheduled_date=schedule_date,
                scheduled_time=available_time,
                estimated_duration=30,
                venue=available_venue,
                participants=[p.student_id for p in heat_participants]
            )
            
            schedule = self.create_schedule(db, schedule_data)
            schedules.append(schedule)
            
            # 为下一个组预留时间（30分钟比赛时间 + 5分钟缓冲）
            current_time = available_time + timedelta(minutes=35)
        
        return schedules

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
        skip: int = 0,
        limit: int = 100
    ) -> Tuple[List[Result], int]:
        """获取成绩记录列表"""
        query = db.query(Result)
        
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
        """计算排名"""
        query = db.query(Result).filter(
            Result.event_id == event_id,
            Result.is_final == True,
            Result.is_disqualified == False,
            Result.performance_value.isnot(None)
        )
        
        if schedule_id:
            query = query.filter(Result.schedule_id == schedule_id)
        
        # 获取项目信息判断排序方式（时间类项目升序，距离/分数类项目降序）
        event = db.query(Event).filter(Event.id == event_id).first()
        if not event:
            return
        
        # 简化判断：包含"跑"、"米"的项目按时间升序，其他按成绩降序
        is_time_event = any(keyword in event.name for keyword in ['跑', '米', '秒'])
        
        if is_time_event:
            results = query.order_by(asc(Result.performance_value)).all()
        else:
            results = query.order_by(desc(Result.performance_value)).all()
        
        # 更新排名
        for rank, result in enumerate(results, 1):
            result.rank = rank
        
        db.commit()
    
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

# 创建CRUD实例
sports_meet_crud = SportsMeetCRUD()
event_crud = EventCRUD()
registration_crud = RegistrationCRUD()
schedule_crud = ScheduleCRUD()
result_crud = ResultCRUD()