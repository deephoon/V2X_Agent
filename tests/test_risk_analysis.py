from client.scenario_loader import load_scenario
from mcp_tools.risk_analysis_tool import analyze_risk


def test_s002_is_high_risk_with_braking_profile():
    payload = load_scenario("S002")
    vehicle_info = {
        "braking_profile": {
            "braking_distance_multiplier": 1.15,
        }
    }

    result = analyze_risk(payload, vehicle_info=vehicle_info)

    assert result["risk_level"] == "HIGH"
    assert result["adjusted_risk_score"] >= result["base_risk_score"]
    assert result["braking_multiplier"] == 1.15
