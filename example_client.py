"""
VaanamWeather API - Example Client Application
Demonstrates how to use the API for various weather analysis tasks
"""

import requests
import json
from datetime import datetime, timedelta
from typing import Dict, List, Any
import pandas as pd

class VaanamWeatherClient:
    """
    Client library for VaanamWeather API
    
    Example:
        client = VaanamWeatherClient("http://localhost:8000")
        probability = client.get_heat_probability(13.0827, 80.2707, threshold=35)
    """
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        """Initialize client with API base URL"""
        self.base_url = base_url.rstrip("/")
        self.session = requests.Session()
        self.session.headers.update({"Content-Type": "application/json"})
    
    def health_check(self) -> Dict[str, Any]:
        """Check API health status"""
        response = self.session.get(f"{self.base_url}/api/health")
        response.raise_for_status()
        return response.json()
    
    def get_probability(
        self,
        latitude: float,
        longitude: float,
        variable: str,
        threshold: float,
        operator: str = "greater",
        start_date: str = None,
        end_date: str = None
    ) -> Dict[str, Any]:
        """
        Calculate probability of weather variable exceeding threshold
        
        Args:
            latitude: Latitude in degrees (-90 to 90)
            longitude: Longitude in degrees (-180 to 180)
            variable: Weather variable (temperature, precipitation, windspeed, humidity, pressure)
            threshold: Threshold value
            operator: Comparison operator (greater, less, equal)
            start_date: Start date (YYYY-MM-DD), defaults to 1 year ago
            end_date: End date (YYYY-MM-DD), defaults to today
        """
        if not start_date:
            start_date = (datetime.now() - timedelta(days=365)).strftime("%Y-%m-%d")
        if not end_date:
            end_date = datetime.now().strftime("%Y-%m-%d")
        
        payload = {
            "latitude": latitude,
            "longitude": longitude,
            "variable": variable,
            "threshold": threshold,
            "operator": operator,
            "start_date": start_date,
            "end_date": end_date
        }
        
        response = self.session.post(
            f"{self.base_url}/api/probability",
            json=payload,
            timeout=30
        )
        response.raise_for_status()
        return response.json()
    
    def get_timeseries(
        self,
        latitude: float,
        longitude: float,
        variable: str,
        start_date: str,
        end_date: str
    ) -> Dict[str, Any]:
        """Get historical time series data"""
        payload = {
            "latitude": latitude,
            "longitude": longitude,
            "variable": variable,
            "start_date": start_date,
            "end_date": end_date
        }
        
        response = self.session.post(
            f"{self.base_url}/api/timeseries",
            json=payload,
            timeout=30
        )
        response.raise_for_status()
        return response.json()
    
    def get_opendap_data(
        self,
        latitude: float,
        longitude: float,
        variable: str,
        start_date: str,
        end_date: str
    ) -> Dict[str, Any]:
        """Get data from NASA OPeNDAP"""
        params = {
            "lat": latitude,
            "lon": longitude,
            "variable": variable,
            "start_date": start_date,
            "end_date": end_date
        }
        
        response = self.session.get(
            f"{self.base_url}/api/opendap",
            params=params,
            timeout=30
        )
        response.raise_for_status()
        return response.json()
    
    def get_hydrology_data(self, latitude: float, longitude: float) -> Dict[str, Any]:
        """Get hydrology data from RODS"""
        params = {"lat": latitude, "lon": longitude}
        response = self.session.get(
            f"{self.base_url}/api/rods",
            params=params,
            timeout=30
        )
        response.raise_for_status()
        return response.json()
    
    def search_datasets(
        self,
        latitude: float,
        longitude: float,
        variable: str
    ) -> Dict[str, Any]:
        """Search for available datasets in NASA Earthdata"""
        params = {
            "lat": latitude,
            "lon": longitude,
            "variable": variable
        }
        
        response = self.session.get(
            f"{self.base_url}/api/earthdata",
            params=params,
            timeout=30
        )
        response.raise_for_status()
        return response.json()
    
    # Convenience methods for common use cases
    
    def get_heat_probability(
        self,
        latitude: float,
        longitude: float,
        threshold: float = 35,
        days: int = 365
    ) -> float:
        """Get probability of extreme heat"""
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        result = self.get_probability(
            latitude,
            longitude,
            "temperature",
            threshold,
            "greater",
            start_date.strftime("%Y-%m-%d"),
            end_date.strftime("%Y-%m-%d")
        )
        return result["probability_analysis"]["probability"]
    
    def get_drought_probability(
        self,
        latitude: float,
        longitude: float,
        threshold: float = 10,
        days: int = 365
    ) -> float:
        """Get probability of drought (low precipitation)"""
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        result = self.get_probability(
            latitude,
            longitude,
            "precipitation",
            threshold,
            "less",
            start_date.strftime("%Y-%m-%d"),
            end_date.strftime("%Y-%m-%d")
        )
        return result["probability_analysis"]["probability"]
    
    def get_weather_summary(
        self,
        latitude: float,
        longitude: float,
        days: int = 30
    ) -> Dict[str, Any]:
        """Get comprehensive weather summary for a location"""
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        # Get data for multiple variables
        variables = ["temperature", "precipitation", "humidity", "windspeed"]
        summary = {}
        
        for var in variables:
            try:
                result = self.get_timeseries(
                    latitude,
                    longitude,
                    var,
                    start_date.strftime("%Y-%m-%d"),
                    end_date.strftime("%Y-%m-%d")
                )
                
                if result["success"]:
                    values = [item["value"] for item in result["timeseries"]["data"]]
                    summary[var] = {
                        "mean": sum(values) / len(values),
                        "min": min(values),
                        "max": max(values),
                        "unit": result["timeseries"]["unit"]
                    }
            except Exception as e:
                print(f"Error fetching {var}: {e}")
        
        return summary
    
    def to_dataframe(self, timeseries_result: Dict[str, Any]) -> pd.DataFrame:
        """Convert timeseries result to pandas DataFrame"""
        if not timeseries_result.get("success"):
            raise ValueError("Invalid timeseries result")
        
        data = timeseries_result["timeseries"]["data"]
        df = pd.DataFrame(data)
        df["date"] = pd.to_datetime(df["date"])
        return df


# ============================================================================
# Example Usage Scripts
# ============================================================================

def example_1_basic_usage():
    """Example 1: Basic API usage"""
    print("\n" + "="*60)
    print("Example 1: Basic API Usage")
    print("="*60)
    
    client = VaanamWeatherClient("http://localhost:8000")
    
    # Health check
    health = client.health_check()
    print(f"\n✓ API Status: {health['status']}")
    
    # Get probability for Chennai, India
    result = client.get_probability(
        latitude=13.0827,
        longitude=80.2707,
        variable="temperature",
        threshold=35,
        operator="greater"
    )
    
    prob = result["probability_analysis"]["probability"]
    print(f"\n✓ Probability of temperature > 35°C in Chennai: {prob}%")
    print(f"  Mean temperature: {result['probability_analysis']['statistics']['mean']}°C")
    print(f"  Max temperature: {result['probability_analysis']['statistics']['max']}°C")


def example_2_multiple_locations():
    """Example 2: Compare multiple cities"""
    print("\n" + "="*60)
    print("Example 2: Compare Heat Risk Across Cities")
    print("="*60)
    
    client = VaanamWeatherClient("http://localhost:8000")
    
    cities = [
        {"name": "Chennai", "lat": 13.0827, "lon": 80.2707},
        {"name": "Delhi", "lat": 28.7041, "lon": 77.1025},
        {"name": "Mumbai", "lat": 19.0760, "lon": 72.8777},
        {"name": "Bangalore", "lat": 12.9716, "lon": 77.5946}
    ]
    
    print("\nHeat wave probability (temperature > 40°C):")
    for city in cities:
        try:
            prob = client.get_heat_probability(
                city["lat"],
                city["lon"],
                threshold=40,
                days=365
            )
            print(f"  {city['name']:12} : {prob:5.1f}%")
        except Exception as e:
            print(f"  {city['name']:12} : Error - {e}")


def example_3_drought_analysis():
    """Example 3: Drought risk assessment"""
    print("\n" + "="*60)
    print("Example 3: Agricultural Drought Risk Assessment")
    print("="*60)
    
    client = VaanamWeatherClient("http://localhost:8000")
    
    # Analyze drought probability for agricultural region
    lat, lon = 20.5937, 78.9629  # Central India
    
    # Get drought probability (precipitation < 5mm/day)
    drought_prob = client.get_drought_probability(
        lat, lon, threshold=5, days=90
    )
    
    print(f"\nLocation: {lat}, {lon}")
    print(f"Drought probability (precipitation < 5mm): {drought_prob:.1f}%")
    
    # Get hydrology data
    hydro_data = client.get_hydrology_data(lat, lon)
    
    if hydro_data["success"]:
        params = hydro_data["data"]["parameters"]
        print("\nCurrent hydrological conditions:")
        print(f"  Soil moisture: {params['soil_moisture']['value']} {params['soil_moisture']['unit']}")
        print(f"  Runoff: {params['runoff']['value']} {params['runoff']['unit']}")
        print(f"  Evapotranspiration: {params['evapotranspiration']['value']} {params['evapotranspiration']['unit']}")


def example_4_timeseries_analysis():
    """Example 4: Time series analysis and visualization"""
    print("\n" + "="*60)
    print("Example 4: Time Series Analysis")
    print("="*60)
    
    client = VaanamWeatherClient("http://localhost:8000")
    
    # Get 30 days of temperature data
    end_date = datetime.now()
    start_date = end_date - timedelta(days=30)
    
    result = client.get_timeseries(
        latitude=13.0827,
        longitude=80.2707,
        variable="temperature",
        start_date=start_date.strftime("%Y-%m-%d"),
        end_date=end_date.strftime("%Y-%m-%d")
    )
    
    # Convert to DataFrame
    df = client.to_dataframe(result)
    
    print(f"\nTemperature data for Chennai (last 30 days):")
    print(f"  Records: {len(df)}")
    print(f"  Average: {df['value'].mean():.1f}°C")
    print(f"  Minimum: {df['value'].min():.1f}°C")
    print(f"  Maximum: {df['value'].max():.1f}°C")
    print(f"  Std Dev: {df['value'].std():.1f}°C")
    
    print("\nFirst 5 records:")
    print(df.head())


def example_5_weather_summary():
    """Example 5: Comprehensive weather summary"""
    print("\n" + "="*60)
    print("Example 5: Comprehensive Weather Summary")
    print("="*60)
    
    client = VaanamWeatherClient("http://localhost:8000")
    
    # Get summary for New York
    summary = client.get_weather_summary(
        latitude=40.7128,
        longitude=-74.0060,
        days=30
    )
    
    print("\nWeather summary for New York (last 30 days):")
    for variable, stats in summary.items():
        print(f"\n{variable.capitalize()}:")
        print(f"  Mean: {stats['mean']:.1f} {stats['unit']}")
        print(f"  Min:  {stats['min']:.1f} {stats['unit']}")
        print(f"  Max:  {stats['max']:.1f} {stats['unit']}")


def example_6_data_sources():
    """Example 6: Explore different data sources"""
    print("\n" + "="*60)
    print("Example 6: Exploring Multiple Data Sources")
    print("="*60)
    
    client = VaanamWeatherClient("http://localhost:8000")
    
    lat, lon = 13.0827, 80.2707
    
    # Search available datasets
    datasets = client.search_datasets(lat, lon, "temperature")
    
    print(f"\nAvailable datasets for temperature at {lat}, {lon}:")
    if datasets["success"]:
        for dataset in datasets["data"]["matching_datasets"]:
            print(f"  - {dataset['name']}")
            print(f"    Coverage: {dataset['temporal_coverage']}")
            print(f"    Resolution: {dataset['spatial_resolution']}")


def example_7_error_handling():
    """Example 7: Proper error handling"""
    print("\n" + "="*60)
    print("Example 7: Error Handling")
    print("="*60)
    
    client = VaanamWeatherClient("http://localhost:8000")
    
    # Example of handling invalid input
    try:
        result = client.get_probability(
            latitude=100,  # Invalid latitude
            longitude=80.2707,
            variable="temperature",
            threshold=35
        )
    except requests.exceptions.HTTPError as e:
        print(f"\n✓ Caught validation error (expected): {e.response.status_code}")
    
    # Example of timeout handling
    try:
        original_timeout = client.session.timeout
        client.session.timeout = 0.001  # Very short timeout
        result = client.get_probability(
            latitude=13.0827,
            longitude=80.2707,
            variable="temperature",
            threshold=35
        )
    except requests.exceptions.Timeout:
        print("✓ Caught timeout error (expected)")
    except Exception as e:
        print(f"✓ Request handling working properly")


# ============================================================================
# Main
# ============================================================================

def main():
    """Run all examples"""
    print("\n" + "="*60)
    print("VaanamWeather API - Example Client")
    print("="*60)
    
    try:
        example_1_basic_usage()
        example_2_multiple_locations()
        example_3_drought_analysis()
        example_4_timeseries_analysis()
        example_5_weather_summary()
        example_6_data_sources()
        example_7_error_handling()
        
        print("\n" + "="*60)
        print("✅ All examples completed successfully!")
        print("="*60 + "\n")
        
    except requests.exceptions.ConnectionError:
        print("\n❌ Error: Could not connect to API")
        print("   Make sure the API is running at http://localhost:8000")
        print("   Start it with: python main.py")
    except Exception as e:
        print(f"\n❌ Error: {e}")


if __name__ == "__main__":
    main()