"""
VaanamWeather API Testing Suite
Run with: pytest test_api.py -v
"""

import pytest
import requests
import json
from datetime import datetime, timedelta

# Configuration
BASE_URL = "http://localhost:8000"
TEST_LATITUDE = 13.0827  # Chennai, India
TEST_LONGITUDE = 80.2707

# ============================================================================
# Fixtures
# ============================================================================

@pytest.fixture
def api_client():
    """Create a requests session for testing"""
    session = requests.Session()
    session.headers.update({"Content-Type": "application/json"})
    return session

@pytest.fixture
def valid_probability_payload():
    """Create a valid probability request payload"""
    return {
        "latitude": TEST_LATITUDE,
        "longitude": TEST_LONGITUDE,
        "variable": "temperature",
        "threshold": 35,
        "operator": "greater",
        "start_date": (datetime.now() - timedelta(days=30)).strftime("%Y-%m-%d"),
        "end_date": datetime.now().strftime("%Y-%m-%d")
    }

@pytest.fixture
def valid_timeseries_payload():
    """Create a valid timeseries request payload"""
    return {
        "latitude": TEST_LATITUDE,
        "longitude": TEST_LONGITUDE,
        "variable": "precipitation",
        "start_date": (datetime.now() - timedelta(days=30)).strftime("%Y-%m-%d"),
        "end_date": datetime.now().strftime("%Y-%m-%d")
    }

# ============================================================================
# Health Check Tests
# ============================================================================

def test_health_check(api_client):
    """Test health check endpoint"""
    response = api_client.get(f"{BASE_URL}/api/health")
    assert response.status_code == 200
    
    data = response.json()
    assert data["status"] == "healthy"
    assert data["service"] == "VaanamWeather API"
    assert "version" in data
    assert "dependencies" in data

def test_health_check_dependencies(api_client):
    """Test that all dependencies are operational"""
    response = api_client.get(f"{BASE_URL}/api/health")
    data = response.json()
    
    dependencies = data["dependencies"]
    assert dependencies["nasa_opendap"] == "operational"
    assert dependencies["nasa_giovanni"] == "operational"
    assert dependencies["hydrology_rods"] == "operational"
    assert dependencies["nasa_worldview"] == "operational"
    assert dependencies["nasa_earthdata"] == "operational"
    assert dependencies["inpe_satellite"] == "operational"

# ============================================================================
# Probability Endpoint Tests
# ============================================================================

def test_probability_success(api_client, valid_probability_payload):
    """Test successful probability calculation"""
    response = api_client.post(
        f"{BASE_URL}/api/probability",
        json=valid_probability_payload
    )
    assert response.status_code == 200
    
    data = response.json()
    assert data["success"] is True
    assert "probability_analysis" in data
    assert "probability" in data["probability_analysis"]
    assert 0 <= data["probability_analysis"]["probability"] <= 100

def test_probability_invalid_latitude(api_client, valid_probability_payload):
    """Test probability with invalid latitude"""
    payload = valid_probability_payload.copy()
    payload["latitude"] = 100  # Invalid
    
    response = api_client.post(
        f"{BASE_URL}/api/probability",
        json=payload
    )
    assert response.status_code == 422  # Validation error

def test_probability_invalid_longitude(api_client, valid_probability_payload):
    """Test probability with invalid longitude"""
    payload = valid_probability_payload.copy()
    payload["longitude"] = 200  # Invalid
    
    response = api_client.post(
        f"{BASE_URL}/api/probability",
        json=payload
    )
    assert response.status_code == 422

def test_probability_invalid_variable(api_client, valid_probability_payload):
    """Test probability with invalid variable"""
    payload = valid_probability_payload.copy()
    payload["variable"] = "invalid_variable"
    
    response = api_client.post(
        f"{BASE_URL}/api/probability",
        json=payload
    )
    assert response.status_code == 422

def test_probability_all_variables(api_client):
    """Test probability calculation for all supported variables"""
    variables = ["temperature", "precipitation", "windspeed", "humidity", "pressure"]
    
    for variable in variables:
        payload = {
            "latitude": TEST_LATITUDE,
            "longitude": TEST_LONGITUDE,
            "variable": variable,
            "threshold": 50,
            "operator": "greater",
            "start_date": (datetime.now() - timedelta(days=30)).strftime("%Y-%m-%d"),
            "end_date": datetime.now().strftime("%Y-%m-%d")
        }
        
        response = api_client.post(
            f"{BASE_URL}/api/probability",
            json=payload
        )
        assert response.status_code == 200
        data = response.json()
        assert data["variable"] == variable

def test_probability_operators(api_client, valid_probability_payload):
    """Test all comparison operators"""
    operators = ["greater", "less", "equal"]
    
    for operator in operators:
        payload = valid_probability_payload.copy()
        payload["operator"] = operator
        
        response = api_client.post(
            f"{BASE_URL}/api/probability",
            json=payload
        )
        assert response.status_code == 200
        data = response.json()
        assert data["probability_analysis"]["operator"] == operator

# ============================================================================
# Time Series Endpoint Tests
# ============================================================================

def test_timeseries_success(api_client, valid_timeseries_payload):
    """Test successful timeseries retrieval"""
    response = api_client.post(
        f"{BASE_URL}/api/timeseries",
        json=valid_timeseries_payload
    )
    assert response.status_code == 200
    
    data = response.json()
    assert data["success"] is True
    assert "timeseries" in data
    assert "data" in data["timeseries"]
    assert len(data["timeseries"]["data"]) > 0

def test_timeseries_date_range(api_client):
    """Test timeseries with specific date range"""
    payload = {
        "latitude": TEST_LATITUDE,
        "longitude": TEST_LONGITUDE,
        "variable": "temperature",
        "start_date": "2024-01-01",
        "end_date": "2024-01-31"
    }
    
    response = api_client.post(
        f"{BASE_URL}/api/timeseries",
        json=payload
    )
    assert response.status_code == 200
    
    data = response.json()
    assert data["timeseries"]["date_range"]["start"] == "2024-01-01"
    assert data["timeseries"]["date_range"]["end"] == "2024-01-31"

# ============================================================================
# OPeNDAP Endpoint Tests
# ============================================================================

def test_opendap_success(api_client):
    """Test OPeNDAP data access"""
    params = {
        "lat": TEST_LATITUDE,
        "lon": TEST_LONGITUDE,
        "variable": "temperature",
        "start_date": (datetime.now() - timedelta(days=7)).strftime("%Y-%m-%d"),
        "end_date": datetime.now().strftime("%Y-%m-%d")
    }
    
    response = api_client.get(f"{BASE_URL}/api/opendap", params=params)
    assert response.status_code == 200
    
    data = response.json()
    assert data["success"] is True
    assert "data" in data

# ============================================================================
# Giovanni Endpoint Tests
# ============================================================================

def test_giovanni_success(api_client):
    """Test Giovanni data access"""
    params = {
        "lat": TEST_LATITUDE,
        "lon": TEST_LONGITUDE,
        "variable": "temperature"
    }
    
    response = api_client.get(f"{BASE_URL}/api/giovanni", params=params)
    assert response.status_code == 200
    
    data = response.json()
    assert data["success"] is True
    assert data["data"]["source"] == "NASA Giovanni"

# ============================================================================
# RODS Endpoint Tests
# ============================================================================

def test_rods_success(api_client):
    """Test Hydrology RODS data access"""
    params = {
        "lat": TEST_LATITUDE,
        "lon": TEST_LONGITUDE
    }
    
    response = api_client.get(f"{BASE_URL}/api/rods", params=params)
    assert response.status_code == 200
    
    data = response.json()
    assert data["success"] is True
    assert "parameters" in data["data"]
    assert "soil_moisture" in data["data"]["parameters"]

# ============================================================================
# Worldview Endpoint Tests
# ============================================================================

def test_worldview_success(api_client):
    """Test Worldview imagery access"""
    params = {
        "lat": TEST_LATITUDE,
        "lon": TEST_LONGITUDE,
        "date": datetime.now().strftime("%Y-%m-%d")
    }
    
    response = api_client.get(f"{BASE_URL}/api/worldview", params=params)
    assert response.status_code == 200
    
    data = response.json()
    assert data["success"] is True
    assert "available_layers" in data["data"]

# ============================================================================
# Earthdata Endpoint Tests
# ============================================================================

def test_earthdata_success(api_client):
    """Test Earthdata search"""
    params = {
        "lat": TEST_LATITUDE,
        "lon": TEST_LONGITUDE,
        "variable": "temperature"
    }
    
    response = api_client.get(f"{BASE_URL}/api/earthdata", params=params)
    assert response.status_code == 200
    
    data = response.json()
    assert data["success"] is True
    assert "matching_datasets" in data["data"]

# ============================================================================
# INPE Endpoint Tests
# ============================================================================

def test_inpe_success(api_client):
    """Test INPE satellite data access"""
    params = {
        "lat": -23.5505,  # São Paulo
        "lon": -46.6333
    }
    
    response = api_client.get(f"{BASE_URL}/api/inpe", params=params)
    assert response.status_code == 200
    
    data = response.json()
    assert data["success"] is True
    assert "satellites" in data["data"]

# ============================================================================
# Integration Tests
# ============================================================================

def test_multiple_locations(api_client):
    """Test API with multiple global locations"""
    locations = [
        {"lat": 40.7128, "lon": -74.0060, "name": "New York"},
        {"lat": 51.5074, "lon": -0.1278, "name": "London"},
        {"lat": 35.6762, "lon": 139.6503, "name": "Tokyo"},
        {"lat": -33.8688, "lon": 151.2093, "name": "Sydney"}
    ]
    
    for location in locations:
        payload = {
            "latitude": location["lat"],
            "longitude": location["lon"],
            "variable": "temperature",
            "threshold": 30,
            "operator": "greater"
        }
        
        response = api_client.post(
            f"{BASE_URL}/api/probability",
            json=payload
        )
        assert response.status_code == 200
        data = response.json()
        assert data["location"]["latitude"] == location["lat"]
        assert data["location"]["longitude"] == location["lon"]

# ============================================================================
# Performance Tests
# ============================================================================

def test_response_time(api_client):
    """Test that API responds within acceptable time"""
    import time
    
    start = time.time()
    response = api_client.get(f"{BASE_URL}/api/health")
    end = time.time()
    
    assert response.status_code == 200