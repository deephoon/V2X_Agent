export interface Scenario {
  scenario_id: string;
  scenario_name: string;
  object_type: string;
  source: string;
  latency_ms: number;
  packet_loss: number;
  network_rssi_dbm: number;
  message_age_ms: number;
  road_friction: number;
  visibility_m: number;
  location_name: string;
}

export interface Evidence {
  critical_object: string;
  object_type: string;
  source: string;
  object_heading_deg: number;
  confidence: number;
  distance_m: number;
  ttc_sec: number;
  ego_accel_mps2: number;
  road_friction: number;
  visibility_m: number;
  latency_ms: number;
  packet_loss: number;
  rssi_dbm: number;
  message_age_ms: number;
  base_risk_score?: number;
  adjusted_risk_score?: number;
  braking_multiplier?: number;
  weather_risk_multiplier?: number;
  traffic_risk_multiplier?: number;
}

export interface SceneObject {
  object_id: string;
  object_type: string;
  x: number;
  y: number;
  speed_mps: number;
  heading_deg: number;
  source: string;
  confidence: number;
}

export interface SceneEgo {
  x: number;
  y: number;
  speed_mps: number;
  accel_mps2: number;
  heading_deg: number;
}

export interface SceneEnvironment {
  road_friction: number;
  visibility_m: number;
}

export interface Scene {
  ego: SceneEgo;
  object: SceneObject;
  environment: SceneEnvironment;
}

export interface WeatherContext {
  source: string;
  status: "success" | "fallback";
  weather_status: string;
  temperature_c: number | null;
  precipitation_mm: number;
  rain_mm: number;
  wind_speed_mps: number | null;
  wind_speed_10m?: number;
  road_context: string;
  weather_risk_multiplier: number;
  safety_note: string;
}

export interface TrafficContext {
  source: string;
  status: "success" | "fallback";
  road_name: string;
  traffic_status: "FREE_FLOW" | "SLOW" | "CONGESTED" | "UNKNOWN" | string;
  average_speed_kmh: number | null;
  traffic_risk_multiplier: number;
  safety_note: string;
}

export interface EVChargingStationContext {
  source: string;
  status: "success" | "fallback";
  nearest_station: {
    name: string;
    distance_km: number;
    available_chargers: number | null;
  };
  safety_note: string;
}

export interface VehicleInfo {
  source: string;
  status: "success" | "fallback";
  vin: string;
  make: string;
  model: string;
  model_year: string;
  vehicle_type: string;
  body_class: string;
  fuel_type: string;
  braking_profile: {
    category: string;
    base_reaction_time_sec: number;
    braking_distance_multiplier: number;
    confidence: string;
    note: string;
  };
}

export interface GeminiBriefing {
  source: "Gemini" | "fallback" | string;
  model: string;
  summary: string;
  immediate_action: string;
  agent_reasoning: string;
  driver_briefing: string;
  proactive_suggestion: string;
}

export type RiskLevel = "HIGH" | "MEDIUM" | "LOW";

export interface SafetyResult {
  risk_level: RiskLevel;
  risk_score: number;
  base_risk_score: number;
  adjusted_risk_score: number;
  braking_multiplier: number;
  weather_risk_multiplier: number;
  traffic_risk_multiplier: number;
  summary: string;
  scene: Scene;
  evidence: Evidence;
  weather: WeatherContext;
  traffic: TrafficContext;
  ev_charging_station: EVChargingStationContext | null;
  vehicle_info: VehicleInfo;
  risk_analysis: {
    base_risk_score: number;
    adjusted_risk_score: number;
    risk_score: number;
    risk_level: RiskLevel;
    braking_multiplier: number;
    weather_risk_multiplier: number;
    traffic_risk_multiplier: number;
    distance_m: number;
    ttc_sec: number;
    reasons: string[];
  };
  gemini: GeminiBriefing;
  reasoning: string[];
  recommendations: string[];
  used_tools: string[];
}

export interface TcpResponse {
  type: "V2X_SAFETY_RESPONSE";
  request_id: string;
  status: "success" | "error";
  message?: string;
  result?: SafetyResult;
}

export interface BridgeAnalyzeSuccess {
  bridge_status: "success";
  tcp_host: string;
  tcp_port: number;
  tcp_roundtrip_ms: number;
  tcp_response: TcpResponse;
}

export interface BridgeAnalyzeError {
  bridge_status: "error";
  error_type: string;
  message: string;
  tcp_roundtrip_ms?: number;
  tcp_response?: TcpResponse;
}

export type BridgeAnalyzeResponse = BridgeAnalyzeSuccess | BridgeAnalyzeError;

export interface AnalyzeRequest {
  scenario_id: string;
  tcp_host?: string;
  tcp_port?: number;
}

export interface ChatRequest {
  message: string;
  current_gemini: GeminiBriefing;
  context: Omit<SafetyResult, "gemini">; // Full context excluding the gemini briefing itself
  tcp_host?: string;
  tcp_port?: number;
}

export interface TcpChatResponse {
  type: "V2X_CHAT_RESPONSE";
  request_id: string;
  status: "success" | "error";
  message?: string;
  result?: {
    gemini: {
      driver_briefing: string;
      proactive_suggestion: string;
    }
  };
}

export interface BridgeChatSuccess {
  bridge_status: "success";
  tcp_response: TcpChatResponse;
}

export type BridgeChatResponse = BridgeChatSuccess | BridgeAnalyzeError;
