from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List
import uuid

from app.database import get_db
from app.models.region import Region
from app.schemas.region import RegionCreate, RegionResponse
from app.utils.geometry_utils import validate_and_convert_geometry, GeometryValidationError
from app.dependencies.roles import require_admin, require_any_role
from app.models.user import User

router = APIRouter(tags=["regions"])


@router.post("/api/regions", response_model=RegionResponse, status_code=status.HTTP_201_CREATED)
@router.post("/api/regions/", response_model=RegionResponse, status_code=status.HTTP_201_CREATED)
async def create_region(
    region_data: RegionCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin())
):
    try:
        geom_wkt = validate_and_convert_geometry(region_data.geometry.model_dump())
        
        new_region = Region(
            name=region_data.name,
            description=region_data.description,
            geom=geom_wkt,
            created_by=current_user.id
        )
        
        db.add(new_region)
        db.commit()
        db.refresh(new_region)
        
        geojson = db.query(func.ST_AsGeoJSON(new_region.geom)).scalar()
        import json
        geometry_dict = json.loads(geojson)
        
        return RegionResponse(
            id=new_region.id,
            name=new_region.name,
            description=new_region.description,
            geometry=geometry_dict,
            created_at=new_region.created_at
        )
        
    except GeometryValidationError:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create region: {str(e)}"
        )


@router.get("/api/regions", response_model=List[RegionResponse])
@router.get("/api/regions/", response_model=List[RegionResponse])
async def list_regions(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_any_role(["ADMIN", "ANALYST", "VIEWER"])),
    skip: int = 0,
    limit: int = 100
):
    regions = db.query(Region).offset(skip).limit(limit).all()
    
    response_data = []
    for region in regions:
        geojson = db.query(func.ST_AsGeoJSON(region.geom)).scalar()
        import json
        geometry_dict = json.loads(geojson)
        
        response_data.append(RegionResponse(
            id=region.id,
            name=region.name,
            description=region.description,
            geometry=geometry_dict,
            created_at=region.created_at
        ))
    
    return response_data


@router.get("/api/regions/{region_id}", response_model=RegionResponse)
async def get_region(
    region_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_any_role(["ADMIN", "ANALYST", "VIEWER"]))
):
    region = db.query(Region).filter(Region.id == region_id).first()
    
    if not region:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Region with id {region_id} not found"
        )
    
    geojson = db.query(func.ST_AsGeoJSON(region.geom)).scalar()
    import json
    geometry_dict = json.loads(geojson)
    
    return RegionResponse(
        id=region.id,
        name=region.name,
        description=region.description,
        geometry=geometry_dict,
        created_at=region.created_at
    )


@router.delete("/api/regions/{region_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_region(
    region_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin())
):
    region = db.query(Region).filter(Region.id == region_id).first()
    
    if not region:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Region with id {region_id} not found"
        )
    
    db.delete(region)
    db.commit()
