# app/models/leads.py
from sqlalchemy import Column, Integer, String, Text, DateTime
from sqlalchemy.sql import func
from app.core.database import Base

class Lead(Base):
    __tablename__ = "leads"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    contact = Column(String(100), nullable=False) # Телефон, email или Telegram
    message = Column(Text, nullable=True)
    status = Column(String(20), default="new") # new, in_progress, done, rejected
    created_at = Column(DateTime(timezone=True), server_default=func.now())
