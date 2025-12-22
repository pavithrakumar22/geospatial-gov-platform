"""
Geometry validation and conversion utilities for PostGIS operations.

This module provides robust server-side validation for geospatial data,
ensuring only valid, safe geometries are stored in the database.
"""

from typing import Dict, Any, Tuple
from fastapi import HTTPException, status
from shapely.geometry import shape, Polygon
from shapely import wkt
from shapely.validation import explain_validity
from geoalchemy2.elements import WKTElement
import json


class GeometryValidationError(HTTPException):
    """Custom exception for geometry validation errors"""
    def __init__(self, detail: str):
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid geometry: {detail}"
        )


def validate_geojson_structure(geojson: Dict[str, Any]) -> None:
    """
    Validate the basic structure of a GeoJSON object.
    
    Args:
        geojson: Dictionary containing GeoJSON data
        
    Raises:
        GeometryValidationError: If structure is invalid
    """
    if not isinstance(geojson, dict):
        raise GeometryValidationError("Geometry must be a valid JSON object")
    
    if "type" not in geojson:
        raise GeometryValidationError("Geometry must have a 'type' field")
    
    if geojson["type"] != "Polygon":
        raise GeometryValidationError(
            f"Only 'Polygon' type is supported, got '{geojson['type']}'"
        )
    
    if "coordinates" not in geojson:
        raise GeometryValidationError("Geometry must have a 'coordinates' field")
    
    if not geojson["coordinates"]:
        raise GeometryValidationError("Coordinates cannot be empty")


def validate_polygon_topology(polygon: Polygon) -> None:
    """
    Validate the topological correctness of a Polygon.
    
    Args:
        polygon: Shapely Polygon object
        
    Raises:
        GeometryValidationError: If topology is invalid
    """
    # Check if polygon is valid
    if not polygon.is_valid:
        reason = explain_validity(polygon)
        raise GeometryValidationError(f"Invalid polygon topology: {reason}")
    
    # Check if polygon is empty
    if polygon.is_empty:
        raise GeometryValidationError("Polygon is empty")
    
    # Check if polygon has area
    if polygon.area == 0:
        raise GeometryValidationError("Polygon has zero area")
    
    # Ensure it's a simple polygon (no self-intersections)
    if not polygon.is_simple:
        raise GeometryValidationError("Polygon must be simple (no self-intersections)")
    
    # Check minimum number of points (at least 4: 3 vertices + closing point)
    if len(polygon.exterior.coords) < 4:
        raise GeometryValidationError(
            "Polygon must have at least 3 distinct vertices (4 coordinate pairs)"
        )


def validate_coordinate_bounds(geojson: Dict[str, Any]) -> None:
    """
    Validate that coordinates are within valid WGS84 bounds.
    
    Args:
        geojson: Dictionary containing GeoJSON data
        
    Raises:
        GeometryValidationError: If coordinates are out of bounds
    """
    coordinates = geojson["coordinates"]
    
    for ring in coordinates:
        for coord in ring:
            lon, lat = coord[0], coord[1]
            
            if not (-180 <= lon <= 180):
                raise GeometryValidationError(
                    f"Longitude {lon} is out of bounds. Must be between -180 and 180"
                )
            
            if not (-90 <= lat <= 90):
                raise GeometryValidationError(
                    f"Latitude {lat} is out of bounds. Must be between -90 and 90"
                )


def validate_and_convert_geometry(geojson: Dict[str, Any]) -> WKTElement:
    """
    Validate and convert GeoJSON Polygon to PostGIS-compatible geometry.
    
    This function performs comprehensive validation including:
    - Structure validation (GeoJSON format)
    - Coordinate bounds validation (WGS84)
    - Topological validation (validity, simplicity, closure)
    - Type enforcement (Polygon only)
    
    Args:
        geojson: Dictionary containing GeoJSON Polygon data with structure:
                 {"type": "Polygon", "coordinates": [[[lon, lat], ...]]}
    
    Returns:
        WKTElement: GeoAlchemy2 WKT element with SRID 4326, ready for database insertion
    
    Raises:
        GeometryValidationError: If geometry fails any validation check
    
    Example:
        >>> geojson = {
        ...     "type": "Polygon",
        ...     "coordinates": [[[77.5, 12.9], [77.6, 12.9], [77.6, 13.0], [77.5, 13.0], [77.5, 12.9]]]
        ... }
        >>> wkt_elem = validate_and_convert_geometry(geojson)
    """
    
    # Step 1: Validate GeoJSON structure
    validate_geojson_structure(geojson)
    
    # Step 2: Validate coordinate bounds (WGS84)
    validate_coordinate_bounds(geojson)
    
    # Step 3: Convert GeoJSON to Shapely Polygon
    try:
        shapely_geom = shape(geojson)
    except Exception as e:
        raise GeometryValidationError(f"Failed to parse GeoJSON: {str(e)}")
    
    # Step 4: Ensure it's a Polygon (not MultiPolygon or other types)
    if not isinstance(shapely_geom, Polygon):
        raise GeometryValidationError(
            f"Expected Polygon, got {type(shapely_geom).__name__}"
        )
    
    # Step 5: Validate polygon topology
    validate_polygon_topology(shapely_geom)
    
    # Step 6: Convert to WKT for PostGIS
    wkt_string = shapely_geom.wkt
    
    # Step 7: Create GeoAlchemy2 WKTElement with SRID 4326 (WGS84)
    # This is what gets stored in the PostGIS GEOMETRY column
    wkt_element = WKTElement(wkt_string, srid=4326)
    
    return wkt_element


def geometry_to_geojson(wkb_element) -> Dict[str, Any]:
    """
    Convert PostGIS geometry (WKB) back to GeoJSON format.
    
    This is used when reading geometries from the database and
    serializing them for API responses.
    
    Args:
        wkb_element: GeoAlchemy2 WKBElement from database
    
    Returns:
        Dictionary containing GeoJSON representation
    
    Example:
        >>> geojson = geometry_to_geojson(db_region.geom)
        >>> print(geojson)
        {"type": "Polygon", "coordinates": [...]}
    """
    from geoalchemy2.shape import to_shape
    
    try:
        # Convert WKBElement to Shapely geometry
        shapely_geom = to_shape(wkb_element)
        
        # Convert Shapely to GeoJSON dict
        return {
            "type": shapely_geom.geom_type,
            "coordinates": list(shapely_geom.exterior.coords) if isinstance(shapely_geom, Polygon) else []
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to convert geometry to GeoJSON: {str(e)}"
        )


def calculate_area_hectares(wkb_element) -> float:
    """
    Calculate the area of a polygon in hectares.
    
    Note: For WGS84 (EPSG:4326), this is an approximation.
    For accurate area calculations, consider reprojecting to a local UTM zone.
    
    Args:
        wkb_element: GeoAlchemy2 WKBElement from database
    
    Returns:
        Area in hectares (approximate for WGS84)
    """
    from geoalchemy2.shape import to_shape
    
    shapely_geom = to_shape(wkb_element)
    
    # For WGS84, we need to convert square degrees to approximate hectares
    # This is a rough approximation - for production, use ST_Area with geography cast
    area_sq_degrees = shapely_geom.area
    
    # Approximate conversion (very rough, varies by latitude)
    # 1 degree ≈ 111 km at equator
    # 1 sq degree ≈ 12321 km² ≈ 1,232,100 hectares (at equator)
    area_hectares = area_sq_degrees * 1232100
    
    return round(area_hectares, 2)
