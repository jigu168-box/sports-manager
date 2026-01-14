# 体育教学辅助系统 - 运动会报表API
# 实现运动会报表生成、导出和证书功能

from fastapi import APIRouter, Depends, HTTPException, Query, BackgroundTasks
from sqlalchemy.orm import Session
from typing import Optional, List, Dict, Any
from datetime import datetime, date
import io
import json

from database import get_db
from auth import get_current_user
from models import User
from crud_sports_meet import (
    sports_meet_crud, event_crud, registration_crud, 
    schedule_crud, result_crud
)
from schemas_sports_meet import SuccessResponse

router = APIRouter()

# 报表生成端点
@router.get("/sports-meet/{sports_meet_id}/report", response_model=Dict[str, Any])
async def generate_sports_meet_report(
    sports_meet_id: int,
    report_type: str = Query(..., description="报表类型: summary/detailed/results/statistics"),
    format: str = Query("json", description="导出格式: json/excel/pdf/csv"),
    include_events: Optional[List[int]] = Query(None, description="包含的项目ID列表"),
    include_grades: Optional[List[str]] = Query(None, description="包含的年级列表"),
    include_genders: Optional[List[str]] = Query(None, description="包含的性别列表"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """生成运动会报表"""
    
    # 验证运动会是否存在
    sports_meet = sports_meet_crud.get_sports_meet(db, sports_meet_id)
    if not sports_meet:
        raise HTTPException(status_code=404, detail="运动会不存在")
    
    try:
        # 根据报表类型生成不同的报表
        if report_type == "summary":
            report_data = await _generate_summary_report(
                db, sports_meet_id, include_events, include_grades, include_genders
            )
        elif report_type == "detailed":
            report_data = await _generate_detailed_report(
                db, sports_meet_id, include_events, include_grades, include_genders
            )
        elif report_type == "results":
            report_data = await _generate_results_report(
                db, sports_meet_id, include_events, include_grades, include_genders
            )
        elif report_type == "statistics":
            report_data = await _generate_statistics_report(
                db, sports_meet_id, include_events, include_grades, include_genders
            )
        else:
            raise HTTPException(status_code=400, detail="不支持的报表类型")
        
        # 根据格式返回数据
        if format == "json":
            return {
                "sports_meet_id": sports_meet_id,
                "sports_meet_name": sports_meet.name,
                "report_type": report_type,
                "generated_at": datetime.now().isoformat(),
                "data": report_data,
                "summary": {
                    "total_events": len(report_data.get("events", [])),
                    "total_participants": report_data.get("total_participants", 0),
                    "completion_rate": report_data.get("completion_rate", 0)
                }
            }
        else:
            # 生成文件下载链接
            file_name = f"{sports_meet.name}_{report_type}_report.{format}"
            return {
                "message": f"{format.upper()}报表生成成功",
                "download_url": f"/api/v2/sports/reports/download/{sports_meet_id}",
                "file_name": file_name,
                "data": report_data
            }
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"报表生成失败: {str(e)}")

@router.get("/sports-meet/{sports_meet_id}/certificates", response_model=List[Dict[str, Any]])
async def generate_certificates(
    sports_meet_id: int,
    event_ids: Optional[List[int]] = Query(None, description="项目ID列表"),
    top_n: int = Query(3, description="前N名获得证书"),
    template_type: str = Query("standard", description="证书模板类型"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """生成获奖证书数据"""
    
    # 验证运动会是否存在
    sports_meet = sports_meet_crud.get_sports_meet(db, sports_meet_id)
    if not sports_meet:
        raise HTTPException(status_code=404, detail="运动会不存在")
    
    try:
        certificates = []
        
        # 获取项目列表
        if event_ids:
            events = [event_crud.get_event(db, event_id) for event_id in event_ids]
            events = [e for e in events if e is not None]
        else:
            events, _ = event_crud.get_events(db, sports_meet_id=sports_meet_id, limit=1000)
        
        # 为每个项目生成证书
        for event in events:
            # 获取前N名成绩
            top_results = result_crud.get_event_rankings(db, event.id, limit=top_n)
            
            for result in top_results:
                if result.rank and result.rank <= top_n:
                    certificate_data = {
                        "student_name": result.student_name,
                        "event_name": event.name,
                        "performance": result.performance or str(result.performance_value),
                        "rank": result.rank,
                        "sports_meet_name": sports_meet.name,
                        "date": sports_meet.end_date.isoformat(),
                        "template_type": template_type,
                        "certificate_id": f"SM{sports_meet_id}E{event.id}S{result.student_id}",
                        "award_level": _get_award_level(result.rank)
                    }
                    certificates.append(certificate_data)
        
        return certificates
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"证书生成失败: {str(e)}")

@router.get("/sports-meet/{sports_meet_id}/export", response_model=Dict[str, Any])
async def export_sports_meet_data(
    sports_meet_id: int,
    export_type: str = Query(..., description="导出类型: all/registrations/results/schedules"),
    format: str = Query("excel", description="导出格式: excel/csv/json"),
    include_personal_info: bool = Query(True, description="是否包含个人信息"),
    background_tasks: BackgroundTasks = BackgroundTasks(),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """导出运动会数据"""
    
    # 验证运动会是否存在
    sports_meet = sports_meet_crud.get_sports_meet(db, sports_meet_id)
    if not sports_meet:
        raise HTTPException(status_code=404, detail="运动会不存在")
    
    try:
        # 收集导出数据
        export_data = {}
        
        if export_type in ["all", "registrations"]:
            registrations, _ = registration_crud.get_registrations(
                db, sports_meet_id=sports_meet_id, limit=10000
            )
            export_data["registrations"] = [
                _format_registration_for_export(reg, include_personal_info) 
                for reg in registrations
            ]
        
        if export_type in ["all", "results"]:
            results, _ = result_crud.get_results(
                db, sports_meet_id=sports_meet_id, limit=10000
            )
            export_data["results"] = [
                _format_result_for_export(result, include_personal_info) 
                for result in results
            ]
        
        if export_type in ["all", "schedules"]:
            schedules, _ = schedule_crud.get_schedules(
                db, sports_meet_id=sports_meet_id, limit=10000
            )
            export_data["schedules"] = [
                _format_schedule_for_export(schedule) 
                for schedule in schedules
            ]
        
        # 生成文件
        if format == "json":
            return {
                "message": "数据导出成功",
                "data": export_data,
                "export_info": {
                    "sports_meet_name": sports_meet.name,
                    "export_type": export_type,
                    "exported_at": datetime.now().isoformat(),
                    "record_count": sum(len(v) for v in export_data.values())
                }
            }
        else:
            # 异步生成文件
            file_name = f"{sports_meet.name}_{export_type}_export.{format}"
            background_tasks.add_task(
                _generate_export_file, 
                sports_meet, export_data, format, file_name
            )
            
            return {
                "message": f"{format.upper()}文件生成中，请稍后下载",
                "download_url": f"/api/v2/sports/reports/download/{sports_meet_id}",
                "file_name": file_name,
                "status": "processing"
            }
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"数据导出失败: {str(e)}")

@router.get("/statistics/overview", response_model=Dict[str, Any])
async def get_sports_meet_statistics_overview(
    start_date: Optional[date] = Query(None, description="开始日期"),
    end_date: Optional[date] = Query(None, description="结束日期"),
    school_id: Optional[int] = Query(None, description="学校ID"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """获取运动会统计概览"""
    
    try:
        # 获取运动会列表
        sports_meets, total_meets = sports_meet_crud.get_sports_meets(
            db=db,
            school_id=school_id,
            start_date=start_date,
            end_date=end_date,
            limit=1000
        )
        
        # 计算统计数据
        total_events = 0
        total_registrations = 0
        total_participants = set()
        event_popularity = {}
        grade_participation = {}
        gender_participation = {"male": 0, "female": 0}
        
        for meet in sports_meets:
            total_events += meet.total_events
            total_registrations += meet.total_registrations
            
            # 获取该运动会的详细数据
            registrations, _ = registration_crud.get_registrations(
                db, sports_meet_id=meet.id, limit=10000
            )
            
            for reg in registrations:
                total_participants.add(reg.student_id)
                
                # 统计年级参与度
                if reg.grade:
                    grade_participation[reg.grade] = grade_participation.get(reg.grade, 0) + 1
                
                # 统计性别参与度
                if reg.gender in gender_participation:
                    gender_participation[reg.gender] += 1
                
                # 统计项目热度
                event = event_crud.get_event(db, reg.event_id)
                if event:
                    event_popularity[event.name] = event_popularity.get(event.name, 0) + 1
        
        # 计算完成率
        completion_rate = 0
        if total_registrations > 0:
            completed_results, _ = result_crud.get_results(db, limit=10000)
            completion_rate = len(completed_results) / total_registrations * 100
        
        # 获取热门项目（前10）
        popular_events = sorted(
            event_popularity.items(), 
            key=lambda x: x[1], 
            reverse=True
        )[:10]
        
        return {
            "overview": {
                "total_meets": total_meets,
                "active_meets": len([m for m in sports_meets if m.status == "ongoing"]),
                "total_events": total_events,
                "total_registrations": total_registrations,
                "total_participants": len(total_participants),
                "completion_rate": round(completion_rate, 2)
            },
            "popular_events": [
                {"name": name, "registrations": count} 
                for name, count in popular_events
            ],
            "participation_by_grade": grade_participation,
            "participation_by_gender": gender_participation,
            "period": {
                "start_date": start_date.isoformat() if start_date else None,
                "end_date": end_date.isoformat() if end_date else None
            }
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"统计数据获取失败: {str(e)}")

# 辅助函数
async def _generate_summary_report(
    db: Session, 
    sports_meet_id: int, 
    include_events: Optional[List[int]] = None,
    include_grades: Optional[List[str]] = None,
    include_genders: Optional[List[str]] = None
) -> Dict[str, Any]:
    """生成运动会概要报表"""
    
    # 获取运动会基本信息
    sports_meet = sports_meet_crud.get_sports_meet(db, sports_meet_id)
    
    # 获取项目列表
    events, _ = event_crud.get_events(db, sports_meet_id=sports_meet_id, limit=1000)
    if include_events:
        events = [e for e in events if e.id in include_events]
    
    # 获取报名统计
    registrations, _ = registration_crud.get_registrations(
        db, sports_meet_id=sports_meet_id, limit=10000
    )
    
    # 应用过滤条件
    if include_grades:
        registrations = [r for r in registrations if r.grade in include_grades]
    if include_genders:
        registrations = [r for r in registrations if r.gender in include_genders]
    
    # 统计数据
    total_participants = len(set(r.student_id for r in registrations))
    
    event_stats = []
    for event in events:
        event_registrations = [r for r in registrations if r.event_id == event.id]
        event_results, _ = result_crud.get_results(db, event_id=event.id, limit=1000)
        
        event_stats.append({
            "event_id": event.id,
            "event_name": event.name,
            "category": event.category,
            "registrations": len(event_registrations),
            "completed": len(event_results),
            "completion_rate": len(event_results) / len(event_registrations) * 100 if event_registrations else 0
        })
    
    return {
        "sports_meet_info": {
            "id": sports_meet.id,
            "name": sports_meet.name,
            "start_date": sports_meet.start_date.isoformat(),
            "end_date": sports_meet.end_date.isoformat(),
            "status": sports_meet.status
        },
        "summary_statistics": {
            "total_events": len(events),
            "total_registrations": len(registrations),
            "total_participants": total_participants,
            "completion_rate": sum(e["completion_rate"] for e in event_stats) / len(event_stats) if event_stats else 0
        },
        "events": event_stats
    }

async def _generate_detailed_report(
    db: Session, 
    sports_meet_id: int, 
    include_events: Optional[List[int]] = None,
    include_grades: Optional[List[str]] = None,
    include_genders: Optional[List[str]] = None
) -> Dict[str, Any]:
    """生成运动会详细报表"""
    
    # 获取基础概要数据
    summary_data = await _generate_summary_report(
        db, sports_meet_id, include_events, include_grades, include_genders
    )
    
    # 获取详细的项目和成绩数据
    events, _ = event_crud.get_events(db, sports_meet_id=sports_meet_id, limit=1000)
    if include_events:
        events = [e for e in events if e.id in include_events]
    
    detailed_events = []
    for event in events:
        # 获取项目的所有报名和成绩
        registrations, _ = registration_crud.get_registrations(
            db, event_id=event.id, limit=1000
        )
        results, _ = result_crud.get_results(db, event_id=event.id, limit=1000)
        
        # 应用过滤条件
        if include_grades:
            registrations = [r for r in registrations if r.grade in include_grades]
            results = [r for r in results if any(reg.student_id == r.student_id and reg.grade in include_grades for reg in registrations)]
        if include_genders:
            registrations = [r for r in registrations if r.gender in include_genders]
            results = [r for r in results if any(reg.student_id == r.student_id and reg.gender in include_genders for reg in registrations)]
        
        # 统计各年级参与情况
        grade_stats = {}
        for reg in registrations:
            if reg.grade:
                grade_stats[reg.grade] = grade_stats.get(reg.grade, 0) + 1
        
        # 获取前三名成绩
        top_results = sorted(
            [r for r in results if r.rank], 
            key=lambda x: x.rank
        )[:3]
        
        detailed_events.append({
            "event_info": {
                "id": event.id,
                "name": event.name,
                "category": event.category,
                "event_type": event.event_type,
                "description": event.description
            },
            "participation": {
                "total_registrations": len(registrations),
                "by_grade": grade_stats,
                "by_gender": {
                    "male": len([r for r in registrations if r.gender == "male"]),
                    "female": len([r for r in registrations if r.gender == "female"])
                }
            },
            "results": {
                "total_results": len(results),
                "top_performers": [
                    {
                        "rank": r.rank,
                        "student_name": r.student_name,
                        "performance": r.performance,
                        "class_name": next((reg.class_name for reg in registrations if reg.student_id == r.student_id), "")
                    }
                    for r in top_results
                ]
            }
        })
    
    return {
        **summary_data,
        "detailed_events": detailed_events
    }
async def _generate_results_report(
    db: Session, 
    sports_meet_id: int, 
    include_events: Optional[List[int]] = None,
    include_grades: Optional[List[str]] = None,
    include_genders: Optional[List[str]] = None
) -> Dict[str, Any]:
    """生成成绩报表"""
    
    # 获取所有成绩数据
    results, _ = result_crud.get_results(db, sports_meet_id=sports_meet_id, limit=10000)
    
    # 获取相关的报名信息用于过滤
    registrations, _ = registration_crud.get_registrations(
        db, sports_meet_id=sports_meet_id, limit=10000
    )
    
    # 创建学生ID到报名信息的映射
    student_reg_map = {reg.student_id: reg for reg in registrations}
    
    # 应用过滤条件
    filtered_results = []
    for result in results:
        reg = student_reg_map.get(result.student_id)
        if not reg:
            continue
            
        if include_events and result.event_id not in include_events:
            continue
        if include_grades and reg.grade not in include_grades:
            continue
        if include_genders and reg.gender not in include_genders:
            continue
            
        filtered_results.append(result)
    
    # 按项目分组成绩
    results_by_event = {}
    for result in filtered_results:
        event_id = result.event_id
        if event_id not in results_by_event:
            event = event_crud.get_event(db, event_id)
            results_by_event[event_id] = {
                "event_name": event.name if event else f"项目{event_id}",
                "results": []
            }
        
        reg = student_reg_map.get(result.student_id)
        results_by_event[event_id]["results"].append({
            "rank": result.rank,
            "student_name": result.student_name,
            "class_name": reg.class_name if reg else "",
            "grade": reg.grade if reg else "",
            "performance": result.performance,
            "performance_value": result.performance_value,
            "points": result.points,
            "is_record": result.is_record
        })
    
    # 排序成绩
    for event_data in results_by_event.values():
        event_data["results"].sort(key=lambda x: x["rank"] or 999)
    
    return {
        "total_results": len(filtered_results),
        "events_count": len(results_by_event),
        "results_by_event": results_by_event,
        "records": [
            {
                "event_name": results_by_event[r.event_id]["event_name"],
                "student_name": r.student_name,
                "performance": r.performance
            }
            for r in filtered_results if r.is_record
        ]
    }

async def _generate_statistics_report(
    db: Session, 
    sports_meet_id: int, 
    include_events: Optional[List[int]] = None,
    include_grades: Optional[List[str]] = None,
    include_genders: Optional[List[str]] = None
) -> Dict[str, Any]:
    """生成统计分析报表"""
    
    # 获取基础数据
    registrations, _ = registration_crud.get_registrations(
        db, sports_meet_id=sports_meet_id, limit=10000
    )
    results, _ = result_crud.get_results(db, sports_meet_id=sports_meet_id, limit=10000)
    
    # 应用过滤条件
    if include_grades:
        registrations = [r for r in registrations if r.grade in include_grades]
    if include_genders:
        registrations = [r for r in registrations if r.gender in include_genders]
    
    # 统计分析
    grade_stats = {}
    gender_stats = {"male": 0, "female": 0}
    class_stats = {}
    
    for reg in registrations:
        # 年级统计
        if reg.grade:
            if reg.grade not in grade_stats:
                grade_stats[reg.grade] = {"registrations": 0, "participants": set()}
            grade_stats[reg.grade]["registrations"] += 1
            grade_stats[reg.grade]["participants"].add(reg.student_id)
        
        # 性别统计
        if reg.gender in gender_stats:
            gender_stats[reg.gender] += 1
        
        # 班级统计
        if reg.class_name:
            if reg.class_name not in class_stats:
                class_stats[reg.class_name] = {"registrations": 0, "participants": set()}
            class_stats[reg.class_name]["registrations"] += 1
            class_stats[reg.class_name]["participants"].add(reg.student_id)
    
    # 转换统计数据格式
    grade_summary = {
        grade: {
            "registrations": data["registrations"],
            "participants": len(data["participants"])
        }
        for grade, data in grade_stats.items()
    }
    
    class_summary = {
        class_name: {
            "registrations": data["registrations"],
            "participants": len(data["participants"])
        }
        for class_name, data in class_stats.items()
    }
    
    # 项目参与度统计
    event_participation = {}
    events, _ = event_crud.get_events(db, sports_meet_id=sports_meet_id, limit=1000)
    
    for event in events:
        if include_events and event.id not in include_events:
            continue
            
        event_regs = [r for r in registrations if r.event_id == event.id]
        event_participation[event.name] = {
            "registrations": len(event_regs),
            "male": len([r for r in event_regs if r.gender == "male"]),
            "female": len([r for r in event_regs if r.gender == "female"])
        }
    
    return {
        "participation_statistics": {
            "by_grade": grade_summary,
            "by_gender": gender_stats,
            "by_class": class_summary,
            "by_event": event_participation
        },
        "performance_statistics": {
            "total_results": len(results),
            "records_broken": len([r for r in results if r.is_record]),
            "completion_rate": len(results) / len(registrations) * 100 if registrations else 0
        },
        "summary": {
            "most_popular_grade": max(grade_summary.items(), key=lambda x: x[1]["participants"])[0] if grade_summary else None,
            "most_active_class": max(class_summary.items(), key=lambda x: x[1]["participants"])[0] if class_summary else None,
            "most_popular_event": max(event_participation.items(), key=lambda x: x[1]["registrations"])[0] if event_participation else None
        }
    }
def _get_award_level(rank: int) -> str:
    """根据排名获取奖项等级"""
    if rank == 1:
        return "冠军"
    elif rank == 2:
        return "亚军"
    elif rank == 3:
        return "季军"
    else:
        return f"第{rank}名"

def _format_registration_for_export(registration, include_personal_info: bool) -> Dict[str, Any]:
    """格式化报名数据用于导出"""
    data = {
        "registration_id": registration.id,
        "student_name": registration.student_name if include_personal_info else "***",
        "grade": registration.grade,
        "class_name": registration.class_name,
        "gender": registration.gender,
        "athlete_number": registration.athlete_number,
        "registration_time": registration.registration_time.isoformat(),
        "status": registration.status
    }
    
    if include_personal_info:
        data.update({
            "student_no": registration.student_no,
            "emergency_contact": registration.emergency_contact,
            "emergency_phone": registration.emergency_phone
        })
    
    return data

def _format_result_for_export(result, include_personal_info: bool) -> Dict[str, Any]:
    """格式化成绩数据用于导出"""
    return {
        "result_id": result.id,
        "student_name": result.student_name if include_personal_info else "***",
        "athlete_number": result.athlete_number,
        "performance": result.performance,
        "performance_value": result.performance_value,
        "rank": result.rank,
        "points": result.points,
        "is_record": result.is_record,
        "recorded_time": result.recorded_time.isoformat(),
        "verified": result.verified
    }

def _format_schedule_for_export(schedule) -> Dict[str, Any]:
    """格式化赛程数据用于导出"""
    return {
        "schedule_id": schedule.id,
        "round_name": schedule.round_name,
        "group_name": schedule.group_name,
        "heat_number": schedule.heat_number,
        "scheduled_date": schedule.scheduled_date.isoformat(),
        "scheduled_time": schedule.scheduled_time.isoformat(),
        "venue": schedule.venue,
        "participant_count": schedule.participant_count,
        "status": schedule.status,
        "referee_name": schedule.referee_name
    }

async def _generate_export_file(sports_meet, export_data: Dict[str, Any], format: str, file_name: str):
    """异步生成导出文件"""
    # 这里应该实现实际的文件生成逻辑
    # 并将文件保存到临时目录供下载
    pass