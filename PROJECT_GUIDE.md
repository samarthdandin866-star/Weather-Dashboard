# Weather Dashboard — WeatherView

**Introduction:** WeatherView retrieves model-based current conditions and a five-day forecast for a searched city. It first uses a geocoding API to find geographic coordinates and then a weather API to request data for them.

**Problem:** Users want to see current conditions, temperature and daily forecast in a single interface.

**Architecture:** Browser search → Python backend → Open-Meteo geocoding API → forecast API → rendered weather dashboard.

**Main algorithm:** Search name → latitude/longitude → query the weather service → decode JSON → map WMO weather code to text → display values and forecast. When external networking fails, show a clear error and offer the labelled offline example.

**Demo:** Search Dharwad or Bengaluru, choose the match, show temperature/humidity/wind/forecast. If offline, use the fictional sample page and explicitly label it as offline data.

**Viva questions**
- What is an API? A defined interface for communicating with a service.
- What is geocoding? Translating a place name into latitude and longitude.
- What is JSON? A lightweight, text-based data interchange format.
- Which API is used? Open-Meteo geocoding and forecast APIs.
- How does the dashboard handle failure? Timeout/connection errors are caught and an error message appears; the offline sample is labelled.
- Why no database? Weather is fetched for each request and the app does not need persistence.
