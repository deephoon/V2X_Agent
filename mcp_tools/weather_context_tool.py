import os

import requests


def _weather_multiplier(weather_status: str) -> float:
    if weather_status == "RAIN_RISK":
        return 1.12
    if weather_status == "WIND_RISK":
        return 1.08
    return 1.0


def _build_weather_context(
    source: str,
    status: str,
    weather_status: str,
    temperature_c: float | None,
    precipitation_mm: float,
    rain_mm: float,
    wind_speed_mps: float | None,
    road_context: str,
    safety_note: str,
) -> dict:
    return {
        "source": source,
        "status": status,
        "weather_status": weather_status,
        "temperature_c": temperature_c,
        "precipitation_mm": precipitation_mm,
        "rain_mm": rain_mm,
        "wind_speed_mps": wind_speed_mps,
        "road_context": road_context,
        "weather_risk_multiplier": _weather_multiplier(weather_status),
        "safety_note": safety_note,
    }


def _classify_weather(temp: float | None, precip: float, rain: float, wind_mps: float | None) -> tuple[str, str, str]:
    if precip > 0 or rain > 0:
        return (
            "RAIN_RISK",
            "wet_road_possible",
            "강수로 인해 노면이 미끄럽고 제동거리가 증가할 수 있습니다.",
        )
    if wind_mps is not None and wind_mps >= 10:
        return (
            "WIND_RISK",
            "windy_condition",
            "강풍으로 인해 차량 제어에 주의가 필요합니다.",
        )
    return (
        "NORMAL",
        "normal_road_condition",
        "현재 날씨로 인한 추가 위험은 낮습니다.",
    )


def _get_kma_context(lat: float, lon: float) -> dict | None:
    api_key = os.getenv("KMA_API_KEY")
    api_url = os.getenv("KMA_API_URL")
    if not api_key or not api_url:
        return None

    params = {
        "serviceKey": api_key,
        "lat": lat,
        "lon": lon,
        "dataType": "JSON",
    }

    response = requests.get(api_url, params=params, timeout=5)
    response.raise_for_status()
    data = response.json()

    current = data.get("current") or data.get("weather") or data
    temp = current.get("temperature_c") or current.get("temperature") or current.get("tmp")
    precip = current.get("precipitation_mm") or current.get("precipitation") or current.get("rn1") or 0.0
    rain = current.get("rain_mm") or current.get("rain") or precip or 0.0
    wind = current.get("wind_speed_mps") or current.get("wind_speed") or current.get("wsd")

    temp = float(temp) if temp is not None else None
    precip = float(precip or 0.0)
    rain = float(rain or 0.0)
    wind = float(wind) if wind is not None else None
    weather_status, road_context, safety_note = _classify_weather(temp, precip, rain, wind)

    return _build_weather_context(
        source="KMA",
        status="success",
        weather_status=weather_status,
        temperature_c=temp,
        precipitation_mm=precip,
        rain_mm=rain,
        wind_speed_mps=wind,
        road_context=road_context,
        safety_note=safety_note,
    )


def get_weather_context(lat: float, lon: float) -> dict:
    try:
        kma_context = _get_kma_context(lat, lon)
        if kma_context:
            return kma_context
    except Exception as e:
        print(f"[WeatherContextTool] KMA fallback due to error: {e}", flush=True)

    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": lat,
        "longitude": lon,
        "current": "temperature_2m,precipitation,rain,weather_code,wind_speed_10m",
        "timezone": "Asia/Seoul",
        "wind_speed_unit": "ms",
    }
    
    try:
        response = requests.get(url, params=params, timeout=5)
        response.raise_for_status()
        data = response.json()
        
        current = data.get("current", {})
        temp = current.get("temperature_2m", 0.0)
        precip = current.get("precipitation", 0.0)
        rain = current.get("rain", 0.0)
        wind = current.get("wind_speed_10m", 0.0)
        weather_status, road_context, safety_note = _classify_weather(temp, precip, rain, wind)

        return _build_weather_context(
            source="Open-Meteo",
            status="success",
            weather_status=weather_status,
            temperature_c=temp,
            precipitation_mm=precip,
            rain_mm=rain,
            wind_speed_mps=wind,
            road_context=road_context,
            safety_note=safety_note,
        )
        
    except Exception:
        return _build_weather_context(
            source="fallback",
            status="fallback",
            weather_status="UNKNOWN",
            temperature_c=None,
            precipitation_mm=0.0,
            rain_mm=0.0,
            wind_speed_mps=None,
            road_context="unknown",
            safety_note="날씨 정보를 가져올 수 없습니다. 기본 안전 수칙을 준수하세요.",
        )
