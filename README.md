# V2X Safety Agent

V2X Safety Agent는 숭실대학교 데이터통신 연구 과제 제출을 위해 구현한 **TCP/IP 기반 차량용 지능형 안전 서비스**입니다. React Cockpit UI, FastAPI HTTP-to-TCP Bridge, Python TCP Client/Server, Agent Controller, MCP Tool 구조, 외부 API fallback, Gemini 기반 브리핑을 결합하여 실제 실행 가능한 end-to-end 시스템으로 구성했습니다.

GitHub repository: <https://github.com/deephoon/V2X_Agent.git>

## 1. 프로젝트 목적

이 프로젝트의 핵심 목적은 브라우저 UI에서 선택한 V2X 시나리오가 실제 TCP/IP socket 통신을 거쳐 서버 내부 AI Agent와 MCP Tool 체인을 실행하고, 그 결과를 다시 React Cockpit UI에 안정적으로 표시하는 것입니다.

과제에서 중요한 점은 React나 FastAPI가 직접 분석을 끝내는 것이 아니라, **Python TCP Client와 Python TCP Server 사이의 실제 TCP/IP 통신**이 시스템 중심에 있어야 한다는 것입니다. 본 프로젝트는 FastAPI를 HTTP-to-TCP Bridge로만 두고, MCP Tool 호출과 AI Agent 실행은 TCP Server 내부에서 수행하도록 구조를 정리했습니다.

핵심 시연 시나리오는 `S002 blind_spot_pedestrian`입니다. 인프라 센서가 사각지대 보행자를 감지하고, V2X 통신 품질 저하와 낮은 노면 마찰, 차량 특성을 종합하여 `HIGH` 위험으로 판단하는 상황을 보여줍니다.

## 2. 지금까지 진행한 안정화 내용

### 2.1 TCP response 안정화

기존 문제 가능성은 TCP stream 특성상 request 또는 response JSON이 한 번의 `recv()`로 전부 도착하지 않는 것이었습니다. 이 경우 JSON 일부만 읽고 `JSONDecodeError`가 발생하거나, client가 response 종료 시점을 알 수 없어 대기/실패할 수 있습니다.

이를 해결하기 위해 공통 TCP protocol module인 `tcp_protocol.py`를 추가했습니다.

- `recv_until_marker(sock, marker="<END>")`
  - socket에서 chunk를 반복 수신합니다.
  - `<END>` marker가 올 때까지 bytes buffer에 누적합니다.
  - UTF-8 문자가 chunk 경계에서 잘리는 상황을 피하기 위해 bytes 기준으로 marker를 찾은 뒤 decode합니다.
- `send_json_with_marker(sock, payload, marker="<END>")`
  - `json.dumps(payload, ensure_ascii=False)`로 직렬화합니다.
  - response에 한글이 포함되어도 사람이 읽을 수 있는 JSON으로 유지합니다.
  - `socket.sendall()`을 사용해 전체 buffer를 전송합니다.
- `recv_json_with_marker(sock, marker="<END>")`
  - marker까지 수신한 raw JSON을 `json.loads()`로 파싱합니다.
  - `JSONDecodeError` 발생 시 raw preview 500자를 로그에 남깁니다.

Client와 Server 모두 이 공통 유틸을 사용하도록 변경했습니다.

### 2.2 TCP Server 안정화

`server/tcp_server.py`는 다음과 같이 안정화했습니다.

- `127.0.0.1:9000`에서 계속 listen합니다.
- 연결마다 socket timeout을 설정합니다.
- request 수신 시 `<END>` marker가 올 때까지 누적합니다.
- 요청 처리 중 예외가 발생해도 서버 프로세스가 죽지 않고 JSON error response를 반환합니다.
- response도 반드시 `JSON + <END>`로 전송합니다.
- 한 번 요청 후 종료하지 않고 `while True`로 여러 요청을 계속 처리합니다.
- 환경변수 `TCP_SERVER_HOST`, `TCP_SERVER_PORT`를 지원해 포트 충돌 시 테스트 포트를 쉽게 바꿀 수 있습니다.

### 2.3 FastAPI Bridge 안정화

`backend/api_bridge.py`는 HTTP-to-TCP Bridge 역할만 하도록 유지했습니다.

- `GET /api/health`
  - FastAPI Bridge 상태 확인용 endpoint입니다.
- `GET /api/scenarios`
  - CSV 기반 시나리오 목록을 React UI에 제공합니다.
- `POST /api/analyze`
  - 반드시 `client.tcp_client.send_v2x_request()`를 호출합니다.
  - FastAPI가 MCP Tool 또는 Gemini를 직접 호출하지 않습니다.
  - TCP round trip 시간을 `tcp_roundtrip_ms`로 측정합니다.
  - TCP Server 미실행, timeout, invalid JSON, server-side error를 React가 이해할 수 있는 JSON error로 변환합니다.
- CORS는 React dev server인 `localhost:5173`, `127.0.0.1:5173`을 허용합니다.

### 2.4 Agent Controller 실행 순서 안정화

`server/agent_controller.py`의 Tool 호출 순서를 과제 요구 구조에 맞게 정리했습니다.

1. `VehicleInfoTool`
2. `RiskAnalysisTool`
3. `NetworkQoSTool`
4. `WeatherContextTool`
5. `GeminiBriefingAgent`
6. recommendations 생성
7. 최종 TCP response JSON 반환

VehicleInfoTool을 RiskAnalysisTool보다 먼저 호출하는 이유는 차량의 conservative braking multiplier를 위험도 계산에 반영해야 하기 때문입니다.

서버 로그도 시연에 바로 사용할 수 있도록 명확히 남깁니다.

```text
[AGENT] Start V2X Safety Analysis
[MCP] Tool Called: VehicleInfoTool
[MCP] VehicleInfoTool Result: ...
[MCP] Tool Called: RiskAnalysisTool
[MCP] RiskAnalysisTool Result: ...
[MCP] Tool Called: NetworkQoSTool
[MCP] NetworkQoSTool Result: ...
[MCP] Tool Called: WeatherContextTool
[MCP] WeatherContextTool Result: ...
[AGENT] Calling Gemini Briefing Agent
[AGENT] Final safety briefing generated
```

### 2.5 VehicleInfoTool 안정화

`mcp_tools/vehicle_info_tool.py`는 NHTSA vPIC API를 호출해 VIN 기반 차량 정보를 조회합니다. 다만 NHTSA vPIC API는 실제 제동거리, 제동 성능, 차량 중량을 항상 직접 제공하지 않습니다. 따라서 이 프로젝트에서는 정확한 물리 모델이 아니라 `vehicle_type`, `body_class`, `fuel_type` 기반의 **과제용 conservative braking profile**을 추정합니다.

VehicleInfoTool은 성공/실패와 관계없이 항상 다음 구조의 `braking_profile`을 반환합니다.

```json
{
  "category": "passenger_sedan",
  "base_reaction_time_sec": 1.2,
  "braking_distance_multiplier": 1.0,
  "confidence": "estimated",
  "note": "NHTSA vPIC does not provide direct braking performance. This profile is a conservative assignment multiplier for this project, estimated from vehicle type/body class."
}
```

braking multiplier 규칙은 다음과 같습니다.

| vehicle_type/body_class | category | multiplier |
|---|---:|---:|
| `TRUCK`, `SUV`, `MULTIPURPOSE` 포함 | `suv_or_truck` | `1.15` |
| `BUS` 포함 | `bus` | `1.25` |
| `MOTORCYCLE` 포함 | `motorcycle` | `0.95` |
| `PASSENGER`, `SEDAN` 포함 | `passenger_sedan` | `1.0` |
| 알 수 없음 | `unknown_vehicle` | `1.1` |

NHTSA API 실패 시에도 `status="fallback"`과 unknown 차량 braking profile을 반환합니다.

### 2.6 RiskAnalysisTool 안정화

`mcp_tools/risk_analysis_tool.py`는 기본 위험도와 차량 보정 위험도를 분리해 반환합니다.

기본 계산:

```text
distance = sqrt(object_x^2 + object_y^2)
relative_speed = max(ego_speed_mps - object_speed_mps, 0.1)
ttc = distance / relative_speed
```

base risk score 가산 조건:

- `object_type == "pedestrian"`: `+0.25`
- `source == "infrastructure"`: `+0.15`
- `distance < 20`: `+0.20`
- `ttc < 3`: `+0.25`
- `latency_ms > 100`: `+0.10`
- `packet_loss > 0.03`: `+0.10`
- `message_age_ms > 150`: `+0.10`

차량 보정:

```text
adjusted_risk_score = min(base_risk_score * braking_distance_multiplier, 1.0)
```

최종 `risk_level`은 adjusted score 기준입니다.

- `adjusted_risk_score >= 0.75`: `HIGH`
- `adjusted_risk_score >= 0.45`: `MEDIUM`
- 그 외: `LOW`

반환 dict에는 `base_risk_score`, `adjusted_risk_score`, `braking_multiplier`, `distance_m`, `ttc_sec`, `risk_level`, `reasons`가 포함됩니다.

### 2.7 외부 API fallback 안정화

외부 API 또는 Gemini가 실패해도 `S002` 시연은 동작해야 하므로 fallback을 유지했습니다.

- NHTSA vPIC 실패
  - `VehicleInfoTool`이 `status="fallback"` 반환
  - braking profile은 unknown 차량 기준 `1.1` multiplier 반환
- Open-Meteo 실패
  - `WeatherContextTool`이 `status="fallback"` 반환
  - 기본 안전 수칙 메시지 제공
- Gemini API Key 없음 또는 호출 실패
  - `GeminiBriefingAgent`가 `source="fallback"` 반환
  - 운전자 브리핑과 즉각 조치 문구를 deterministic fallback으로 생성
- TCP Server 예외
  - 서버가 종료되지 않고 `status="error"` JSON response 반환
- FastAPI TCP 연결 실패
  - React가 표시할 수 있는 JSON error 반환

### 2.8 React UI 안정화

React UI는 FastAPI Bridge의 `/api/analyze`만 호출합니다. React가 TCP Server나 MCP Tool을 직접 호출하지 않습니다.

UI에서 다음 정보를 표시하도록 타입과 렌더링을 맞췄습니다.

- `Risk Level`
- `risk_score`
- `base_risk_score`
- `adjusted_risk_score`
- `braking_multiplier`
- VehicleInfoCard의 `braking_profile`
- EvidencePanel의 TTC, Distance, Latency, Packet Loss, Message Age
- MCP Timeline의 `VehicleInfoTool -> RiskAnalysisTool -> NetworkQoSTool -> WeatherContextTool -> GeminiBriefingAgent`
- TCP Flow Panel의 `React -> FastAPI Bridge -> Python TCP Client -> Python TCP Server -> Agent Controller -> MCP Tools -> Gemini -> TCP Response`

구버전 서버가 떠 있어 새 필드가 없는 response를 받더라도 UI가 즉시 깨지지 않도록 fallback 렌더링도 추가했습니다.

### 2.9 테스트 자동화

`tests/` 폴더에 pytest 기반 최소 테스트를 추가했습니다.

- `tests/test_risk_analysis.py`
  - S002 입력 시 `risk_level == "HIGH"`인지 확인
  - braking multiplier 적용 시 `adjusted_risk_score >= base_risk_score`인지 확인
- `tests/test_vehicle_info_tool.py`
  - NHTSA API timeout fallback에서도 `braking_profile`이 있는지 확인
- `tests/test_tcp_protocol.py`
  - `<END>` marker 기준으로 chunked JSON을 안정적으로 수신하는지 확인
  - 한글이 포함된 JSON도 `send_json_with_marker`/`recv_json_with_marker` roundtrip이 되는지 확인

검증 결과:

```text
python -m pytest
4 passed
```

프론트엔드 빌드 검증:

```text
npm run build
success
```

## 3. 과제 요구사항 대응표

| 과제 요구사항 | 본 프로젝트 구현 |
|---|---|
| TCP/IP 기반 클라이언트-서버 통신 | `client/tcp_client.py`와 `server/tcp_server.py`의 순수 Python socket 통신 |
| TCP/IP 통신으로 AI Agent와 상호작용 | TCP Server가 요청 수신 후 `server/agent_controller.py` 실행 |
| MCP Tool 또는 MCP Server 구조 | `mcp_tools/`에 Tool을 독립 모듈로 분리 |
| 2개 이상의 외부 Tool 또는 데이터 소스 | NHTSA vPIC, Open-Meteo, Gemini API |
| 실생활 활용 가능한 지능형 서비스 | V2X 기반 사각지대 보행자 위험 분석 및 운전자 브리핑 |
| TCP 송수신 과정 명확화 | `JSON + <END>` marker, server/client 로그, TcpFlowPanel |
| AI Agent와 MCP Tool 원리 설명 가능 | Agent Controller 순차 호출 로그와 McpTimeline |
| 실행 결과 명확화 | React UI에 Risk, Evidence, VehicleInfo, Weather, Gemini, TCP Flow 표시 |

## 4. 전체 시스템 아키텍처

```text
React Web App
  -> FastAPI Bridge
  -> Python TCP Client
  -> Python TCP Server
  -> Agent Controller
  -> MCP Tools
     - VehicleInfoTool
     - RiskAnalysisTool
     - NetworkQoSTool
     - WeatherContextTool
  -> GeminiBriefingAgent
  -> TCP Response
  -> React Web App
```

역할 분리:

- React는 UI 계층입니다.
- FastAPI는 HTTP-to-TCP Bridge입니다.
- Python TCP Client가 실제 socket request를 보냅니다.
- Python TCP Server가 request를 수신하고 Agent Controller를 실행합니다.
- Agent Controller가 MCP Tool을 호출합니다.
- MCP Tool 결과와 Gemini/fallback 브리핑이 TCP response로 반환됩니다.

## 5. TCP/IP 통신 흐름

```text
React UI
  -> POST /api/analyze
FastAPI Bridge
  -> send_v2x_request()
Python TCP Client
  -> socket.connect(127.0.0.1:9000)
  -> sendall(JSON + "<END>")
Python TCP Server
  -> recv loop until "<END>"
  -> json.loads()
  -> Agent Controller
  -> sendall(JSON + "<END>")
Python TCP Client
  -> recv loop until "<END>"
FastAPI Bridge
  -> HTTP JSON response
React UI
  -> render cockpit result
```

TCP는 stream protocol이므로 `<END>` marker 없이는 message boundary를 안정적으로 알 수 없습니다. 본 프로젝트는 request와 response 모두 marker를 붙여 partial recv 문제를 해결합니다.

## 6. 주요 디렉터리 구조

```text
v2x-safety-agent/
├── backend/
│   ├── api_bridge.py
│   └── schemas.py
├── client/
│   ├── scenario_loader.py
│   └── tcp_client.py
├── data/
│   └── v2x_scenarios.csv
├── frontend/
│   └── React Vite TypeScript app
├── mcp_tools/
│   ├── network_qos_tool.py
│   ├── risk_analysis_tool.py
│   ├── vehicle_info_tool.py
│   └── weather_context_tool.py
├── report/
│   └── report.md
├── server/
│   ├── agent_controller.py
│   ├── gemini_briefing_agent.py
│   └── tcp_server.py
├── tests/
│   ├── test_risk_analysis.py
│   ├── test_tcp_protocol.py
│   └── test_vehicle_info_tool.py
├── tcp_protocol.py
├── requirements.txt
└── README.md
```

## 7. MCP Tool 설명

### VehicleInfoTool

NHTSA vPIC API를 통해 VIN을 디코딩합니다. 반환 정보는 make, model, model_year, vehicle_type, body_class, fuel_type입니다. 이 정보는 단순 표시용이 아니라 RiskAnalysisTool에서 사용할 braking profile 생성에 쓰입니다.

중요한 한계: NHTSA vPIC는 직접적인 제동거리 또는 제동 성능 데이터를 제공하지 않습니다. 따라서 본 프로젝트의 `braking_distance_multiplier`는 실제 차량 성능값이 아니라 과제용 conservative risk adjustment coefficient입니다.

### RiskAnalysisTool

객체 좌표와 속도, ego 차량 속도, V2X 네트워크 상태를 사용해 거리, TTC, base risk score를 계산합니다. VehicleInfoTool의 braking multiplier가 있으면 adjusted score를 계산하고, adjusted score 기준으로 `HIGH`, `MEDIUM`, `LOW`를 결정합니다.

### NetworkQoSTool

V2X 통신 품질을 평가합니다. latency, packet loss, message age가 기준치를 넘으면 `WARNING` 상태와 warning reason을 반환합니다.

### WeatherContextTool

Open-Meteo API를 호출해 현재 위치의 기온, 강수량, 비, 풍속을 조회합니다. 비 또는 강풍이 있으면 safety note를 제공합니다. API 실패 시 fallback weather context를 반환합니다.

### GeminiBriefingAgent

MCP Tool 결과를 종합해 운전자용 한국어 브리핑을 생성합니다. Gemini API Key가 없거나 호출에 실패하면 deterministic fallback briefing을 반환합니다.

## 8. 실행 방법

프로젝트 루트 `v2x-safety-agent/`에서 실행합니다.

### 8.1 Python 환경 준비

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 8.2 환경변수 설정

```bash
cp .env.example .env
```

Gemini를 실제 호출하려면 `.env`에 API Key를 넣습니다.

```text
GEMINI_API_KEY=your_key_here
GEMINI_MODEL=gemini-2.5-flash
```

API Key가 없어도 fallback으로 시연은 가능합니다.

### 8.3 터미널 1: TCP Server

```bash
python -m server.tcp_server
```

기본 endpoint는 `127.0.0.1:9000`입니다.

포트 충돌 시:

```bash
TCP_SERVER_PORT=9001 python -m server.tcp_server
```

### 8.4 터미널 2: FastAPI Bridge

```bash
uvicorn backend.api_bridge:app --reload --host 127.0.0.1 --port 8000
```

가상환경의 uvicorn을 직접 실행해야 하는 경우:

```bash
.venv/bin/uvicorn backend.api_bridge:app --reload --host 127.0.0.1 --port 8000
```

### 8.5 터미널 3: React UI

```bash
cd frontend
npm install
npm run dev
```

브라우저에서 접속:

```text
http://localhost:5173
```

## 9. 테스트 방법

Python 테스트:

```bash
python -m pytest
```

프론트엔드 빌드:

```bash
cd frontend
npm run build
```

FastAPI 직접 확인:

```bash
curl http://127.0.0.1:8000/api/health
```

S002 분석 요청:

```bash
curl -X POST http://127.0.0.1:8000/api/analyze \
  -H "Content-Type: application/json" \
  -d '{"scenario_id":"S002","tcp_host":"127.0.0.1","tcp_port":9000}'
```

## 10. 시연 순서

1. TCP Server를 실행하고 `Listening on 127.0.0.1:9000` 로그를 확인합니다.
2. FastAPI Bridge를 실행하고 `/api/health`가 `ok`인지 확인합니다.
3. React UI를 실행합니다.
4. 시나리오 `S002 blind_spot_pedestrian`을 선택합니다.
5. `Analyze`를 클릭합니다.
6. TCP Server 로그에서 MCP Tool 호출 순서를 확인합니다.
7. React UI에서 `Risk Level HIGH`를 확인합니다.
8. `base_risk_score`, `adjusted_risk_score`, `braking_multiplier`를 설명합니다.
9. VehicleInfoCard에서 `braking_profile`을 설명합니다.
10. EvidencePanel에서 TTC, Distance, Latency, Packet Loss, Message Age를 설명합니다.
11. McpTimeline에서 Tool chain을 설명합니다.
12. TcpFlowPanel에서 React부터 TCP Response까지의 흐름을 설명합니다.

## 11. S002 예상 결과

`S002 blind_spot_pedestrian`은 다음 이유로 `HIGH` 위험이 됩니다.

- 객체가 보행자입니다.
- 객체 source가 infrastructure입니다.
- 거리 약 18m로 20m 미만입니다.
- TTC가 약 1.6초로 3초 미만입니다.
- latency가 120ms로 높습니다.
- packet loss가 4.8%로 높습니다.
- message age가 180ms로 stale합니다.

따라서 base risk score가 매우 높고, braking multiplier 적용 후 adjusted score 기준으로도 `HIGH`가 유지됩니다.

## 12. 남은 한계와 보고서에서 설명할 점

- NHTSA vPIC는 실제 제동거리 또는 제동 성능을 직접 제공하지 않습니다.
- `braking_distance_multiplier`는 실제 차량 물리 성능이 아니라 vehicle type/body class 기반 과제용 conservative 보정 계수입니다.
- Gemini API Key가 없거나 `google-genai` 패키지 환경이 맞지 않으면 fallback briefing이 사용됩니다.
- 외부 API 응답은 네트워크 상태에 따라 success 또는 fallback이 달라질 수 있습니다.
- TCP/IP 핵심 검증은 React가 아니라 Python TCP Client와 Python TCP Server 사이의 socket 통신에서 발생합니다.

## 13. 검증된 실행 경로

개발 중 다음 항목을 검증했습니다.

- `python -m pytest`: 4개 테스트 통과
- `npm run build`: TypeScript/Vite build 통과
- 직접 TCP 요청: `send_v2x_request("S002")`가 `status="success"`, `risk_level="HIGH"` 반환
- FastAPI Bridge 경유 요청: `/api/analyze`가 TCP Client를 통해 TCP Server에 요청하고 response 반환
- Gemini 호출 실패 상황에서도 fallback briefing으로 전체 response 유지

## 14. 제출 자료 구성 제안

- `README.md`: 실행 방법, 구조, 안정화 내용, 시연 순서
- `report/report.md`: 3장 내외 PDF 변환용 보고서
- 시연 영상: TCP Server 로그, React UI, MCP Timeline, TCP Flow Panel, Risk HIGH 표시 포함
- GitHub repository: <https://github.com/deephoon/V2X_Agent.git>
