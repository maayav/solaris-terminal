"""Sample event data fixtures for testing."""

from datetime import datetime, timedelta
from typing import Any

# Sample GDELT event data for testing
SAMPLE_EVENTS_DATA: list[dict[str, Any]] = [
    {
        "id": 1000000001,
        "date": datetime(2024, 1, 15, 10, 0, 0),
        "datetime_added": datetime(2024, 1, 15, 12, 0, 0),
        "source_url": "https://example.com/news/article1",
        "source_name": "example.com",
        "actor1_code": "USA",
        "actor1_name": "United States",
        "actor1_country_code": "USA",
        "actor2_code": "CHN",
        "actor2_name": "China",
        "actor2_country_code": "CHN",
        "event_code": "010",
        "event_base_code": "01",
        "event_root_code": "0",
        "quad_class": 1,
        "goldstein_scale": 3.0,
        "num_mentions": 25,
        "num_sources": 5,
        "num_articles": 10,
        "avg_tone": 2.5,
        "action_geo_type": 3,
        "action_geo_full_name": "Washington, DC, United States",
        "action_geo_country_code": "US",
        "action_geo_adm1_code": "USDC",
        "action_geo_lat": 38.9072,
        "action_geo_lon": -77.0369,
        "action_geo_feature_id": "12345",
    },
    {
        "id": 1000000002,
        "date": datetime(2024, 1, 15, 9, 30, 0),
        "datetime_added": datetime(2024, 1, 15, 11, 30, 0),
        "source_url": "https://example.com/news/article2",
        "source_name": "example.com",
        "actor1_code": "RUS",
        "actor1_name": "Russia",
        "actor1_country_code": "RUS",
        "actor2_code": "UKR",
        "actor2_name": "Ukraine",
        "actor2_country_code": "UKR",
        "event_code": "193",
        "event_base_code": "19",
        "event_root_code": "1",
        "quad_class": 4,
        "goldstein_scale": -5.0,
        "num_mentions": 150,
        "num_sources": 30,
        "num_articles": 75,
        "avg_tone": -3.2,
        "action_geo_type": 3,
        "action_geo_full_name": "Kyiv, Ukraine",
        "action_geo_country_code": "UA",
        "action_geo_adm1_code": "UP12",
        "action_geo_lat": 50.4501,
        "action_geo_lon": 30.5234,
        "action_geo_feature_id": "67890",
    },
    {
        "id": 1000000003,
        "date": datetime(2024, 1, 15, 8, 0, 0),
        "datetime_added": datetime(2024, 1, 15, 10, 0, 0),
        "source_url": "https://example.com/news/article3",
        "source_name": "example.com",
        "actor1_code": "GBR",
        "actor1_name": "United Kingdom",
        "actor1_country_code": "GBR",
        "actor2_code": "FRA",
        "actor2_name": "France",
        "actor2_country_code": "FRA",
        "event_code": "042",
        "event_base_code": "04",
        "event_root_code": "0",
        "quad_class": 2,
        "goldstein_scale": 5.5,
        "num_mentions": 45,
        "num_sources": 8,
        "num_articles": 20,
        "avg_tone": 1.8,
        "action_geo_type": 3,
        "action_geo_full_name": "London, United Kingdom",
        "action_geo_country_code": "GB",
        "action_geo_adm1_code": "UKENG",
        "action_geo_lat": 51.5074,
        "action_geo_lon": -0.1278,
        "action_geo_feature_id": "11111",
    },
    {
        "id": 1000000004,
        "date": datetime(2024, 1, 15, 7, 0, 0),
        "datetime_added": datetime(2024, 1, 15, 9, 0, 0),
        "source_url": "https://example.com/news/article4",
        "source_name": "example.com",
        "actor1_code": "JPN",
        "actor1_name": "Japan",
        "actor1_country_code": "JPN",
        "actor2_code": "KOR",
        "actor2_name": "South Korea",
        "actor2_country_code": "KOR",
        "event_code": "036",
        "event_base_code": "03",
        "event_root_code": "0",
        "quad_class": 2,
        "goldstein_scale": 4.0,
        "num_mentions": 30,
        "num_sources": 6,
        "num_articles": 15,
        "avg_tone": 0.5,
        "action_geo_type": 3,
        "action_geo_full_name": "Tokyo, Japan",
        "action_geo_country_code": "JP",
        "action_geo_adm1_code": "JA40",
        "action_geo_lat": 35.6762,
        "action_geo_lon": 139.6503,
        "action_geo_feature_id": "22222",
    },
    {
        "id": 1000000005,
        "date": datetime(2024, 1, 15, 6, 0, 0),
        "datetime_added": datetime(2024, 1, 15, 8, 0, 0),
        "source_url": "https://example.com/news/article5",
        "source_name": "example.com",
        "actor1_code": "IND",
        "actor1_name": "India",
        "actor1_country_code": "IND",
        "actor2_code": "PAK",
        "actor2_name": "Pakistan",
        "actor2_country_code": "PAK",
        "event_code": "112",
        "event_base_code": "11",
        "event_root_code": "1",
        "quad_class": 3,
        "goldstein_scale": -2.0,
        "num_mentions": 80,
        "num_sources": 15,
        "num_articles": 40,
        "avg_tone": -1.5,
        "action_geo_type": 3,
        "action_geo_full_name": "New Delhi, India",
        "action_geo_country_code": "IN",
        "action_geo_adm1_code": "IN07",
        "action_geo_lat": 28.6139,
        "action_geo_lon": 77.2090,
        "action_geo_feature_id": "33333",
    },
    {
        "id": 1000000006,
        "date": datetime(2024, 1, 15, 5, 0, 0),
        "datetime_added": datetime(2024, 1, 15, 7, 0, 0),
        "source_url": "https://example.com/news/article6",
        "source_name": "example.com",
        "actor1_code": "DEU",
        "actor1_name": "Germany",
        "actor1_country_code": "DEU",
        "actor2_code": "FRA",
        "actor2_name": "France",
        "actor2_country_code": "FRA",
        "event_code": "030",
        "event_base_code": "03",
        "event_root_code": "0",
        "quad_class": 1,
        "goldstein_scale": 4.5,
        "num_mentions": 20,
        "num_sources": 4,
        "num_articles": 8,
        "avg_tone": 3.0,
        "action_geo_type": 3,
        "action_geo_full_name": "Berlin, Germany",
        "action_geo_country_code": "DE",
        "action_geo_adm1_code": "GM16",
        "action_geo_lat": 52.5200,
        "action_geo_lon": 13.4050,
        "action_geo_feature_id": "44444",
    },
    {
        "id": 1000000007,
        "date": datetime(2024, 1, 15, 4, 0, 0),
        "datetime_added": datetime(2024, 1, 15, 6, 0, 0),
        "source_url": "https://example.com/news/article7",
        "source_name": "example.com",
        "actor1_code": "BRA",
        "actor1_name": "Brazil",
        "actor1_country_code": "BRA",
        "actor2_code": "ARG",
        "actor2_name": "Argentina",
        "actor2_country_code": "ARG",
        "event_code": "043",
        "event_base_code": "04",
        "event_root_code": "0",
        "quad_class": 2,
        "goldstein_scale": 5.0,
        "num_mentions": 35,
        "num_sources": 7,
        "num_articles": 18,
        "avg_tone": 1.2,
        "action_geo_type": 3,
        "action_geo_full_name": "Brasilia, Brazil",
        "action_geo_country_code": "BR",
        "action_geo_adm1_code": "BR07",
        "action_geo_lat": -15.7975,
        "action_geo_lon": -47.8919,
        "action_geo_feature_id": "55555",
    },
    {
        "id": 1000000008,
        "date": datetime(2024, 1, 15, 3, 0, 0),
        "datetime_added": datetime(2024, 1, 15, 5, 0, 0),
        "source_url": "https://example.com/news/article8",
        "source_name": "example.com",
        "actor1_code": "AUS",
        "actor1_name": "Australia",
        "actor1_country_code": "AUS",
        "actor2_code": "CHN",
        "actor2_name": "China",
        "actor2_country_code": "CHN",
        "event_code": "020",
        "event_base_code": "02",
        "event_root_code": "0",
        "quad_class": 1,
        "goldstein_scale": 3.5,
        "num_mentions": 55,
        "num_sources": 10,
        "num_articles": 25,
        "avg_tone": 0.8,
        "action_geo_type": 3,
        "action_geo_full_name": "Canberra, Australia",
        "action_geo_country_code": "AU",
        "action_geo_adm1_code": "AS02",
        "action_geo_lat": -35.2809,
        "action_geo_lon": 149.1300,
        "action_geo_feature_id": "66666",
    },
    {
        "id": 1000000009,
        "date": datetime(2024, 1, 15, 2, 0, 0),
        "datetime_added": datetime(2024, 1, 15, 4, 0, 0),
        "source_url": "https://example.com/news/article9",
        "source_name": "example.com",
        "actor1_code": "ISR",
        "actor1_name": "Israel",
        "actor1_country_code": "ISR",
        "actor2_code": "PSE",
        "actor2_name": "Palestine",
        "actor2_country_code": "PSE",
        "event_code": "194",
        "event_base_code": "19",
        "event_root_code": "1",
        "quad_class": 4,
        "goldstein_scale": -6.0,
        "num_mentions": 200,
        "num_sources": 40,
        "num_articles": 100,
        "avg_tone": -4.5,
        "action_geo_type": 3,
        "action_geo_full_name": "Jerusalem, Israel",
        "action_geo_country_code": "IL",
        "action_geo_adm1_code": "IS00",
        "action_geo_lat": 31.7683,
        "action_geo_lon": 35.2137,
        "action_geo_feature_id": "77777",
    },
    {
        "id": 1000000010,
        "date": datetime(2024, 1, 15, 1, 0, 0),
        "datetime_added": datetime(2024, 1, 15, 3, 0, 0),
        "source_url": "https://example.com/news/article10",
        "source_name": "example.com",
        "actor1_code": "CAN",
        "actor1_name": "Canada",
        "actor1_country_code": "CAN",
        "actor2_code": "USA",
        "actor2_name": "United States",
        "actor2_country_code": "USA",
        "event_code": "032",
        "event_base_code": "03",
        "event_root_code": "0",
        "quad_class": 1,
        "goldstein_scale": 4.0,
        "num_mentions": 40,
        "num_sources": 8,
        "num_articles": 20,
        "avg_tone": 2.0,
        "action_geo_type": 3,
        "action_geo_full_name": "Ottawa, Canada",
        "action_geo_country_code": "CA",
        "action_geo_adm1_code": "CA08",
        "action_geo_lat": 45.4215,
        "action_geo_lon": -75.6972,
        "action_geo_feature_id": "88888",
    },
]


# Sample events by quad class
QUAD_CLASS_COOPERATION_EVENTS = [
    event for event in SAMPLE_EVENTS_DATA if event["quad_class"] in [1, 2]
]

QUAD_CLASS_CONFLICT_EVENTS = [
    event for event in SAMPLE_EVENTS_DATA if event["quad_class"] in [3, 4]
]

# Sample events by Goldstein scale
POSITIVE_GOLDSTEIN_EVENTS = [
    event for event in SAMPLE_EVENTS_DATA
    if event["goldstein_scale"] is not None and event["goldstein_scale"] > 0
]

NEGATIVE_GOLDSTEIN_EVENTS = [
    event for event in SAMPLE_EVENTS_DATA
    if event["goldstein_scale"] is not None and event["goldstein_scale"] < 0
]

# Sample events by geographic region
NORTH_AMERICA_EVENTS = [
    event for event in SAMPLE_EVENTS_DATA
    if event["action_geo_country_code"] in ["US", "CA"]
]

EUROPE_EVENTS = [
    event for event in SAMPLE_EVENTS_DATA
    if event["action_geo_country_code"] in ["GB", "DE", "FR", "UA"]
]

ASIA_EVENTS = [
    event for event in SAMPLE_EVENTS_DATA
    if event["action_geo_country_code"] in ["JP", "IN", "IL"]
]

# Bounding boxes for testing
BOUNDING_BOXES: dict[str, dict[str, float]] = {
    "washington_dc": {
        "min_lat": 38.8,
        "max_lat": 39.0,
        "min_lon": -77.2,
        "max_lon": -76.8,
    },
    "europe": {
        "min_lat": 35.0,
        "max_lat": 60.0,
        "min_lon": -10.0,
        "max_lon": 40.0,
    },
    "asia": {
        "min_lat": 10.0,
        "max_lat": 50.0,
        "min_lon": 60.0,
        "max_lon": 150.0,
    },
    "north_america": {
        "min_lat": 25.0,
        "max_lat": 50.0,
        "min_lon": -130.0,
        "max_lon": -60.0,
    },
    "empty_area": {
        "min_lat": 0.0,
        "max_lat": 1.0,
        "min_lon": 0.0,
        "max_lon": 1.0,
    },
}


def get_events_in_bbox(bbox: dict[str, float]) -> list[dict[str, Any]]:
    """Get sample events that fall within a bounding box.
    
    Args:
        bbox: Bounding box with min_lat, max_lat, min_lon, max_lon.
        
    Returns:
        List of events within the bounding box.
    """
    return [
        event for event in SAMPLE_EVENTS_DATA
        if (event["action_geo_lat"] is not None and
            event["action_geo_lon"] is not None and
            bbox["min_lat"] <= event["action_geo_lat"] <= bbox["max_lat"] and
            bbox["min_lon"] <= event["action_geo_lon"] <= bbox["max_lon"])
    ]


def get_events_by_country(country_code: str) -> list[dict[str, Any]]:
    """Get sample events for a specific country.
    
    Args:
        country_code: ISO country code.
        
    Returns:
        List of events in the country.
    """
    return [
        event for event in SAMPLE_EVENTS_DATA
        if event["action_geo_country_code"] == country_code
    ]


def get_events_by_date_range(
    start_date: datetime,
    end_date: datetime,
) -> list[dict[str, Any]]:
    """Get sample events within a date range.
    
    Args:
        start_date: Start of date range.
        end_date: End of date range.
        
    Returns:
        List of events within the date range.
    """
    return [
        event for event in SAMPLE_EVENTS_DATA
        if start_date <= event["date"] <= end_date
    ]


def get_events_by_goldstein_range(
    min_score: float,
    max_score: float,
) -> list[dict[str, Any]]:
    """Get sample events within a Goldstein scale range.
    
    Args:
        min_score: Minimum Goldstein score.
        max_score: Maximum Goldstein score.
        
    Returns:
        List of events within the Goldstein range.
    """
    return [
        event for event in SAMPLE_EVENTS_DATA
        if (event["goldstein_scale"] is not None and
            min_score <= event["goldstein_scale"] <= max_score)
    ]
