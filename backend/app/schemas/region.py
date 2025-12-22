from pydantic import BaseModel, Field, field_validator
from typing import Optional, Dict, Any, List
from datetime import datetime
import uuid


class GeoJSONPolygon(BaseModel):
    """GeoJSON Polygon geometry representation"""
    type: str = Field(..., pattern="^Polygon$")
    coordinates: List[List[List[float]]]
    
    @field_validator('coordinates')
    @classmethod
    def validate_coordinates(cls, v):
        if not v or len(v) == 0:
            raise ValueError('Polygon must have at least one ring')
        
        # Check first ring (exterior ring)
        if len(v[0]) < 4:
            raise ValueError('Polygon ring must have at least 4 coordinate pairs')
        
        # Check that first and last coordinates are the same (closed ring)
        if v[0][0] != v[0][-1]:
            raise ValueError('Polygon ring must be closed (first and last coordinates must match)')
        
        # Validate coordinate format: [longitude, latitude]
        for ring in v:
            for coord in ring:
                if len(coord) < 2:
                    raise ValueError('Each coordinate must have at least [longitude, latitude]')
                lon, lat = coord[0], coord[1]
                if not (-180 <= lon <= 180):
                    raise ValueError(f'Longitude {lon} must be between -180 and 180')
                if not (-90 <= lat <= 90):
                    raise ValueError(f'Latitude {lat} must be between -90 and 90')
        
        return v


class RegionCreate(BaseModel):
    """Schema for creating a new region"""
    name: str = Field(..., min_length=1, max_length=255, description="Name of the region")
    description: Optional[str] = Field(None, description="Optional description of the region")
    geometry: GeoJSONPolygon = Field(..., description="GeoJSON Polygon geometry in EPSG:4326")


class RegionResponse(BaseModel):
    """Schema for region response"""
    id: uuid.UUID
    name: str
    description: Optional[str]
    geometry: Dict[str, Any]  # GeoJSON format
    created_at: datetime
    
    @field_validator('geometry', mode='before')
    @classmethod
    def convert_geometry(cls, v):
        """Convert GeoJSONPolygon to dict if needed"""
        if isinstance(v, GeoJSONPolygon):
            return v.model_dump()
        return v
    
    class Config:
        from_attributes = True
