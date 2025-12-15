from sqlalchemy import Column, Integer, String, Text, DateTime, JSON, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
import uuid
from app.database import Base

class Region(Base):
    """Region of Interest (ROI) model"""
    __tablename__ = "regions"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False, index=True)
    description = Column(Text)
    
    # GeoJSON geometry (store as JSON for now, we'll use PostGIS later)
    geometry = Column(JSON, nullable=False)
    
    # Administrative metadata
    district = Column(String(100))
    state = Column(String(100))
    country = Column(String(100), default="India")
    
    # Area in hectares (calculated)
    area_hectares = Column(Integer)
    
    # Status
    is_active = Column(Integer, default=1)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    created_by = Column(Integer, ForeignKey("users.id"))
    
    def __repr__(self):
        return f"<Region(name='{self.name}', state='{self.state}')>"