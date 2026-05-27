import datetime
import socket
import time

from .scenario_loader import load_scenario
from tcp_protocol import recv_json_with_marker, send_json_with_marker


def build_v2x_request(scenario_id: str) -> dict:
    payload = load_scenario(scenario_id)
    return {
        "type": "V2X_SAFETY_REQUEST",
        "request_id": f"REQ-{scenario_id}",
        "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "vehicle_id": "EGO-001",
        "payload": payload,
    }


def send_v2x_request(
    scenario_id: str,
    host: str = "127.0.0.1",
    port: int = 9000,
    timeout_sec: int = 30,
) -> dict:
    request = build_v2x_request(scenario_id)
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(timeout_sec)
        s.connect((host, port))
        send_json_with_marker(s, request)
        return recv_json_with_marker(s)


def get_selected_payload(scenario_id: str) -> dict:
    return load_scenario(scenario_id)

def send_chat_request(
    message: str,
    current_gemini: dict,
    context: dict = None,
    host: str = "127.0.0.1",
    port: int = 9000,
    timeout_sec: int = 30,
) -> dict:
    request = {
        "request_id": f"chat_{int(time.time() * 1000)}",
        "type": "V2X_CHAT_REQUEST",
        "payload": {
            "message": message,
            "current_gemini": current_gemini,
            "context": context
        }
    }
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(timeout_sec)
        s.connect((host, port))
        send_json_with_marker(s, request)
        return recv_json_with_marker(s)
