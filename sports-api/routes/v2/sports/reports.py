# 体育教学辅助网站 - 运动会报表中心API路由
# 提供秩序册、成绩册、积分榜等全量聚合数据
# 集成V2统一认证和权限控制

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from sqlalchemy import func, desc, asc, case
from typing import List, Optional, Dict, Any
import logging
from datetime import datetime

from database import get_db
from models_sports_meet import SportsMeet, Event, Schedule, Result, Registration, ResultStatusEnum
from .auth_wrapper import get_authenticated_user
from models import User
from crud_sports_meet import sports_meet_crud

# 配置日志
logger = logging.getLogger(__name__)

# 创建路由器
router = APIRouter()

@router.get("/results-book/", response_model=Dict[str, Any])
async def get_results_book(
    sports_meet_id: int = Query(..., description="运动会ID"),
    db: Session = Depends(get_db),
    current_user: Any = Depends(get_authenticated_user)
):
    """
    获取全量成绩册数据
    按年级 -> 项目 -> 排名 排序
    """
    try:
        # 1. 获取运动会信息
        meet = sports_meet_crud.get_sports_meet(db, sports_meet_id)
        if not meet:
            raise HTTPException(status_code=404, detail="运动会不存在")

        # 2. 查询所有已核实或已发布的成绩 (is_final=True)
        # 过滤掉无成绩状态
        results = db.query(Result, Registration, Event).join(
            Registration, Result.registration_id == Registration.id
        ).join(
            Event, Result.event_id == Event.id
        ).filter(
            Result.sports_meet_id == sports_meet_id,
            Result.is_final == True,
            Result.status.in_([ResultStatusEnum.verified, ResultStatusEnum.confirmed])
        ).order_by(
            Registration.grade.asc(),
            Event.name.asc(),
            Result.rank.asc()
        ).all()

        # 3. 组织数据结构
        # { grades: { "一年级": { "50米(男)": [ results ] } } }
        data_tree = {}
        for res, reg, evt in results:
            grade = reg.grade or "未分类"
            # 组合键名包含性别，防止混淆
            event_key = f"{evt.name} ({'男' if evt.gender == 'male' else ('女' if evt.gender == 'female' else '混合')})"
            
            if grade not in data_tree:
                data_tree[grade] = {}
            if event_key not in data_tree[grade]:
                data_tree[grade][event_key] = []
            
            data_tree[grade][event_key].append({
                "rank": res.rank,
                "student_name": res.student_name,
                "athlete_number": res.athlete_number,
                "class_name": reg.class_name,
                "grade": reg.grade, # 必须带上，供前端格式化使用
                "performance": res.performance,
                "is_record": res.is_record,
                "notes": res.notes
            })

        # 转换为列表结构方便前端渲染
        formatted_grades = []
        for grade_name in sorted(data_tree.keys()):
            events_list = []
            for ev_name in sorted(data_tree[grade_name].keys()):
                events_list.append({
                    "event_name": ev_name,
                    "results": data_tree[grade_name][ev_name]
                })
            formatted_grades.append({
                "grade": grade_name,
                "events": events_list
            })

        return {
            "sports_meet_name": meet.name,
            "generate_time": datetime.now().isoformat(),
            "grades": formatted_grades
        }

    except Exception as e:
        logger.error(f"生成成绩册失败: {e}")
        raise HTTPException(status_code=500, detail=f"生成成绩册失败: {str(e)}")

@router.get("/standings/", response_model=Dict[str, Any])
async def get_full_standings(
    sports_meet_id: int = Query(..., description="运动会ID"),
    db: Session = Depends(get_db),
    current_user: Any = Depends(get_authenticated_user)
):
    """
    获取全量团体总分榜/奖牌榜
    """
    try:
        meet = sports_meet_crud.get_sports_meet(db, sports_meet_id)
        if not meet:
            raise HTTPException(status_code=404, detail="运动会不存在")

        # 1. 获取所有在该运动会中有报名的班级 (作为基础列表)
        active_classes = db.query(
            Registration.class_name,
            Registration.grade
        ).filter(
            Registration.sports_meet_id == sports_meet_id
        ).distinct().all()

        # 2. 获取有积分的班级统计
        class_stats_query = db.query(
            Registration.class_name,
            Registration.grade,
            func.sum(Result.points).label("total_points"),
            func.count(case((Result.rank == 1, 1))).label("gold"),
            func.count(case((Result.rank == 2, 1))).label("silver"),
            func.count(case((Result.rank == 3, 1))).label("bronze")
        ).join(
            Result, Result.registration_id == Registration.id
        ).filter(
            Result.sports_meet_id == sports_meet_id,
            Result.is_final == True,
            Result.status.in_([ResultStatusEnum.verified, ResultStatusEnum.confirmed])
        ).group_by(Registration.class_name, Registration.grade).all()
        
        stats_map = { (row.class_name, row.grade): row for row in class_stats_query }

        from models import Class
        rankings_temp = []
        for class_name, grade in active_classes:
            stats = stats_map.get((class_name, grade))
            
            # 获取 5 位编号
            class_info = db.query(Class).filter(
                Class.class_name == class_name,
                Class.grade == grade
            ).first()

            rankings_temp.append({
                "class_id": class_info.id if class_info else f"{class_name}-{grade}",
                "class_name": class_name or "未知班级",
                "grade": grade,
                "class_code": class_info.class_code if class_info else None,
                "total_points": float(stats.total_points or 0) if stats else 0.0,
                "gold": (stats.gold or 0) if stats else 0,
                "silver": (stats.silver or 0) if stats else 0,
                "bronze": (stats.bronze or 0) if stats else 0,
                "total_medals": ((stats.gold or 0) + (stats.silver or 0) + (stats.bronze or 0)) if stats else 0
            })
            
        # 按总分降序排序
        rankings_temp.sort(key=lambda x: x['total_points'], reverse=True)
        
        rankings = []
        for i, item in enumerate(rankings_temp):
            item['rank'] = i + 1
            rankings.append(item)

        return {
            "sports_meet_name": meet.name,
            "last_update": datetime.now().isoformat(),
            "rankings": rankings
        }

    except Exception as e:
        logger.error(f"获取积分榜失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))
