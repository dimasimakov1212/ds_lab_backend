# app/api/leads.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.models.leads import Lead
from pydantic import BaseModel
from typing import Optional

router = APIRouter()

class LeadCreate(BaseModel):
    name: str
    contact: str
    message: Optional[str] = None

@router.post("/")
async def create_lead(lead_data: LeadCreate, db: AsyncSession = Depends(get_db)):
    new_lead = Lead(
        name=lead_data.name,
        contact=lead_data.contact,
        message=lead_data.message,
        status="new"
    )
    
    db.add(new_lead)
    await db.commit()
    await db.refresh(new_lead)
    
    # TODO: Здесь позже можно добавить отправку уведомления в Telegram
    
    return {"status": "success", "id": new_lead.id}
