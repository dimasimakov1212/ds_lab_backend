# app/api/analytics.py
from datetime import timezone

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from app.core.database import get_db
from app.models.analytics import Visit
from pydantic import BaseModel
from typing import Optional
from app.core.security import verify_token

router = APIRouter()

class VisitCreate(BaseModel):
    path: str
    user_agent: Optional[str] = None
    referer: Optional[str] = None


async def get_current_admin(request: Request):
    token = request.cookies.get("ds_lab_admin_token")
    if not token:
        raise HTTPException(status_code=401, detail="Not authenticated")
    
    payload = verify_token(token)
    if not payload or payload.get("sub") != "admin":
        raise HTTPException(status_code=401, detail="Invalid token")
    return payload


@router.post("/track")
async def track_visit(
    request: Request,
    visit_data: VisitCreate,
    db: AsyncSession = Depends(get_db)
):
    # Определяем, является ли пользователь админом по cookie
    token = request.cookies.get("ds_lab_admin_token")
    is_admin = bool(verify_token(token)) if token else False

    new_visit = Visit(
        path=visit_data.path,
        ip=request.client.host,
        user_agent=visit_data.user_agent,
        referer=visit_data.referer,
        is_admin=is_admin
    )
    
    db.add(new_visit)
    await db.commit()
    
    return {"status": "success"}


@router.get("/stats")
async def get_stats(
    current_admin: dict = Depends(get_current_admin), # Защита: только для админа
    db: AsyncSession = Depends(get_db)
):
    # Считаем общие визиты (без админов)
    total_visits_stmt = select(func.count(Visit.id)).where(Visit.is_admin == False)
    total_visits = (await db.execute(total_visits_stmt)).scalar() or 0

    # Считаем визиты за сегодня
    from datetime import datetime, timedelta
    today = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)
    today_visits_stmt = select(func.count(Visit.id)).where(
        Visit.is_admin == False,
        Visit.created_at >= today
    )
    today_visits = (await db.execute(today_visits_stmt)).scalar() or 0

    # Считаем заявки (пока заглушка, позже добавим таблицу leads)
    leads_count = 0 

    return {
        "total_visits": total_visits,
        "today_visits": today_visits,
        "leads_count": leads_count,
        "conversion": round((leads_count / total_visits * 100), 1) if total_visits > 0 else 0.0
    }
