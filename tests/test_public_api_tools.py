import requests

from mcp_tools.air_quality_context_tool import get_air_quality_context
from mcp_tools.ev_charging_station_tool import get_nearest_ev_charging_station
from mcp_tools.road_traffic_context_tool import get_road_traffic_context
from mcp_tools.weather_context_tool import get_weather_context


def test_road_traffic_s002_fallback_is_congested(monkeypatch):
    monkeypatch.delenv("KOREA_EXPRESSWAY_API_URL", raising=False)
    monkeypatch.delenv("MOLIT_TRAFFIC_API_URL", raising=False)
    monkeypatch.delenv("SEOUL_TOPIS_API_URL", raising=False)

    result = get_road_traffic_context(37.4963, 126.9572, scenario_id="S002")

    assert result["status"] == "fallback"
    assert result["traffic_status"] == "CONGESTED"
    assert result["average_speed_kmh"] == 22.0
    assert result["traffic_risk_multiplier"] == 1.08


def test_ev_charging_fallback_returns_safe_stop(monkeypatch):
    monkeypatch.delenv("KOREA_EV_CHARGING_API_URL", raising=False)
    monkeypatch.delenv("KOREA_EV_CHARGING_API_KEY", raising=False)

    result = get_nearest_ev_charging_station(37.4963, 126.9572)

    assert result["status"] == "fallback"
    assert result["nearest_station"]["name"] == "Soongsil Univ EV Safe Stop"
    assert result["nearest_station"]["available_chargers"] == 2


def test_weather_fallback_includes_multiplier(monkeypatch):
    monkeypatch.delenv("KMA_API_URL", raising=False)
    monkeypatch.delenv("KMA_API_KEY", raising=False)

    def raise_timeout(*args, **kwargs):
        raise requests.Timeout("forced timeout")

    monkeypatch.setattr(requests, "get", raise_timeout)

    result = get_weather_context(37.4963, 126.9572)

    assert result["status"] == "fallback"
    assert result["weather_status"] == "UNKNOWN"
    assert result["weather_risk_multiplier"] == 1.0


def test_air_quality_fallback_is_available(monkeypatch):
    monkeypatch.delenv("AIRKOREA_API_URL", raising=False)
    monkeypatch.delenv("AIRKOREA_API_KEY", raising=False)

    result = get_air_quality_context(37.4963, 126.9572)

    assert result["status"] == "fallback"
    assert result["air_quality_status"] == "UNKNOWN"
    assert result["pm10"] is None
