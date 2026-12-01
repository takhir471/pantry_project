# backend/app/models.py — PostgreSQL SQLAlchemy Models
from sqlalchemy import Column, Integer, String, Float, Date, DateTime, ForeignKey, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
from .database import Base

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    full_name = Column(String(120), nullable=False)
    hashed_password = Column(String(255), nullable=False)
    preferences = Column(JSON, default=dict)
    created_at = Column(DateTime, default=datetime.utcnow)

    pantry_items = relationship("PantryItem", back_populates="owner", cascade="all, delete-orphan")
    meal_plans = relationship("MealPlanSlot", back_populates="owner", cascade="all, delete-orphan")

class PantryItem(Base):
    __tablename__ = "pantry_items"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    name = Column(String(160), nullable=False, index=True)
    category = Column(String(64), nullable=False)
    quantity = Column(Float, nullable=False, default=1.0)
    unit = Column(String(32), nullable=False, default="pcs")
    expiration_date = Column(Date, nullable=False)
    location = Column(String(64), default="Fridge")
    owner = relationship("User", back_populates="pantry_items")