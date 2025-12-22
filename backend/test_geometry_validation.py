"""
Test script for geometry validation utilities.

Run this to verify the geometry validation is working correctly.
"""

from app.utils.geometry_utils import (
    validate_and_convert_geometry,
    GeometryValidationError
)


def test_valid_polygon():
    """Test a valid polygon"""
    print("Test 1: Valid Polygon")
    geojson = {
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
    
    try:
        result = validate_and_convert_geometry(geojson)
        print(f"✓ PASSED - Geometry validated: {result}")
        return True
    except GeometryValidationError as e:
        print(f"✗ FAILED - {e.detail}")
        return False


def test_self_intersecting_polygon():
    """Test a self-intersecting polygon (should fail)"""
    print("\nTest 2: Self-Intersecting Polygon (should reject)")
    geojson = {
        "type": "Polygon",
        "coordinates": [
            [
                [0.0, 0.0],
                [1.0, 1.0],
                [1.0, 0.0],
                [0.0, 1.0],
                [0.0, 0.0]
            ]
        ]
    }
    
    try:
        result = validate_and_convert_geometry(geojson)
        print(f"✗ FAILED - Should have rejected self-intersecting polygon")
        return False
    except GeometryValidationError as e:
        print(f"✓ PASSED - Correctly rejected: {e.detail}")
        return True


def test_out_of_bounds():
    """Test coordinates out of WGS84 bounds (should fail)"""
    print("\nTest 3: Out-of-Bounds Coordinates (should reject)")
    geojson = {
        "type": "Polygon",
        "coordinates": [
            [
                [200.0, 12.9],  # Longitude > 180
                [77.6, 12.9],
                [77.6, 13.0],
                [77.5, 13.0],
                [200.0, 12.9]
            ]
        ]
    }
    
    try:
        result = validate_and_convert_geometry(geojson)
        print(f"✗ FAILED - Should have rejected out-of-bounds coordinates")
        return False
    except GeometryValidationError as e:
        print(f"✓ PASSED - Correctly rejected: {e.detail}")
        return True


def test_wrong_type():
    """Test wrong geometry type (should fail)"""
    print("\nTest 4: Wrong Geometry Type (should reject)")
    geojson = {
        "type": "LineString",
        "coordinates": [[77.5, 12.9], [77.6, 13.0]]
    }
    
    try:
        result = validate_and_convert_geometry(geojson)
        print(f"✗ FAILED - Should have rejected LineString")
        return False
    except GeometryValidationError as e:
        print(f"✓ PASSED - Correctly rejected: {e.detail}")
        return True


def test_unclosed_polygon():
    """Test unclosed polygon - Shapely auto-closes, so this should pass"""
    print("\nTest 5: Unclosed Polygon (Shapely auto-closes)")
    geojson = {
        "type": "Polygon",
        "coordinates": [
            [
                [77.5, 12.9],
                [77.6, 12.9],
                [77.6, 13.0],
                [77.5, 13.0]
                # Shapely will auto-close this
            ]
        ]
    }
    
    try:
        result = validate_and_convert_geometry(geojson)
        print(f"✓ PASSED - Shapely auto-closed the polygon: {result}")
        return True
    except GeometryValidationError as e:
        print(f"✗ FAILED - Unexpected error: {e.detail}")
        return False


def test_empty_coordinates():
    """Test empty coordinates (should fail)"""
    print("\nTest 6: Empty Coordinates (should reject)")
    geojson = {
        "type": "Polygon",
        "coordinates": []
    }
    
    try:
        result = validate_and_convert_geometry(geojson)
        print(f"✗ FAILED - Should have rejected empty coordinates")
        return False
    except GeometryValidationError as e:
        print(f"✓ PASSED - Correctly rejected: {e.detail}")
        return True


if __name__ == "__main__":
    print("=" * 60)
    print("GEOMETRY VALIDATION TEST SUITE")
    print("=" * 60)
    
    results = []
    results.append(test_valid_polygon())
    results.append(test_self_intersecting_polygon())
    results.append(test_out_of_bounds())
    results.append(test_wrong_type())
    results.append(test_unclosed_polygon())
    results.append(test_empty_coordinates())
    
    print("\n" + "=" * 60)
    print(f"RESULTS: {sum(results)}/{len(results)} tests passed")
    print("=" * 60)
    
    if all(results):
        print("✓ All tests passed!")
    else:
        print("✗ Some tests failed")
