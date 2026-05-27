import json
import socket
import sys
import time
import traceback
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.append(str(ROOT_DIR))

from backend.schemas import AnalyzeRequest, ChatRequest
from client.scenario_loader import load_all_scenarios
from client.tcp_client import send_v2x_request, send_chat_request

app = FastAPI(title="V2X Safety FastAPI Bridge")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health():
    return {"status": "ok", "service": "V2X Safety FastAPI Bridge"}


@app.get("/api/scenarios")
def get_scenarios():
    df = load_all_scenarios()
    fields = [
        "scenario_id",
        "scenario_name",
        "object_type",
        "source",
        "latency_ms",
        "packet_loss",
        "network_rssi_dbm",
        "message_age_ms",
        "road_friction",
        "visibility_m",
        "location_name",
    ]
    return df[fields].to_dict(orient="records")


@app.post("/api/analyze")
def analyze(req: AnalyzeRequest):
    start = time.perf_counter()
    try:
        tcp_response = send_v2x_request(
            req.scenario_id,
            host=req.tcp_host,
            port=req.tcp_port,
            timeout_sec=30,
        )
        elapsed_ms = int((time.perf_counter() - start) * 1000)
        if tcp_response.get("status") == "error":
            return {
                "bridge_status": "error",
                "error_type": tcp_response.get("error_type", "tcp_server_error"),
                "message": tcp_response.get("message", "TCP Server returned an error response."),
                "tcp_host": req.tcp_host,
                "tcp_port": req.tcp_port,
                "tcp_roundtrip_ms": elapsed_ms,
                "tcp_response": tcp_response,
            }
        return {
            "bridge_status": "success",
            "tcp_host": req.tcp_host,
            "tcp_port": req.tcp_port,
            "tcp_roundtrip_ms": elapsed_ms,
            "tcp_response": tcp_response,
        }
    except ConnectionRefusedError:
        elapsed_ms = int((time.perf_counter() - start) * 1000)
        return {
            "bridge_status": "error",
            "error_type": "tcp_server_unavailable",
            "message": f"TCP Server가 실행 중인지 확인하세요. ({req.tcp_host}:{req.tcp_port})",
            "tcp_roundtrip_ms": elapsed_ms,
        }
    except socket.timeout:
        elapsed_ms = int((time.perf_counter() - start) * 1000)
        return {
            "bridge_status": "error",
            "error_type": "tcp_timeout",
            "message": "TCP Server 응답이 시간 내에 도착하지 않았습니다.",
            "tcp_roundtrip_ms": elapsed_ms,
        }
    except json.JSONDecodeError as e:
        elapsed_ms = int((time.perf_counter() - start) * 1000)
        return {
            "bridge_status": "error",
            "error_type": "tcp_invalid_json",
            "message": f"TCP 응답 JSON 파싱 실패: {e}",
            "tcp_roundtrip_ms": elapsed_ms,
        }
    except Exception as e:
        traceback.print_exc()
        elapsed_ms = int((time.perf_counter() - start) * 1000)
        return {
            "bridge_status": "error",
            "error_type": "unknown",
            "message": str(e),
            "tcp_roundtrip_ms": elapsed_ms,
        }

@app.post("/api/chat")
def chat(req: ChatRequest):
    try:
        tcp_response = send_chat_request(
            message=req.message,
            current_gemini=req.current_gemini,
            context=req.context,
            host=req.tcp_host,
            port=req.tcp_port,
            timeout_sec=30,
        )
        return {
            "bridge_status": "success",
            "tcp_response": tcp_response,
        }
    except Exception as e:
        traceback.print_exc()
        return {
            "bridge_status": "error",
            "error_type": "unknown",
            "message": str(e),
        }
