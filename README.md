# WeatherView — Weather Dashboard

## Problem and objective
Display current weather estimates and an accessible five-day forecast for a searched city without requiring users to consult several screens.

## Features
- Search city or postal code using Open-Meteo geocoding, with up to five location matches.
- Current temperature, apparent temperature, humidity, wind speed, recent precipitation and weather condition.
- WMO weather codes mapped to condition labels.
- Five-day daily high, low, rain probability, sunrise and sunset.
- Provider-controlled timezone; temperatures in Celsius and wind in km/h.
- Meaningful error messages for invalid searches and network failures.
- Clearly labelled offline demo with fictional values, NOT live weather.

## Setup
Python 3.10+; no API key or package installation is needed for this academic use. Run `python server.py` or double-click `run.bat`. Open **http://127.0.0.1:8004**. Live weather requires internet access.

## Architecture
Browser → Python server → HTTPS requests to Open-Meteo. Geocoding converts the search string to latitude and longitude; the forecast endpoint provides weather data. Python maps the response fields and condition codes to HTML. No database is needed for this application because weather is fetched per search.

API documentation and attribution:
- Geocoding: https://open-meteo.com/en/docs/geocoding-api
- Weather: https://open-meteo.com/en/docs
- Location data: GeoNames, via Open-Meteo.

## Demonstration
1. Search Dharwad, India or Bengaluru, India.
2. Select the correct match if several cities appear.
3. Explain conversion from city name to geographic coordinates, then weather request.
4. Show current conditions, daily forecast and source.
5. Try an invalid city and demonstrate graceful error handling.
6. If internet is unavailable, click Offline demo. Explain that its fictional data is for demonstrating the interface, not an actual forecast.

## Tests
Run `python -m unittest test_app -v`. Five tests cover the home page, demo data, mocked geocoding and forecast API responses, unmatched cities, failure handling, validation and weather codes. Actual live provider networking was not verified from the restricted development environment; test a live query on your laptop before the mock exam.

## Limitations
Weather estimates are model-based and may change. This is not a weather-warning system. It does not store search history or offer real-time alerts.
