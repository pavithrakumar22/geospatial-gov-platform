"""
Example usage of geometry validation utilities in FastAPI endpoints.

This demonstrates how to use the geometry validation and conversion
functions in your Region CRUD operations.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
import uuid

from app.database import get_db
from app.models.region import Region
from app.schemas.region import RegionCreate, RegionResponse
from app.utils.geometry_utils import (
    validate_and_convert_geometry,
    geometry_to_geojson,
    GeometryValidationError
)
from app.auth.dependencies import get_current_user
from app.models.user import User

router = APIRouter(prefix="/api/regions", tags=["regions"])


@router.post("/", response_model=RegionResponse, status_code=status.HTTP_201_CREATED)
async def create_region(
    region_data: RegionCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Create a new region with validated geometry.
    
    The geometry validation includes:
    - Structure validation (must be valid GeoJSON Polygon)
    - Coordinate bounds validation (must be within WGS84 bounds)
    - Topology validation (no self-intersections, must be closed, etc.)
    - Type enforcement (only Polygon, no MultiPolygon)
    
    Example request body:
    {
        "name": "Test Region",
        "description": "A test region in Bangalore",
        "geometry": {
            "type": "Polygon",
            "coordinates": [
                [
                    [77.5, 12.9],
                    [77.6, 12.9],
                    [77.6, 13.0],
                    [77.5, 13.0],
                    [77.5, 12.9]
                ]
            ]
        }
    }
    """
    try:
        # Validate and convert GeoJSON to PostGIS geometry
        # This will raise GeometryValidationError (HTTP 400) if invalid
        geom_wkt = validate_and_convert_geometry(region_data.geometry.model_dump())
        
        # Create new region with validated geometry
        new_region = Region(
            name=region_data.name,
            description=region_data.description,
            geom=geom_wkt,  # Store as PostGIS GEOMETRY(POLYGON, 4326)
            created_by=current_user.id
        )
        
        db.add(new_region)
        db.commit()
        db.refresh(new_region)
        
        # Convert geometry back to GeoJSON for response
        response_data = {
            "id": new_region.id,
            "name": new_region.name,
            "description": new_region.description,
            "geometry": geometry_to_geojson(new_region.geom),
            "created_at": new_region.created_at
        }
        
        return response_data
        
    except GeometryValidationError:
        # Re-raise validation errors as-is (already HTTP 400)
        raise
    except Exception as e:
        # Catch any unexpected errors
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create region: {str(e)}"
        )


@router.get("/{region_id}", response_model=RegionResponse)
async def get_region(
    region_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Retrieve a specific region by ID.
    
    The geometry is automatically converted from PostGIS format
    to GeoJSON in the response.
    """
    region = db.query(Region).filter(Region.id == region_id).first()
    
    if not region:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Region with id {region_id} not found"
        )
    
    # Convert geometry to GeoJSON for response
    response_data = {
        "id": region.id,
        "name": region.name,
        "description": region.description,
        "geometry": geometry_to_geojson(region.geom),
        "created_at": region.created_at
    }
    
    return response_data


@router.get("/", response_model=List[RegionResponse])
async def list_regions(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 100
):
    """
    List all regions with pagination.
    
    All geometries are automatically converted to GeoJSON format.
    """
    regions = db.query(Region).offset(skip).limit(limit).all()
    
    # Convert each region's geometry to GeoJSON
    response_data = []
    for region in regions:
        response_data.append({
            "id": region.id,
            "name": region.name,
            "description": region.description,
            "geometry": geometry_to_geojson(region.geom),
            "created_at": region.created_at
        })
    
    return response_data
