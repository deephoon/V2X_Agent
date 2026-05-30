import os

import requests


def _fallback_station() -> dict:
    return {
        "source": "fallback",
        "status": "fallback",
        "nearest_station": {
            "name": "Soongsil Univ EV Safe Stop",
            "distance_km": 1.4,
            "available_chargers": 2,
        },
        "safety_note": "위험 상황 해소 후 가까운 안전 지점에서 차량 상태를 확인할 수 있습니다.",
    }


def get_nearest_ev_charging_station(lat: float, lon: float) -> dict:
    api_url = os.getenv("KOREA_EV_CHARGING_API_URL")
    api_key = os.getenv("KOREA_EV_CHARGING_API_KEY")
    if not api_url or not api_key:
        return _fallback_station()

    try:
        response = requests.get(
            api_url,
            params={
                "serviceKey": api_key,
                "lat": lat,
                "lon": lon,
                "type": "json",
            },
            timeout=5,
        )
        response.raise_for_status()
        data = response.json()
        station = data.get("nearest_station") or data.get("station") or data
        return {
            "source": "Korea EV Charging API",
            "status": "success",
            "nearest_station": {
                "name": station.get("name") or station.get("stationName") or "EV charging station",
                "distance_km": float(station.get("distance_km") or station.get("distanceKm") or 0.0),
                "available_chargers": station.get("available_chargers") or station.get("availableChargers"),
            },
            "safety_note": "위험 상황 해소 후 가까운 전기차 충전소 또는 안전 정차 지점을 확인할 수 있습니다.",
        }
    except Exception as e:
        print(f"[EVChargingStationTool] fallback due to error: {e}", flush=True)
        return _fallback_station()
