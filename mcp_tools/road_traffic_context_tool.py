import os

import requests


def _traffic_multiplier(traffic_status: str) -> float:
    if traffic_status == "CONGESTED":
        return 1.08
    if traffic_status == "SLOW":
        return 1.05
    return 1.0


def _build_context(
    source: str,
    status: str,
    road_name: str,
    traffic_status: str,
    average_speed_kmh: float | None,
    safety_note: str,
) -> dict:
    return {
        "source": source,
        "status": status,
        "road_name": road_name,
        "traffic_status": traffic_status,
        "average_speed_kmh": average_speed_kmh,
        "traffic_risk_multiplier": _traffic_multiplier(traffic_status),
        "safety_note": safety_note,
    }


def _classify_speed(speed_kmh: float | None) -> str:
    if speed_kmh is None:
        return "UNKNOWN"
    if speed_kmh < 25:
        return "CONGESTED"
    if speed_kmh < 45:
        return "SLOW"
    return "FREE_FLOW"


def _fallback_context(scenario_id: str | None) -> dict:
    if scenario_id == "S002":
        return _build_context(
            source="fallback",
            status="fallback",
            road_name="Soongsil Univ urban corridor",
            traffic_status="CONGESTED",
            average_speed_kmh=22.0,
            safety_note="시연 시나리오 S002는 학교 주변 혼잡 도로를 가정하여 보수적으로 위험도를 보정합니다.",
        )
    if scenario_id == "S003":
        return _build_context(
            source="fallback",
            status="fallback",
            road_name="Urban cross traffic corridor",
            traffic_status="SLOW",
            average_speed_kmh=35.0,
            safety_note="교차 교통량이 많은 저속 흐름을 가정하여 주의 운전을 권고합니다.",
        )
    return _build_context(
        source="fallback",
        status="fallback",
        road_name="Unknown road",
        traffic_status="UNKNOWN",
        average_speed_kmh=None,
        safety_note="교통 API Key가 없어 기본 교통 위험 보정을 적용하지 않습니다.",
    )


def _get_configured_traffic_context(lat: float, lon: float) -> dict | None:
    providers = [
        ("Korea Expressway", os.getenv("KOREA_EXPRESSWAY_API_URL"), os.getenv("KOREA_EXPRESSWAY_API_KEY")),
        ("MOLIT", os.getenv("MOLIT_TRAFFIC_API_URL"), os.getenv("MOLIT_TRAFFIC_API_KEY")),
        ("Seoul TOPIS", os.getenv("SEOUL_TOPIS_API_URL"), os.getenv("SEOUL_TOPIS_API_KEY")),
    ]

    for source, api_url, api_key in providers:
        if not api_url or not api_key:
            continue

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
        traffic = data.get("traffic") or data.get("roadTraffic") or data
        road_name = traffic.get("road_name") or traffic.get("roadName") or traffic.get("road") or "Korean road segment"
        speed = traffic.get("average_speed_kmh") or traffic.get("avgSpeed") or traffic.get("speed")
        speed = float(speed) if speed is not None else None
        traffic_status = traffic.get("traffic_status") or traffic.get("trafficStatus") or _classify_speed(speed)

        return _build_context(
            source=source,
            status="success",
            road_name=road_name,
            traffic_status=traffic_status,
            average_speed_kmh=speed,
            safety_note="국내 교통 API 기반 도로 흐름을 위험도 보정에 반영했습니다.",
        )

    return None


def get_road_traffic_context(lat: float, lon: float, scenario_id: str | None = None) -> dict:
    try:
        configured_context = _get_configured_traffic_context(lat, lon)
        if configured_context:
            return configured_context
    except Exception as e:
        print(f"[RoadTrafficContextTool] fallback due to error: {e}", flush=True)

    return _fallback_context(scenario_id)
