# TCP/IP 기반 AI Agent-MCP 지능형 서비스 구현

## 1. 서비스 개요

본 프로젝트는 V2X 데이터를 활용한 차량용 지능형 안전 서비스인 **V2X Safety Agent**이다. React 기반 Cockpit UI에서 운전자가 시나리오를 선택하면, FastAPI Bridge가 Python TCP Client를 호출하고 Python TCP Client가 Python TCP Server와 실제 TCP/IP socket 통신을 수행한다. TCP Server 내부 Agent Controller는 MCP Tool들을 호출하여 위험도, 통신 품질, 날씨, 차량 특성을 종합하고 GeminiBriefingAgent 또는 fallback 브리핑을 통해 운전자에게 결과를 제공한다.

핵심 시연 시나리오는 `S002 blind_spot_pedestrian`이다. 도로 인프라 센서가 사각지대 보행자를 감지한 상황을 가정하고, V2X 통신 지연 및 패킷 손실, 낮은 노면 마찰, 차량 제동거리 보정 계수를 결합하여 `HIGH` 위험으로 판단한다.

## 2. 계층별 역할

- React는 UI 계층이다. 시나리오 선택, 분석 요청, 결과 렌더링만 담당한다.
- FastAPI는 HTTP-to-TCP Bridge이다. `/api/analyze`에서 `client.tcp_client.send_v2x_request()`를 호출하며 MCP Tool을 직접 실행하지 않는다.
- 실제 TCP/IP 통신은 Python TCP Client와 Python TCP Server 사이에서 발생한다.
- Agent Controller는 TCP Server 내부에서 MCP Tool을 순서대로 호출한다.
- MCP Tool은 결정론적 계산과 외부 API 맥락 수집을 담당하고, GeminiBriefingAgent는 최종 운전자 브리핑을 생성한다.

## 3. 전체 시스템 구조

```text
React Cockpit UI (:5173)
    ↓ HTTP POST /api/analyze
FastAPI Bridge (:8000)
    ↓ Python 함수 호출
Python TCP Client
    ↓ TCP Request: JSON + <END>
Python TCP Server (:9000)
    ↓
Agent Controller
    ↓
VehicleInfoTool
    ↓
WeatherContextTool
    ↓
RoadTrafficContextTool
    ↓
RiskAnalysisTool
    ↓
NetworkQoSTool
    ↓
EVChargingStationTool (HIGH 위험 시)
    ↓
GeminiBriefingAgent
    ↓
TCP Response: JSON + <END>
    ↓
FastAPI Bridge
    ↓
React Cockpit UI
```

## 4. TCP/IP 송수신 구현

TCP는 message boundary가 없는 stream 통신이므로, 본 프로젝트는 요청과 응답 모두 `<END>` marker를 붙인다. 공통 프로토콜 유틸 `tcp_protocol.py`는 다음 기능을 제공한다.

- `recv_until_marker(sock, marker="<END>")`: marker가 올 때까지 chunk를 누적한다.
- `send_json_with_marker(sock, payload, marker="<END>")`: `json.dumps(payload, ensure_ascii=False)`로 직렬화하고 `socket.sendall()`로 전송한다.
- `recv_json_with_marker(sock, marker="<END>")`: 수신한 raw JSON을 dict로 파싱한다.

JSONDecodeError가 발생하면 raw message preview 500자를 로그에 남긴다. TCP Server는 요청 처리 중 예외가 발생해도 종료하지 않고 `status="error"` 구조의 JSON response를 반환한다. 따라서 React는 항상 정상 JSON response 또는 명확한 JSON error를 받는다.

## 5. MCP Tool 동작 원리

Agent Controller는 다음 순서로 Tool을 호출한다.

1. `VehicleInfoTool`: NHTSA vPIC API로 VIN을 조회하고 차량 정보를 반환한다.
2. `WeatherContextTool`: KMA 우선 구조와 Open-Meteo fallback으로 날씨 맥락과 weather multiplier를 반환한다.
3. `RoadTrafficContextTool`: 한국도로공사/국토교통부/서울 TOPIS API 확장 구조와 fallback 교통 맥락을 반환한다.
4. `RiskAnalysisTool`: 차량, 날씨, 교통 multiplier를 반영하여 위험도를 계산한다.
5. `NetworkQoSTool`: latency, packet loss, message age를 분석한다.
6. `EVChargingStationTool`: HIGH 위험 이후 안전 정차/충전 후보를 제안한다.
7. `GeminiBriefingAgent`: 운전자용 한국어 안전 브리핑을 생성한다.
8. recommendations를 생성하고 TCP response JSON을 반환한다.

VehicleInfoTool, WeatherContextTool, RoadTrafficContextTool이 RiskAnalysisTool보다 먼저 호출되는 이유는 차량 제동거리, 날씨, 교통 흐름 보정 계수를 위험도 분석에 반영하기 위해서이다.

## 6. VehicleInfoTool과 위험도 보정

VehicleInfoTool은 차량 스펙을 조회하고 제동거리 보정 계수를 추정해 위험도 분석에 반영한다. NHTSA vPIC API는 실제 제동거리, 제동 성능, 차량 중량을 직접 제공하지 않는 경우가 많다. 따라서 본 프로젝트는 정확한 물리 모델이 아니라 `vehicle_type`, `body_class`, `fuel_type` 기반의 conservative multiplier를 사용한다.

예를 들어 truck, SUV, multipurpose 계열은 `1.15`, bus는 `1.25`, motorcycle은 `0.95`, passenger/sedan은 `1.0`, 알 수 없는 차량은 `1.1`을 적용한다. 이 값은 과제용 위험 보정 계수이며 실제 차량 제동 성능을 의미하지 않는다.

RiskAnalysisTool은 기본 위험도 계산 후 다음 식을 적용한다.

```text
adjusted_risk_score = min(
  base_risk_score * braking_multiplier * weather_risk_multiplier * traffic_risk_multiplier,
  1.0
)
```

최종 `risk_level`은 `adjusted_risk_score` 기준으로 결정된다.

## 7. 외부 데이터 소스와 Fallback

본 프로젝트는 2개 이상의 외부 데이터 소스를 사용한다.

- NHTSA vPIC: VIN 기반 차량 정보 조회
- KMA/Open-Meteo: 위치 기반 날씨 조회
- 한국도로공사/국토교통부/서울 TOPIS 확장 구조: 도로 교통 맥락 조회
- 전국전기차충전소표준데이터/한국환경공단 전기차충전소 확장 구조: 안전 정차 및 충전 후보 조회
- 에어코리아 확장 후보: 대기오염 및 시야 저하 위험 설명
- Gemini API: 운전자용 AI 브리핑 생성

본 프로젝트는 public-apis-4Kr에 정리된 국내 공개 API 목록을 참고하여 교통, 날씨, 전기차 충전소, 차량 정보 API를 V2X Safety Agent의 MCP Tool 후보로 설계하였다. 실제 시연에서는 API Key 발급 여부와 안정성을 고려해 fallback 중심으로 동작하되, Tool 구조는 실제 공공 API로 확장 가능하도록 구성하였다.

외부 API 실패 시 전체 앱이 실패하지 않도록 fallback을 둔다. NHTSA 실패 시 VehicleInfoTool은 `status="fallback"`과 braking profile을 반환한다. KMA/Open-Meteo 실패 시 WeatherContextTool은 fallback 날씨 정보를 반환한다. 국내 교통 API key가 없으면 RoadTrafficContextTool은 S002/S003 scenario 기반 fallback 교통 맥락을 반환한다. 전기차 충전소 API key가 없으면 EVChargingStationTool은 숭실대 인근 안전 정차 후보를 반환한다. 에어코리아 API는 AirQualityContextTool 확장 후보로 분리하여 key가 없으면 시야 저하 보정을 적용하지 않는다. Gemini API Key가 없거나 호출에 실패하면 GeminiBriefingAgent는 `source="fallback"` 브리핑을 반환한다.

## 8. 실생활 지능형 안전 서비스로서의 의미

이 구조는 V2X 데이터, 통신 품질, 외부 환경, 교통 흐름, 차량 특성을 결합한 실생활 지능형 안전 서비스이다. 단순히 객체 위치만 보는 것이 아니라, 통신 지연과 메시지 신선도, 노면 상태, 도로 혼잡도, 차량 유형별 제동거리 보정까지 종합한다. 따라서 운전자에게 더 설명 가능한 위험 판단과 구체적인 대응 권고를 제공할 수 있다.

## 9. 실행 및 시연

터미널 1:

```bash
python -m server.tcp_server
```

터미널 2:

```bash
uvicorn backend.api_bridge:app --reload --host 127.0.0.1 --port 8000
```

터미널 3:

```bash
cd frontend
npm install
npm run dev
```

시연에서는 React UI에서 `S002 blind_spot_pedestrian`을 선택하고 Analyze를 누른다. 서버 로그에서 TCP request 수신, MCP Tool 호출 순서, Gemini fallback 또는 Gemini 호출, TCP response 전송을 확인한다. React UI에서는 `Risk Level HIGH`, `base_risk_score`, `adjusted_risk_score`, `braking_multiplier`, `weather_risk_multiplier`, `traffic_risk_multiplier`, VehicleInfoTool의 `braking_profile`, TrafficContextCard, EVChargingStationCard, EvidencePanel의 TTC/Distance/Latency/Packet Loss/Message Age, MCP Timeline, TCP Flow Panel을 확인한다.
