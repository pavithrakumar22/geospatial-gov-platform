"""
Geometry Validation & Conversion - Design Documentation

This module implements robust server-side geometry validation for the 
geospatial platform, ensuring data integrity and security.

===============================================================================
DESIGN CHOICES
===============================================================================

1. VALIDATION STRATEGY
-----------------------
Multi-layered validation approach:
   - Layer 1: Structure validation (GeoJSON format check)
   - Layer 2: Coordinate bounds validation (WGS84 limits)
   - Layer 3: Topology validation (using Shapely)
   - Layer 4: Type enforcement (Polygon only)

Rationale:
- Early rejection of malformed data reduces processing overhead
- Clear error messages help developers debug issues quickly
- Prevents invalid geometries from reaching the database

2. TECHNOLOGY STACK
-------------------
- Shapely: Industry-standard geometry validation library
- GeoAlchemy2: SQLAlchemy integration for PostGIS
- WKT (Well-Known Text): Standard geometry representation

Why Shapely?
- Battle-tested topology validation
- Comprehensive explain_validity() feedback
- GEOS library backend (same as PostGIS)
- Excellent performance

3. COORDINATE SYSTEM
--------------------
Enforced: EPSG:4326 (WGS84)

Rationale:
- Standard GPS coordinate system
- Universal compatibility with web mapping tools
- Direct frontend integration (Leaflet, Mapbox use WGS84)

Limitations:
- Area calculations in degrees (not meters)
- For accurate measurements, consider reprojecting to UTM

4. POLYGON-ONLY POLICY
-----------------------
Only simple Polygons are accepted.

Rejected:
- MultiPolygon (use separate regions instead)
- LineString (not a region)
- Point (not a region)

Rationale:
- Simpler data model
- Easier spatial queries
- Clearer business logic (one region = one polygon)

5. ERROR HANDLING
-----------------
Custom GeometryValidationError exception:
- Inherits from HTTPException
- Returns HTTP 400 (Bad Request)
- Provides clear, actionable error messages

Example errors:
- "Longitude 185.5 is out of bounds. Must be between -180 and 180"
- "Polygon must be simple (no self-intersections)"
- "Invalid polygon topology: Ring Self-intersection at point 77.5 12.9"

6. CONVERSION FLOW
------------------
Input:  GeoJSON dict → {"type": "Polygon", "coordinates": [...]}
↓
Step 1: Structure validation
↓
Step 2: Bounds validation
↓
Step 3: Parse to Shapely Polygon
↓
Step 4: Topology validation (is_valid, is_simple)
↓
Step 5: Convert to WKT string
↓
Step 6: Wrap in WKTElement with SRID=4326
↓
Output: WKTElement → Ready for SQLAlchemy insert

===============================================================================
USAGE EXAMPLES
===============================================================================

Example 1: Valid Polygon
-------------------------
geojson = {
    "type": "Polygon",
    "coordinates": [
        [
            [77.5, 12.9],
            [77.6, 12.9],
            [77.6, 13.0],
            [77.5, 13.0],
            [77.5, 12.9]  # Closed ring
        ]
    ]
}

wkt_elem = validate_and_convert_geometry(geojson)
# Returns: WKTElement('POLYGON ((77.5 12.9, ...))', srid=4326)

# Use in SQLAlchemy:
region = Region(name="Test", geom=wkt_elem, created_by=user_id)
db.add(region)
db.commit()


Example 2: Invalid Polygon (Self-Intersection)
-----------------------------------------------
geojson = {
    "type": "Polygon",
    "coordinates": [
        [
            [0, 0],
            [1, 1],
            [1, 0],
            [0, 1],  # Creates self-intersection
            [0, 0]
        ]
    ]
}

try:
    wkt_elem = validate_and_convert_geometry(geojson)
except GeometryValidationError as e:
    print(e.detail)
    # Output: "Invalid geometry: Invalid polygon topology: Self-intersection"


Example 3: Invalid Coordinates (Out of Bounds)
-----------------------------------------------
geojson = {
    "type": "Polygon",
    "coordinates": [
        [
            [200, 12.9],  # Longitude > 180
            [77.6, 12.9],
            [77.6, 13.0],
            [77.5, 13.0],
            [200, 12.9]
        ]
    ]
}

try:
    wkt_elem = validate_and_convert_geometry(geojson)
except GeometryValidationError as e:
    print(e.detail)
    # Output: "Invalid geometry: Longitude 200 is out of bounds..."


Example 4: Reading from Database
---------------------------------
from app.utils.geometry_utils import geometry_to_geojson

region = db.query(Region).filter(Region.id == region_id).first()
geojson = geometry_to_geojson(region.geom)

# Returns:
# {
#     "type": "Polygon",
#     "coordinates": [[[77.5, 12.9], ...]]
# }

===============================================================================
FASTAPI INTEGRATION
===============================================================================

The validate_and_convert_geometry() function is designed to be used
in FastAPI endpoints:

@router.post("/regions")
async def create_region(
    region_data: RegionCreate,
    db: Session = Depends(get_db)
):
    try:
        # Validate and convert geometry
        geom_wkt = validate_and_convert_geometry(region_data.geometry.model_dump())
        
        # Store in database
        region = Region(
            name=region_data.name,
            geom=geom_wkt,
            created_by=user_id
        )
        db.add(region)
        db.commit()
        
        return {"success": True}
        
    except GeometryValidationError:
        # Automatically returns HTTP 400 with error message
        raise

===============================================================================
TESTING CHECKLIST
===============================================================================

✓ Valid polygon → Should succeed
✓ Self-intersecting polygon → Should reject (HTTP 400)
✓ Unclosed polygon → Should reject (HTTP 400)
✓ Empty coordinates → Should reject (HTTP 400)
✓ Wrong type (MultiPolygon) → Should reject (HTTP 400)
✓ Out-of-bounds coordinates → Should reject (HTTP 400)
✓ Zero-area polygon → Should reject (HTTP 400)
✓ Malformed GeoJSON → Should reject (HTTP 400)

===============================================================================
FUTURE ENHANCEMENTS
===============================================================================

1. Area Validation
   - Reject polygons that are too small (< X hectares)
   - Reject polygons that are too large (> Y hectares)

2. Accurate Area Calculation
   - Use PostGIS ST_Area with geography cast
   - Or reproject to appropriate UTM zone

3. Simplification
   - Optional Douglas-Peucker simplification for large polygons
   - Reduce coordinate precision to reasonable levels

4. Spatial Validation
   - Check for overlaps with existing regions
   - Validate against administrative boundaries

===============================================================================
"""
