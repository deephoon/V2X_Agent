import requests

from mcp_tools.vehicle_info_tool import get_vehicle_info


def test_vehicle_info_fallback_includes_braking_profile(monkeypatch):
    def raise_timeout(*args, **kwargs):
        raise requests.Timeout("forced timeout")

    monkeypatch.setattr(requests, "get", raise_timeout)

    result = get_vehicle_info("TESTVIN")

    assert result["status"] == "fallback"
    assert "braking_profile" in result
    assert result["braking_profile"]["braking_distance_multiplier"] == 1.1
    assert "does not provide direct braking performance" in result["braking_profile"]["note"]
