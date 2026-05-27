import requests

def get_weather_context(lat: float, lon: float) -> dict:
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": lat,
        "longitude": lon,
        "current": "temperature_2m,precipitation,rain,weather_code,wind_speed_10m",
        "timezone": "Asia/Seoul"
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
        
        if precip > 0 or rain > 0:
            weather_status = "RAIN_RISK"
            road_context = "wet_road_possible"
            safety_note = "강수로 인해 노면이 미끄럽고 제동거리가 증가할 수 있습니다."
        elif wind >= 10:
            weather_status = "WIND_RISK"
            road_context = "windy_condition"
            safety_note = "강풍으로 인해 차량 제어에 주의가 필요합니다."
        else:
            weather_status = "NORMAL"
            road_context = "normal_road_condition"
            safety_note = "현재 날씨로 인한 추가 위험은 낮습니다."
            
        return {
            "source": "Open-Meteo",
            "status": "success",
            "weather_status": weather_status,
            "temperature_c": temp,
            "precipitation_mm": precip,
            "rain_mm": rain,
            "wind_speed_10m": wind,
            "road_context": road_context,
            "safety_note": safety_note
        }
        
    except Exception:
        return {
            "source": "Open-Meteo",
            "status": "fallback",
            "weather_status": "UNKNOWN",
            "temperature_c": 0.0,
            "precipitation_mm": 0.0,
            "rain_mm": 0.0,
            "wind_speed_10m": 0.0,
            "road_context": "unknown",
            "safety_note": "날씨 정보를 가져올 수 없습니다. 기본 안전 수칙을 준수하세요."
        }
