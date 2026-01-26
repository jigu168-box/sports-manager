#!/usr/bin/env python3
"""
小学运动会预设项目种子数据
初始化常用的小学运动会比赛项目
"""

from sqlalchemy.orm import Session
from models_sports_meet import Event, EventTypeEnum
from database import SessionLocal
import logging

logger = logging.getLogger(__name__)

# 小学运动会预设项目数据
ELEMENTARY_EVENTS = [
    # 田径类 - 跑步
    {
        "name": "50米",
        "category": "径赛",
        "event_type": "individual",
        "description": "50米短跑",
        "rules": "按秒计时，时间最短者获胜",
        "gender": "mixed",
        "grade_range": ["一年级", "二年级", "三年级", "四年级", "五年级", "六年级"],
        "max_participants": 50
    },
    {
        "name": "60米",
        "category": "径赛",
        "event_type": "individual",
        "description": "60米短跑",
        "rules": "按秒计时，时间最短者获胜",
        "gender": "mixed",
        "grade_range": ["一年级", "二年级", "三年级", "四年级", "五年级", "六年级"],
        "max_participants": 50
    },
    {
        "name": "100米",
        "category": "径赛",
        "event_type": "individual",
        "description": "100米短跑",
        "rules": "按秒计时，时间最短者获胜",
        "gender": "mixed",
        "grade_range": ["三年级", "四年级", "五年级", "六年级"],
        "max_participants": 50
    },
    {
        "name": "200米",
        "category": "径赛",
        "event_type": "individual",
        "description": "200米短跑",
        "rules": "按秒计时，时间最短者获胜",
        "gender": "mixed",
        "grade_range": ["四年级", "五年级", "六年级"],
        "max_participants": 40
    },
    {
        "name": "400米",
        "category": "径赛",
        "event_type": "individual",
        "description": "400米跑",
        "rules": "按秒计时，时间最短者获胜",
        "gender": "mixed",
        "grade_range": ["五年级", "六年级"],
        "max_participants": 30
    },
    {
        "name": "4×100米接力",
        "category": "径赛",
        "event_type": "relay",
        "description": "4×100米接力赛",
        "rules": "4人一组，按秒计时，时间最短者获胜",
        "gender": "mixed",
        "grade_range": ["三年级", "四年级", "五年级", "六年级"],
        "max_participants": 40,
        "team_size": 4
    },
    {
        "name": "4×50米接力",
        "category": "径赛",
        "event_type": "relay",
        "description": "4×50米接力赛（低年级适用）",
        "rules": "4人一组，按秒计时，时间最短者获胜",
        "gender": "mixed",
        "grade_range": ["一年级", "二年级", "三年级"],
        "max_participants": 40,
        "team_size": 4
    },
    
    # 田径类 - 跳跃
    {
        "name": "跳高",
        "category": "田赛",
        "event_type": "individual",
        "description": "跳高",
        "rules": "按高度计算，跳得最高者获胜",
        "gender": "mixed",
        "grade_range": ["四年级", "五年级", "六年级"],
        "max_participants": 30
    },
    {
        "name": "跳远",
        "category": "田赛",
        "event_type": "individual",
        "description": "跳远（立定或助跑）",
        "rules": "按距离计算，跳得最远者获胜",
        "gender": "mixed",
        "grade_range": ["三年级", "四年级", "五年级", "六年级"],
        "max_participants": 40
    },
    {
        "name": "立定跳远",
        "category": "田赛",
        "event_type": "individual",
        "description": "立定跳远",
        "rules": "按距离计算，跳得最远者获胜",
        "gender": "mixed",
        "grade_range": ["一年级", "二年级", "三年级", "四年级", "五年级", "六年级"],
        "max_participants": 50
    },
    
    # 田径类 - 投掷
    {
        "name": "垒球投掷",
        "category": "田赛",
        "event_type": "individual",
        "description": "垒球投掷",
        "rules": "按距离计算，投得最远者获胜",
        "gender": "mixed",
        "grade_range": ["三年级", "四年级", "五年级", "六年级"],
        "max_participants": 40
    },
    {
        "name": "沙包投掷",
        "category": "田赛",
        "event_type": "individual",
        "description": "沙包投掷（低年级适用）",
        "rules": "按距离计算，投得最远者获胜",
        "gender": "mixed",
        "grade_range": ["一年级", "二年级", "三年级"],
        "max_participants": 50
    },
    
    # 趣味类
    {
        "name": "跳绳",
        "category": "趣味",
        "event_type": "individual",
        "description": "一分钟跳绳",
        "rules": "一分钟内跳绳次数最多者获胜",
        "gender": "mixed",
        "grade_range": ["一年级", "二年级", "三年级", "四年级", "五年级", "六年级"],
        "max_participants": 60
    },
    {
        "name": "集体跳大绳",
        "category": "趣味",
        "event_type": "team",
        "description": "集体跳大绳",
        "rules": "规定时间内跳绳次数最多的班级获胜",
        "gender": "mixed",
        "grade_range": ["三年级", "四年级", "五年级", "六年级"],
        "max_participants": 60,
        "team_size": 10
    },
    {
        "name": "踢毽子",
        "category": "趣味",
        "event_type": "individual",
        "description": "一分钟踢毽子",
        "rules": "一分钟内踢毽子次数最多者获胜",
        "gender": "mixed",
        "grade_range": ["三年级", "四年级", "五年级", "六年级"],
        "max_participants": 40
    },
    {
        "name": "拔河",
        "category": "趣味",
        "event_type": "team",
        "description": "拔河比赛",
        "rules": "双方队伍比拼力量，拉过线者获胜",
        "gender": "mixed",
        "grade_range": ["四年级", "五年级", "六年级"],
        "max_participants": 30,
        "team_size": 15
    },
    {
        "name": "袋鼠跳",
        "category": "趣味",
        "event_type": "individual",
        "description": "装入袋子跳跃比赛",
        "rules": "按时间计算，先到终点者获胜",
        "gender": "mixed",
        "grade_range": ["一年级", "二年级", "三年级", "四年级"],
        "max_participants": 40
    },
    {
        "name": "迎面接力",
        "category": "趣味",
        "event_type": "relay",
        "description": "迎面接力跑",
        "rules": "分两队迎面接力，先完成者获胜",
        "gender": "mixed",
        "grade_range": ["一年级", "二年级", "三年级", "四年级", "五年级", "六年级"],
        "max_participants": 40,
        "team_size": 8
    },
    {
        "name": "运球接力",
        "category": "趣味",
        "event_type": "relay",
        "description": "拍球跑接力",
        "rules": "拍球跑到对面交接，先完成者获胜",
        "gender": "mixed",
        "grade_range": ["二年级", "三年级", "四年级", "五年级", "六年级"],
        "max_participants": 40,
        "team_size": 6
    },
    {
        "name": "三人两足",
        "category": "趣味",
        "event_type": "team",
        "description": "三人两足接力",
        "rules": "三人绑腿一起跑，先到终点者获胜",
        "gender": "mixed",
        "grade_range": ["三年级", "四年级", "五年级", "六年级"],
        "max_participants": 30,
        "team_size": 3
    },
    {
        "name": "障碍跑",
        "category": "趣味",
        "event_type": "individual",
        "description": "跨越障碍物跑步",
        "rules": "通过障碍物，按时间计算，用时最短者获胜",
        "gender": "mixed",
        "grade_range": ["二年级", "三年级", "四年级", "五年级", "六年级"],
        "max_participants": 40
    }
]

def seed_events_for_meet(db: Session, sports_meet_id: int, selected_names: list = None):
    """
    为指定运动会添加预设项目
    :param db: 数据库会话
    :param sports_meet_id: 运动会ID
    :param selected_names: 可选，指定要导入的项目名称列表。如果为None，则导入所有。
    """
    added_count = 0
    
    events_to_import = ELEMENTARY_EVENTS
    if selected_names:
        events_to_import = [e for e in ELEMENTARY_EVENTS if e["name"] in selected_names]
    
    for event_data in events_to_import:
        # 检查是否已存在
        existing = db.query(Event).filter(
            Event.sports_meet_id == sports_meet_id,
            Event.name == event_data["name"]
        ).first()
        
        if existing:
            continue
        
        # 创建项目
        event_type_value = event_data.get("event_type", "individual")
        if event_type_value == "individual":
            event_type = EventTypeEnum.individual
        elif event_type_value == "team":
            event_type = EventTypeEnum.team
        else:
            event_type = EventTypeEnum.relay
        
        new_event = Event(
            sports_meet_id=sports_meet_id,
            name=event_data["name"],
            category=event_data.get("category", "田径"),
            event_type=event_type,
            description=event_data.get("description"),
            rules=event_data.get("rules"),
            gender=event_data.get("gender", "mixed"),
            grade_range=event_data.get("grade_range"),
            max_participants=event_data.get("max_participants", 30),
            team_size=event_data.get("team_size"),
            is_active=True
        )
        
        db.add(new_event)
        added_count += 1
    
    db.commit()
    logger.info(f"成功为运动会 {sports_meet_id} 添加 {added_count} 个预设项目")
    return added_count

def get_preset_events():
    """获取预设项目列表（不写入数据库）"""
    return ELEMENTARY_EVENTS

if __name__ == "__main__":
    # 测试：为第一个运动会添加预设项目
    import sys
    
    if len(sys.argv) < 2:
        print("用法: python seed_events.py <sports_meet_id>")
        print("示例: python seed_events.py 1")
        sys.exit(1)
    
    sports_meet_id = int(sys.argv[1])
    db = SessionLocal()
    
    try:
        count = seed_events_for_meet(db, sports_meet_id)
        print(f"成功添加 {count} 个预设项目到运动会 {sports_meet_id}")
    finally:
        db.close()
