from sqlalchemy import Column, Integer, String, Text, DateTime, Float, ForeignKey, Enum
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import enum
from app.database import Base

class AlertType(enum.Enum):
    """Types of alerts"""
    VEGETATION_LOSS = "vegetation_loss"
    DROUGHT = "drought"
    FLOOD = "flood"
    FIRE = "fire"
    OTHER = "other"

class AlertSeverity(enum.Enum):
    """Alert severity levels"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class Alert(Base):
    """Alert model for vegetation/anomaly detection"""
    __tablename__ = "alerts"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # Alert details
    title = Column(String(255), nullable=False)
    description = Column(Text)
    alert_type = Column(Enum(AlertType), nullable=False)
    severity = Column(Enum(AlertSeverity), nullable=False)
    
    # Location reference
    region_id = Column(Integer, ForeignKey("regions.id"), nullable=False)
    
    # Detection metrics
    confidence_score = Column(Float, default=0.0)  # 0.0 to 1.0
    ndvi_change = Column(Float)  # Percentage change
    area_affected = Column(Float)  # Hectares
    
    # Dates
    detected_date = Column(DateTime(timezone=True), server_default=func.now())
    start_date = Column(DateTime(timezone=True))  # When anomaly started
    end_date = Column(DateTime(timezone=True))    # When anomaly ended
    
    # Status
    is_verified = Column(Integer, default=0)  # 0=unverified, 1=verified
    is_resolved = Column(Integer, default=0)   # 0=active, 1=resolved
    
    # Metadata
    satellite_source = Column(String(50))
    algorithm_used = Column(String(100))
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    def __repr__(self):
        return f"<Alert(title='{self.title}', severity='{self.severity.value}')>"