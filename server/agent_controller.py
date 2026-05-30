import json
from mcp_tools.risk_analysis_tool import analyze_risk
from mcp_tools.network_qos_tool import analyze_network_qos
from mcp_tools.weather_context_tool import get_weather_context
from mcp_tools.vehicle_info_tool import get_vehicle_info
from mcp_tools.road_traffic_context_tool import get_road_traffic_context
from mcp_tools.ev_charging_station_tool import get_nearest_ev_charging_station
from server.gemini_briefing_agent import generate_gemini_briefing, generate_chat_response


def _log_tool_result(tool_name: str, result: dict) -> None:
    print(f"[MCP] {tool_name} Result: {json.dumps(result, ensure_ascii=False)}", flush=True)


def run_agent(request: dict) -> dict:
    print("[AGENT] Start V2X Safety Analysis", flush=True)
    
    payload = request.get("payload", {})

    print("[MCP] Tool Called: VehicleInfoTool", flush=True)
    vehicle = payload.get("vehicle", {})
    vin = vehicle.get("vin", "")
    vehicle_info = get_vehicle_info(vin)
    _log_tool_result("VehicleInfoTool", vehicle_info)

    loc = payload.get("location", {})
    lat = loc.get("lat", 0.0)
    lon = loc.get("lon", 0.0)

    print("[MCP] Tool Called: WeatherContextTool", flush=True)
    weather_result = get_weather_context(lat, lon)
    _log_tool_result("WeatherContextTool", weather_result)

    print("[MCP] Tool Called: RoadTrafficContextTool", flush=True)
    traffic_result = get_road_traffic_context(lat, lon, payload.get("scenario_id"))
    _log_tool_result("RoadTrafficContextTool", traffic_result)

    print("[MCP] Tool Called: RiskAnalysisTool", flush=True)
    risk_result = analyze_risk(
        payload,
        vehicle_info=vehicle_info,
        weather_context=weather_result,
        traffic_context=traffic_result,
    )
    _log_tool_result("RiskAnalysisTool", risk_result)
    
    print("[MCP] Tool Called: NetworkQoSTool", flush=True)
    network_payload = payload.get("network", {})
    qos_result = analyze_network_qos(network_payload)
    _log_tool_result("NetworkQoSTool", qos_result)

    ev_charging_station = None
    if risk_result.get("risk_level") == "HIGH":
        print("[MCP] Tool Called: EVChargingStationTool", flush=True)
        ev_charging_station = get_nearest_ev_charging_station(lat, lon)
        _log_tool_result("EVChargingStationTool", ev_charging_station)
    
    print("[AGENT] Calling Gemini Briefing Agent", flush=True)
    gemini_result = generate_gemini_briefing(
        payload,
        risk_result,
        qos_result,
        weather_result,
        vehicle_info,
        traffic_result,
        ev_charging_station,
    )
    
    print("[AGENT] Final safety briefing generated", flush=True)
    
    # Generate recommendations
    recommendations = []
    if risk_result.get("risk_level") == "HIGH":
        recommendations.append("즉시 감속하십시오.")
        recommendations.append("우측 횡단보도 또는 접근 객체 방향을 확인하십시오.")
        
    if qos_result.get("qos_status") == "WARNING":
        recommendations.append("V2X 정보가 지연될 수 있으므로 직접 시야 확인을 병행하십시오.")
        
    weather_status = weather_result.get("weather_status")
    if weather_status in ["RAIN_RISK", "WIND_RISK"]:
        recommendations.append(weather_result.get("safety_note"))

    traffic_status = traffic_result.get("traffic_status")
    if traffic_status in ["SLOW", "CONGESTED"]:
        recommendations.append(traffic_result.get("safety_note"))

    if ev_charging_station:
        recommendations.append(ev_charging_station.get("safety_note"))
        
    # Limit to 4
    recommendations = recommendations[:4]
    
    obj = payload.get("object", {})
    ego = payload.get("ego", {})
    env = payload.get("environment", {})
    net = payload.get("network", {})

    response = {
        "type": "V2X_SAFETY_RESPONSE",
        "request_id": request.get("request_id"),
        "status": "success",
        "result": {
            "risk_level": risk_result.get("risk_level"),
            "risk_score": risk_result.get("risk_score"),
            "base_risk_score": risk_result.get("base_risk_score"),
            "adjusted_risk_score": risk_result.get("adjusted_risk_score"),
            "braking_multiplier": risk_result.get("braking_multiplier"),
            "weather_risk_multiplier": risk_result.get("weather_risk_multiplier"),
            "traffic_risk_multiplier": risk_result.get("traffic_risk_multiplier"),
            "summary": gemini_result.get("summary"),
            "scene": {
                "ego": ego,
                "object": obj,
                "environment": env,
            },
            "evidence": {
                "critical_object": obj.get("object_id"),
                "object_type": obj.get("object_type"),
                "source": obj.get("source"),
                "object_heading_deg": obj.get("heading_deg"),
                "confidence": obj.get("confidence"),
                "distance_m": risk_result.get("distance_m"),
                "ttc_sec": risk_result.get("ttc_sec"),
                "ego_accel_mps2": ego.get("accel_mps2"),
                "road_friction": env.get("road_friction"),
                "visibility_m": env.get("visibility_m"),
                "latency_ms": qos_result.get("latency_ms"),
                "packet_loss": qos_result.get("packet_loss"),
                "rssi_dbm": net.get("rssi_dbm"),
                "message_age_ms": qos_result.get("message_age_ms"),
                "base_risk_score": risk_result.get("base_risk_score"),
                "adjusted_risk_score": risk_result.get("adjusted_risk_score"),
                "braking_multiplier": risk_result.get("braking_multiplier"),
                "weather_risk_multiplier": risk_result.get("weather_risk_multiplier"),
                "traffic_risk_multiplier": risk_result.get("traffic_risk_multiplier"),
            },
            "weather": weather_result,
            "traffic": traffic_result,
            "ev_charging_station": ev_charging_station,
            "vehicle_info": vehicle_info,
            "risk_analysis": risk_result,
            "gemini": gemini_result,
            "reasoning": risk_result.get("reasons"),
            "recommendations": recommendations,
            "used_tools": [
                "VehicleInfoTool",
                "WeatherContextTool",
                "RoadTrafficContextTool",
                "RiskAnalysisTool",
                "NetworkQoSTool",
                *([] if ev_charging_station is None else ["EVChargingStationTool"]),
                "GeminiBriefingAgent"
            ]
        }
    }
    
    return response

def run_agent_chat(request: dict) -> dict:
    print("[AGENT] Processing Chat Request", flush=True)
    payload = request.get("payload", {})
    message = payload.get("message", "")
    current_gemini = payload.get("current_gemini", {})
    context = payload.get("context", {})
    
    print(f"[AGENT] User Message: {message}", flush=True)
    
    gemini_result = generate_chat_response(message, current_gemini, context)
    
    response = {
        "type": "V2X_CHAT_RESPONSE",
        "request_id": request.get("request_id"),
        "status": "success",
        "result": {
            "gemini": gemini_result
        }
    }
    
    return response
