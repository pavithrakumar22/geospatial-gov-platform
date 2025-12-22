from sqlalchemy import Column, String, Text, DateTime, ForeignKey, Index
from sqlalchemy.sql import func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from geoalchemy2 import Geometry
import uuid
from app.database import Base

class Region(Base):
    """Region of Interest (ROI) model with PostGIS geometry support"""
    __tablename__ = "regions"
    
    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        server_default=func.gen_random_uuid()
    )
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    
    # PostGIS geometry - POLYGON in EPSG:4326 (WGS84)
    geom = Column(
        Geometry(geometry_type='POLYGON', srid=4326),
        nullable=False
    )
    
    # Foreign key to users table
    created_by = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id"),
        nullable=False
    )
    
    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )
    
    # Define spatial index
    __table_args__ = (
        Index('idx_regions_geom', 'geom', postgresql_using='gist'),
    )
    
    def __repr__(self):
        return f"<Region(id='{self.id}', name='{self.name}')>"