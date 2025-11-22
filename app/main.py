# app/main.py

from datetime import datetime, timezone

import requests

from typing import List 

from fastapi import FastAPI, HTTPException, status

from app.config import (
    APP_VERSION,
    SENSEBOX_IDS,
    OPENSENSEMAP_BASE_URL,
    TEMPERATURE_MAX_AGE_SECONDS,
)

# Create the FastAPI application object
app = FastAPI(
    title="HiveBox API",
    description="RESTful API for beekeepers based on openSenseMap data.",
    version=APP_VERSION,
)

# Define the /version endpoint
@app.get("/version")
def read_version() -> dict:
    """
    Return the current application version.
    """
    # This will be automatically converted to JSON: {"version": "0.0.1"}
    return {"version": APP_VERSION}

# Define the /temprature endpoint

@app.get("/temperature")
def read_temperature() -> dict:
    """
    Return current average temperature based on all senseBox data.

    Data must be no older than 1 hour.
    """
    try:
        avg_temp = get_average_temperature_from_senseboxes()
    except RuntimeError as exc:
        # If no recent data, return 503 Service Unavailable
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(exc),
        ) from exc

    return {
        "average_temperature": avg_temp,
        "unit": "°C",
    }

def fetch_box_data(box_id: str) -> dict:
    """
    Fetch data for a single senseBox from openSenseMap.

    :param box_id: The senseBox ID as a string.
    :return: Parsed JSON data (as a Python dict).
    """
    url = f"{OPENSENSEMAP_BASE_URL}/boxes/{box_id}"
    response = requests.get(url, timeout=10)
    response.raise_for_status()  # raise error if status code is not 200
    return response.json()


def parse_iso8601(date_str: str) -> datetime:
    """
    Parse an ISO8601 timestamp string into a timezone-aware datetime object.

    Example input: "2020-05-09T12:34:56.000Z"
    """
    # Replace 'Z' with '+00:00' so datetime understands it as UTC
    dt = datetime.fromisoformat(date_str.replace("Z", "+00:00"))
    return dt.astimezone(timezone.utc)


def is_recent(timestamp: datetime) -> bool:
    """
    Check if a given timestamp is not older than TEMPERATURE_MAX_AGE_SECONDS.

    :param timestamp: datetime object in UTC.
    :return: True if recent enough, False otherwise.
    """
    now = datetime.now(timezone.utc)
    age_seconds = (now - timestamp).total_seconds()
    return 0 <= age_seconds <= TEMPERATURE_MAX_AGE_SECONDS


def extract_recent_temperatures_from_box(box_data: dict) -> List[float]:
    """
    Extract recent temperature values from a senseBox JSON.

    :param box_data: JSON dict for a senseBox.
    :return: List of temperature values (floats) that are not older than 1 hour.
    """
    temperatures: List[float] = []

    sensors = box_data.get("sensors", [])

    for sensor in sensors:
        title = str(sensor.get("title", "")).lower()
        unit = str(sensor.get("unit", "")).lower()

        # Simple heuristic to detect temperature sensors
        is_temp_sensor = "temp" in title or unit in ("°c", "c", "degc")

        if not is_temp_sensor:
            continue

        last_measurement = sensor.get("lastMeasurement")
        if not last_measurement:
            continue

        value_str = last_measurement.get("value")
        timestamp_str = last_measurement.get("createdAt")

        if value_str is None or timestamp_str is None:
            continue

        try:
            value = float(value_str)
            timestamp = parse_iso8601(timestamp_str)
        except (ValueError, TypeError):
            # If conversion fails, skip this measurement
            continue

        if is_recent(timestamp):
            temperatures.append(value)

    return temperatures


def get_average_temperature_from_senseboxes() -> float:
    """
    Fetch temperature data from all configured senseBoxes and compute the average.

    :return: Average temperature in °C.
    :raises RuntimeError: If no recent temperature measurements are available.
    """
    all_temperatures: List[float] = []

    for box_id in SENSEBOX_IDS:
        box_data = fetch_box_data(box_id)
        temps = extract_recent_temperatures_from_box(box_data)
        all_temperatures.extend(temps)

    if not all_temperatures:
        raise RuntimeError("No recent temperature measurements available")

    return sum(all_temperatures) / len(all_temperatures)

