import json
import os
import socket
import traceback
from server.agent_controller import run_agent
from tcp_protocol import recv_json_with_marker, send_json_with_marker

HOST = os.getenv("TCP_SERVER_HOST", "127.0.0.1")
PORT = int(os.getenv("TCP_SERVER_PORT", "9000"))
SOCKET_TIMEOUT_SEC = 30


def build_error_response(request: dict | None, error_type: str, message: str) -> dict:
    req_type = request.get("type") if request else None
    response_type = "V2X_CHAT_RESPONSE" if req_type == "V2X_CHAT_REQUEST" else "V2X_SAFETY_RESPONSE"
    return {
        "type": response_type,
        "request_id": request.get("request_id") if request else None,
        "status": "error",
        "error_type": error_type,
        "message": message,
        "result": None,
    }

def start_server() -> None:
    print("==================================================")
    print("V2X Safety Agent - TCP Server")
    print("==================================================")
    print(f"[SERVER] Listening on {HOST}:{PORT}", flush=True)
    
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        s.bind((HOST, PORT))
        s.listen()
        
        while True:
            try:
                conn, addr = s.accept()
                with conn:
                    conn.settimeout(SOCKET_TIMEOUT_SEC)
                    print(f"\n[SERVER] Client connected: {addr}", flush=True)
                    request = None
                    try:
                        request = recv_json_with_marker(conn)
                        req_type = request.get("type")
                        print(f"[SERVER] Received request: {req_type}", flush=True)

                        if req_type == "V2X_CHAT_REQUEST":
                            from server.agent_controller import run_agent_chat
                            response = run_agent_chat(request)
                        else:
                            payload = request.get("payload", {})
                            print(f"[SERVER] Scenario: {payload.get('scenario_name')}", flush=True)
                            response = run_agent(request)
                    except json.JSONDecodeError as e:
                        response = build_error_response(request, "invalid_json", f"Request JSON parsing failed: {e}")
                    except socket.timeout as e:
                        response = build_error_response(request, "tcp_timeout", f"TCP receive timeout: {e}")
                    except Exception as e:
                        print(f"[SERVER] Error processing request: {e}", flush=True)
                        traceback.print_exc()
                        response = build_error_response(request, "server_exception", str(e))

                    send_json_with_marker(conn, response)
                    print("[SERVER] Response sent.", flush=True)
            except KeyboardInterrupt:
                print("\n[SERVER] Server stopping...", flush=True)
                break
            except Exception as e:
                print(f"[SERVER] Connection error: {e}", flush=True)

if __name__ == "__main__":
    start_server()
