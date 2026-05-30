import os

import requests


def _fallback_air_quality_context() -> dict:
    return {
        "source": "fallback",
        "status": "fallback",
        "air_quality_status": "UNKNOWN",
        "pm10": None,
        "pm25": None,
        "visibility_risk": "UNKNOWN",
        "safety_note": "대기오염 API Key가 없어 시야 저하 위험 보정을 적용하지 않습니다.",
    }


def get_air_quality_context(lat: float, lon: float) -> dict:
    api_url = os.getenv("AIRKOREA_API_URL")
    api_key = os.getenv("AIRKOREA_API_KEY")
    if not api_url or not api_key:
        return _fallback_air_quality_context()

    try:
        response = requests.get(
            api_url,
            params={
                "serviceKey": api_key,
                "lat": lat,
                "lon": lon,
                "returnType": "json",
            },
            timeout=5,
        )
        response.raise_for_status()
        data = response.json()
        quality = data.get("air_quality") or data.get("response", {}).get("body", {}).get("items", [{}])[0]
        pm10 = quality.get("pm10") or quality.get("pm10Value")
        pm25 = quality.get("pm25") or quality.get("pm25Value")
        pm10 = float(pm10) if pm10 not in [None, "-"] else None
        pm25 = float(pm25) if pm25 not in [None, "-"] else None

        visibility_risk = "NORMAL"
        safety_note = "현재 대기질로 인한 추가 시야 위험은 낮습니다."
        if (pm10 is not None and pm10 >= 80) or (pm25 is not None and pm25 >= 35):
            visibility_risk = "VISIBILITY_RISK"
            safety_note = "미세먼지 농도가 높아 원거리 객체 인지에 주의가 필요합니다."

        return {
            "source": "AirKorea",
            "status": "success",
            "air_quality_status": visibility_risk,
            "pm10": pm10,
            "pm25": pm25,
            "visibility_risk": visibility_risk,
            "safety_note": safety_note,
        }
    except Exception as e:
        print(f"[AirQualityContextTool] fallback due to error: {e}", flush=True)
        return _fallback_air_quality_context()
