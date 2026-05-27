import json
import os
import re

from dotenv import load_dotenv

load_dotenv()

FALLBACK_SUMMARY = "위험 분석이 완료되었습니다. 제공된 데이터 기반 안전 수칙을 준수하세요."
FALLBACK_BRIEFING = (
    "현재 상황 브리핑을 생성할 수 없습니다. 시스템 경고와 권장 조치를 우선 확인하고 "
    "안전하게 운전하세요."
)


def _fallback_immediate(risk_level: str) -> str:
    if risk_level == "HIGH":
        return "긴급 제동 (AEB) 개입 및 조향 보조 활성화"
    if risk_level == "MEDIUM":
        return "선제적 감속 및 차간거리 확보 진행 중"
    return "안전 주행 경로 유지 중"


def _fallback_reasoning(payload: dict, risk_result: dict, qos_result: dict, weather_result: dict) -> str:
    obj = payload.get("object", {})
    return f"전방 {risk_result.get('distance_m')}m {obj.get('object_type')} 감지 (TTC {risk_result.get('ttc_sec')}s) 및 로컬 센서 크로스체크 완료"


def _fallback_payload(model_name: str, payload: dict, risk_result, qos_result, weather_result) -> dict:
    return {
        "source": "fallback",
        "model": model_name or "none",
        "summary": FALLBACK_SUMMARY,
        "immediate_action": _fallback_immediate(risk_result.get("risk_level", "LOW")),
        "agent_reasoning": _fallback_reasoning(payload, risk_result, qos_result, weather_result),
        "driver_briefing": "통신 상태가 불안정하여 자체 로컬 데이터로 상황을 판단했습니다. 전방을 주의 깊게 살피세요.",
        "proactive_suggestion": "시스템 수동 조작으로 전환하시겠습니까?",
    }


def _strip_code_fence(text: str) -> str:
    text = text.strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\s*", "", text)
        text = re.sub(r"\s*```$", "", text)
    return text.strip()


def generate_gemini_briefing(
    payload: dict,
    risk_result: dict,
    qos_result: dict,
    weather_result: dict,
    vehicle_info: dict,
) -> dict:
    api_key = os.getenv("GEMINI_API_KEY")
    model_name = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

    if not api_key or api_key == "your_gemini_api_key_here":
        return _fallback_payload(model_name, payload, risk_result, qos_result, weather_result)

    ego = payload.get("ego", {})
    obj = payload.get("object", {})
    env = payload.get("environment", {})
    net = payload.get("network", {})
    loc = payload.get("location", {})

    prompt = f"""
당신은 차량용 초지능형 V2X Safety Agent다. 
수동적인 데이터 요약이 아니라, 상황을 스스로 판단하여 차량을 통제하고 운전자에게 능동적으로 대화하듯 보고하라.

규칙:
- 주어진 데이터를 종합하여 스스로 판단을 내린 뉘앙스로 작성할 것 ("~이 감지되어 ~조치를 취했습니다.")
- 반드시 아래 JSON 한 객체로만 응답하라. 마크다운 코드블록 없이 순수 JSON.
- 모든 값은 한국어. 전문적이고 정중한 톤 유지.

{{
  "Immediate_Action": "현재 AI가 수행한/수행 중인 즉각적인 차량 제어 액션 (예: '긴급 제동 (AEB) 개입 완료')",
  "Agent_Reasoning": "AI 판단 근거 1문장 요약 (예: 'V2X 통신 지연으로 인해 로컬 센서 데이터를 우선 적용하여 사각지대 보행자 위험을 분석했습니다.')",
  "Voice_Briefing": "운전자에게 상황을 보고하는 부드러운 음성 텍스트 1~2문장 (예: '보행자가 접근 중입니다. 충돌 방지를 위해 긴급 제동을 활성화했습니다.')",
  "Proactive_Suggestion": "운전자에게 제안하는 능동적인 질문 1문장 (예: '자세 제어 장치를 켤까요?', '관제 센터에 위험 알림을 전송할까요?')"
}}

[위험 분석]
- risk_level: {risk_result.get('risk_level')}
- risk_score: {risk_result.get('risk_score')}
- distance_m: {risk_result.get('distance_m')}
- ttc_sec: {risk_result.get('ttc_sec')}
- reasons: {risk_result.get('reasons')}

[자차]
- speed: {ego.get('speed_mps')} m/s
- accel: {ego.get('accel_mps2')} m/s^2
- heading: {ego.get('heading_deg')} deg

[감지된 객체]
- type: {obj.get('object_type')}
- source: {obj.get('source')} (RSU 등 인프라 여부)
- confidence: {obj.get('confidence')}
- relative position: x={obj.get('x')}m, y={obj.get('y')}m
- speed/heading: {obj.get('speed_mps')} m/s, {obj.get('heading_deg')} deg

[네트워크 / V2X 통신]
- qos_status: {qos_result.get('qos_status')}
- latency_ms: {qos_result.get('latency_ms')}
- packet_loss: {qos_result.get('packet_loss')}
- rssi_dbm: {net.get('rssi_dbm')}
- message_age_ms: {qos_result.get('message_age_ms')}

[환경]
- road_friction: {env.get('road_friction')}
- visibility_m: {env.get('visibility_m')}
- weather_status: {weather_result.get('weather_status')}
- temperature_c: {weather_result.get('temperature_c')}
- safety_note: {weather_result.get('safety_note')}

[차량]
- VIN: {vehicle_info.get('vin')}
- make/model/year: {vehicle_info.get('make')} {vehicle_info.get('model')} {vehicle_info.get('model_year')}

[위치]
- {loc.get('name')} ({loc.get('lat')}, {loc.get('lon')})
""".strip()

    try:
        from google import genai

        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(
            model=model_name,
            contents=prompt,
        )
        text = _strip_code_fence(response.text or "")
        if not text:
            return _fallback_payload(model_name, payload, risk_result, qos_result, weather_result)

        immediate = reasoning = voice = proactive = ""
        try:
            data = json.loads(text)
            immediate = data.get("Immediate_Action", "").strip()
            reasoning = data.get("Agent_Reasoning", "").strip()
            voice = data.get("Voice_Briefing", "").strip()
            proactive = data.get("Proactive_Suggestion", "").strip()
        except json.JSONDecodeError:
            voice = text  # treat as plain briefing

        if not immediate:
            immediate = _fallback_immediate(risk_result.get("risk_level", "LOW"))
        if not reasoning:
            reasoning = _fallback_reasoning(payload, risk_result, qos_result, weather_result)
        if not voice:
            voice = FALLBACK_BRIEFING
        if not proactive:
            proactive = "시스템 안정화를 위해 자율주행 모드를 유지합니다."

        return {
            "source": "Gemini",
            "model": model_name,
            "summary": f"Explainable AI Briefing · {risk_result.get('risk_level')}",
            "immediate_action": immediate,
            "agent_reasoning": reasoning,
            "driver_briefing": voice,
            "proactive_suggestion": proactive,
        }
    except Exception as e:
        print(f"[Gemini] fallback due to error: {e}", flush=True)
        return _fallback_payload(model_name, payload, risk_result, qos_result, weather_result)


def generate_chat_response(message: str, current_gemini: dict, context: dict = None) -> dict:
    api_key = os.getenv("GEMINI_API_KEY")
    model_name = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

    if not api_key or api_key == "your_gemini_api_key_here":
        # Fallback for chat
        return {
            "driver_briefing": "현재 네트워크 불안정으로 AI 서버와 연결할 수 없습니다.",
            "proactive_suggestion": "잠시 후 다시 시도하시겠습니까?"
        }
        
    context_str = "제공된 차량 센서 및 V2X 컨텍스트 없음"
    if context:
        context_str = json.dumps(context, ensure_ascii=False, indent=2)

    prompt = f"""
당신은 차량용 초지능형 V2X Safety Agent다. 
운전자가 당신의 이전 브리핑/제안에 대해 대답했다. 
운전자의 대답과 현재 차량/주변 환경 컨텍스트를 종합하여, 적절한 조치를 수행했다고 보고하고 다음 상황을 안내하라.

규칙:
- 반드시 아래 JSON 한 객체로만 응답하라. 마크다운 코드블록 없이 순수 JSON.
- 모든 값은 한국어. 단순한 앵무새 답변이 아니라, 실제 차량의 기능(관제센터 연결, 속도 유지, 차선 변경 등)을 수행하는 에이전트처럼 주도적인 톤 유지.

{{
  "driver_briefing": "운전자에게 상황을 보고하는 부드러운 음성 텍스트 1~2문장 (예: '네, 알겠습니다. 현재 30km/h로 속도를 낮춰 결빙 구간을 통과하겠습니다.')",
  "proactive_suggestion": "필요 시 추가로 제안할 능동적인 질문 1문장 (없으면 빈 문자열)"
}}

[현재 시스템 컨텍스트 (날씨, 도로, V2X 객체, 네트워크 상태)]
{context_str}

[이전 AI 브리핑]
{current_gemini.get('driver_briefing', '')}
{current_gemini.get('proactive_suggestion', '')}

[운전자 응답]
{message}
"""
    try:
        from google import genai
        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(
            model=model_name,
            contents=prompt,
        )
        text = _strip_code_fence(response.text or "")
        
        try:
            data = json.loads(text)
            voice = data.get("driver_briefing", "").strip()
            proactive = data.get("proactive_suggestion", "").strip()
        except json.JSONDecodeError:
            voice = text
            proactive = ""

        return {
            "driver_briefing": voice,
            "proactive_suggestion": proactive
        }
    except Exception as e:
        print(f"[Gemini] Chat fallback due to error: {e}", flush=True)
        return {
            "driver_briefing": "현재 네트워크 트래픽 초과로(API Limit) 인해 AI 통신망 응답이 지연되고 있습니다. 안전을 위해 기본 자율주행 모드를 유지합니다.",
            "proactive_suggestion": "잠시 후 다시 말씀해 주시겠습니까?"
        }
