from sqlalchemy.orm import Session
from models_sports_meet import Broadcast
from schemas_sports_meet import BroadcastCreate, BroadcastUpdate
from datetime import datetime
from typing import List, Optional

def create_broadcast(db: Session, broadcast: BroadcastCreate, user_id: str):
    db_broadcast = Broadcast(
        **broadcast.model_dump(),
        created_by=user_id,
        start_time=datetime.now()
    )
    db.add(db_broadcast)
    db.commit()
    db.refresh(db_broadcast)
    return db_broadcast

def get_broadcasts(db: Session, sports_meet_id: int, active_only: bool = True):
    query = db.query(Broadcast).filter(Broadcast.sports_meet_id == sports_meet_id)
    if active_only:
        query = query.filter(Broadcast.is_active == True)
        query = query.filter((Broadcast.end_time == None) | (Broadcast.end_time > datetime.now()))
    return query.order_by(Broadcast.priority.desc(), Broadcast.created_at.desc()).all()

def update_broadcast(db: Session, broadcast_id: int, broadcast_update: BroadcastUpdate):
    db_broadcast = db.query(Broadcast).filter(Broadcast.id == broadcast_id).first()
    if not db_broadcast:
        return None
    
    update_data = broadcast_update.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_broadcast, key, value)
    
    db.commit()
    db.refresh(db_broadcast)
    return db_broadcast

def delete_broadcast(db: Session, broadcast_id: int):
    db_broadcast = db.query(Broadcast).filter(Broadcast.id == broadcast_id).first()
    if db_broadcast:
        db.delete(db_broadcast)
        db.commit()
        return True
    return False
