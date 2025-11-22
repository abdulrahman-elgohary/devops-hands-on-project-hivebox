# app/config.py

"""
Configuration values for the HiveBox app.
"""

# This is your app version using Semantic Versioning
APP_VERSION = "0.0.1"

# SenseBox IDs to use (you can adjust if needed)
SENSEBOX_IDS = [
    "5eba5fbad46fb8001b799786",
    "5c21ff8f919bf8001adf2488",
    "5ade1acf223bd80019a1011c",
]

# Base URL for openSenseMap API
OPENSENSEMAP_BASE_URL = "https://api.opensensemap.org"

# Maximum allowed age for temperature data (in seconds)
# 1 hour = 3600 seconds
TEMPERATURE_MAX_AGE_SECONDS = 3600