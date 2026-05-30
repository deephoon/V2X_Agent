import math


def _get_multiplier(container: dict | None, key: str, default: float = 1.0) -> float:
    if not container:
        return default
    try:
        return float(container.get(key, default))
    except (TypeError, ValueError):
        return default


def analyze_risk(
    payload: dict,
    vehicle_info: dict | None = None,
    weather_context: dict | None = None,
    traffic_context: dict | None = None,
) -> dict:
    ego = payload.get("ego", {})
    obj = payload.get("object", {})
    network = payload.get("network", {})
    
    object_x = obj.get("x", 0.0)
    object_y = obj.get("y", 0.0)
    distance = math.sqrt(object_x**2 + object_y**2)
    
    ego_speed = ego.get("speed_mps", 0.0)
    object_speed = obj.get("speed_mps", 0.0)
    relative_speed = max(ego_speed - object_speed, 0.1)
    
    ttc = distance / relative_speed
    
    base_risk_score = 0.0
    reasons = []
    
    if obj.get("object_type") == "pedestrian":
        base_risk_score += 0.25
        reasons.append("보행자 객체가 감지됨")
        
    if obj.get("source") == "infrastructure":
        base_risk_score += 0.15
        reasons.append("인프라 센서가 감지한 객체")
        
    if distance < 20:
        base_risk_score += 0.20
        reasons.append(f"객체와의 거리가 20m 미만 ({distance:.2f}m)")
        
    if ttc < 3:
        base_risk_score += 0.25
        reasons.append(f"TTC가 3초 미만 ({ttc:.2f}초)")
        
    latency_ms = network.get("latency_ms", 0)
    if latency_ms > 100:
        base_risk_score += 0.10
        reasons.append(f"V2X 메시지 latency가 100ms 초과 ({latency_ms}ms)")
        
    packet_loss = network.get("packet_loss", 0.0)
    if packet_loss > 0.03:
        base_risk_score += 0.10
        reasons.append(f"packet loss가 3% 초과 ({packet_loss*100:.1f}%)")
        
    message_age_ms = network.get("message_age_ms", 0)
    if message_age_ms > 150:
        base_risk_score += 0.10
        reasons.append(f"message age가 150ms 초과 ({message_age_ms}ms)")
        
    base_risk_score = min(base_risk_score, 1.0)
    braking_multiplier = 1.0
    if vehicle_info:
        braking_profile = vehicle_info.get("braking_profile") or {}
        braking_multiplier = _get_multiplier(braking_profile, "braking_distance_multiplier")

    weather_risk_multiplier = _get_multiplier(weather_context, "weather_risk_multiplier")
    traffic_risk_multiplier = _get_multiplier(traffic_context, "traffic_risk_multiplier")

    adjusted_risk_score = min(
        base_risk_score * braking_multiplier * weather_risk_multiplier * traffic_risk_multiplier,
        1.0,
    )
    if braking_multiplier != 1.0:
        reasons.append(f"차량 제동거리 보정 계수 적용 ({braking_multiplier:.2f}x)")
    if weather_risk_multiplier != 1.0:
        reasons.append(f"날씨 위험 보정 계수 적용 ({weather_risk_multiplier:.2f}x)")
    if traffic_risk_multiplier != 1.0:
        reasons.append(f"교통 흐름 위험 보정 계수 적용 ({traffic_risk_multiplier:.2f}x)")
    
    if adjusted_risk_score >= 0.75:
        risk_level = "HIGH"
    elif adjusted_risk_score >= 0.45:
        risk_level = "MEDIUM"
    else:
        risk_level = "LOW"
        
    return {
        "distance_m": round(distance, 2),
        "ttc_sec": round(ttc, 2),
        "base_risk_score": round(base_risk_score, 2),
        "adjusted_risk_score": round(adjusted_risk_score, 2),
        "braking_multiplier": round(braking_multiplier, 2),
        "weather_risk_multiplier": round(weather_risk_multiplier, 2),
        "traffic_risk_multiplier": round(traffic_risk_multiplier, 2),
        "risk_score": round(adjusted_risk_score, 2),
        "risk_level": risk_level,
        "reasons": reasons
    }
