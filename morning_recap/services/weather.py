import requests

from ..utils import latlon


def fetch_weather(zip_code: str):
    lat, lon = latlon(zip_code)
    url = (
        "https://api.open-meteo.com/v1/forecast"
        f"?latitude={lat}&longitude={lon}"
        "&hourly=temperature_2m,precipitation_probability,apparent_temperature"
        "&daily=weathercode,temperature_2m_max,temperature_2m_min,precipitation_probability_max"
        "&current_weather=true"
        "&temperature_unit=fahrenheit&wind_speed_unit=mph"
    )
    r = requests.get(url)
    r.raise_for_status()
    j = r.json()
    return {
        "current": j.get("current_weather", {}),
        "today": {
            "date": j["daily"]["time"][0],
            "high": j["daily"]["temperature_2m_max"][0],
            "low": j["daily"]["temperature_2m_min"][0],
            "precip_prob_max": j["daily"]["precipitation_probability_max"][0],
        },
    }


__all__ = ["fetch_weather"]


