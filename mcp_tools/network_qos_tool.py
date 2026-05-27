def analyze_network_qos(network: dict) -> dict:
    latency_ms = network.get("latency_ms", 0)
    packet_loss = network.get("packet_loss", 0.0)
    message_age_ms = network.get("message_age_ms", 0)
    
    warnings = []
    if latency_ms > 100:
        warnings.append(f"High latency: {latency_ms}ms")
    if packet_loss > 0.03:
        warnings.append(f"High packet loss: {packet_loss*100:.1f}%")
    if message_age_ms > 150:
        warnings.append(f"Stale message age: {message_age_ms}ms")
        
    qos_status = "WARNING" if warnings else "NORMAL"
    
    return {
        "qos_status": qos_status,
        "latency_ms": latency_ms,
        "packet_loss": packet_loss,
        "message_age_ms": message_age_ms,
        "warnings": warnings
    }
