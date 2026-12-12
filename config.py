"""
Configuration settings for Indiana Resource Lookup application
"""

# Data file paths
DATA_DIR = 'static/utilities/data'
TRUSTEE_DATA_FILE = f'{DATA_DIR}/indiana_township_trustees.json'
FOOD_PANTRY_FILE = f'{DATA_DIR}/indiana_food_pantries.json'
# 17 MB and only read by the server, so keep it out of the public static folder
TOWNSHIP_GEO_FILE = 'utilities/data/indiana_townships.geojson'
# ZIP -> [lat, lon] of its post-office town, from GeoNames (CC BY 4.0, credited in the footer), so ZIP search skips OpenStreetMap
ZIP_POINTS_FILE = 'utilities/data/indiana_zip_points.json'
COUNTY_BBOX_FILE = f'{DATA_DIR}/counties_bounding_boxes.json'

# External API settings
NOMINATIM_BASE_URL = 'https://nominatim.openstreetmap.org/search'
NOMINATIM_USER_AGENT = 'Indiana Resource Lookup'
NOMINATIM_TIMEOUT = 10  # seconds

# Indiana geographic bounds (for validation)
INDIANA_LAT_MIN = 37.8
INDIANA_LAT_MAX = 41.8
INDIANA_LON_MIN = -88.1
INDIANA_LON_MAX = -84.8

# Flask server settings
FLASK_HOST = '0.0.0.0'
FLASK_PORT = 5000
