import json
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

import requests


FORECAST_API_URL = "https://api.open-meteo.com/v1/forecast"
HTML_FILE = Path(__file__).with_name("forecast.html")
JSON_FILE = Path(__file__).with_name("weekly_forecast.json")
WEEKDAYS = ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday")


def daily_records(daily_data):
    dates = daily_data["time"]
    maximums = daily_data["temperature_2m_max"]
    minimums = daily_data["temperature_2m_min"]
    if not (len(dates) == len(maximums) == len(minimums)):
        raise ValueError("Weather service returned inconsistent daily data.")

    return [
        {
            "date": date,
            "day_name": WEEKDAYS[datetime.strptime(date, "%Y-%m-%d").weekday()],
            "temperature_2m_max": max_temp,
            "temperature_2m_min": min_temp,
        }
        for date, max_temp, min_temp in zip(dates, maximums, minimums)
    ]


def get_forecast():
    forecast_params = {
        "latitude": 44.57,
        "longitude": 10.85,
        "current": "temperature_2m",
        "daily": "temperature_2m_max,temperature_2m_min",
        "past_days": 7,
        "forecast_days": 7,
        "timezone": "Europe/Rome",
    }

    forecast_response = requests.get(FORECAST_API_URL, params=forecast_params, timeout=15)
    forecast_response.raise_for_status()
    forecast_data = forecast_response.json()
    today = datetime.strptime(forecast_data["current"]["time"][:10], "%Y-%m-%d").date().isoformat()
    daily = daily_records(forecast_data["daily"])
    past_week = [day for day in daily if day["date"] < today]
    next_week = [day for day in daily if day["date"] >= today]
    if len(past_week) != 7 or len(next_week) != 7:
        raise ValueError("Weather service did not return seven days for each week.")

    data = {
        "current": forecast_data["current"],
        "past_week": past_week,
        "next_week": next_week,
    }

    with JSON_FILE.open("w", encoding="utf-8") as forecast_file:
        json.dump(data, forecast_file, indent=4)

    return data


class ForecastHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        request_path = urlsplit(self.path).path
        if request_path == "/":
            try:
                page = HTML_FILE.read_bytes()
            except OSError as error:
                self.send_error(500, str(error))
                return

            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(page)))
            self.end_headers()
            self.wfile.write(page)
        elif request_path == "/api/forecast":
            try:
                data = get_forecast()
            except requests.RequestException as error:
                self._send_json({"error": str(error)}, 502)
            except (ValueError, KeyError) as error:
                self._send_json({"error": str(error)}, 502)
            else:
                self._send_json(data, 200)
        else:
            self.send_error(404)

    def _send_json(self, data, status):
        payload = json.dumps(data).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)


if __name__ == "__main__":
    address = ("127.0.0.1", 8000)
    print("Serving forecast at http://127.0.0.1:8000")
    ThreadingHTTPServer(address, ForecastHandler).serve_forever()
