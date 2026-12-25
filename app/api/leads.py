# app/api/leads.py
import logging
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession
from app.api.analytics import get_current_admin
from app.core.database import get_db
from app.models.leads import Lead
from pydantic import BaseModel
from typing import Optional

logger = logging.getLogger(__name__)

router = APIRouter()

class LeadCreate(BaseModel):
    name: str
    contact: str
    message: Optional[str] = None

@router.post("/", status_code=status.HTTP_201_CREATED)
async def create_lead(
    lead_data: LeadCreate, 
    db: AsyncSession = Depends(get_db)
):
    try:
        # 1. Создаем объект
        new_lead = Lead(
            name=lead_data.name,
            contact=lead_data.contact,
            message=lead_data.message,
            status="new"
        )
        
        # 2. Добавляем и коммитим
        db.add(new_lead)
        await db.commit()
        await db.refresh(new_lead)
        
        # TODO: Здесь позже можно добавить отправку уведомления в Telegram
        
        return {"status": "success", "id": new_lead.id}
        
    except SQLAlchemyError as e:
        # Критически важно: откатываем транзакцию при ошибке БД
        await db.rollback()
        logger.error(f"Database error while creating lead: {e}")
        
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Ошибка базы данных при сохранении заявки. Попробуйте позже."
        )
        
    except Exception as e:
        # Ловим любые другие непредвиденные ошибки
        await db.rollback()
        logger.error(f"Unexpected error while creating lead: {e}")
        
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Внутренняя ошибка сервера."
        )


@router.get("/")
async def get_leads(
    current_admin: dict = Depends(get_current_admin), # Защита: только для админа
    db: AsyncSession = Depends(get_db)
):
    # Берем последние 50 заявок
    stmt = select(Lead).order_by(Lead.created_at.desc()).limit(50)
    result = await db.execute(stmt)
    leads = result.scalars().all()
    
    return [
        {
            "id": l.id,
            "name": l.name,
            "contact": l.contact,
            "message": l.message,
            "status": l.status,
            "created_at": l.created_at.isoformat()
        }
        for l in leads
    ]
