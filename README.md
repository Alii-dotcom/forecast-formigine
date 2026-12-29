# Formigine Weather Forecast

A lightweight local weather dashboard for Formigine (MO) built with Python and vanilla HTML/CSS/JS. It fetches live data, last week's temperatures, and next week's forecast from the Open-Meteo API.

## Features
- Local Python HTTP server (`ThreadingHTTPServer`) acting as a proxy to `/api/forecast`
- Past week and next week daily min/max temperature view with visual range bars
- Automatic light/dark mode (`prefers-color-scheme`)
- Accessible controls and error handling

## How to run
1. Make sure you have Python 3 and the `requests` library installed:
   ```bash
   pip install requests
