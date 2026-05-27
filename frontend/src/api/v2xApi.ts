import type {
  BridgeAnalyzeResponse,
  BridgeChatResponse,
  GeminiBriefing,
  SafetyResult,
  Scenario,
} from "../types/v2x";

const DEFAULT_BASE = "http://127.0.0.1:8000";

export function getApiBase(): string {
  return DEFAULT_BASE;
}

export async function getHealth(): Promise<{ status: string; service: string }> {
  const res = await fetch(`${DEFAULT_BASE}/api/health`);
  if (!res.ok) throw new Error(`Health check failed: ${res.status}`);
  return res.json();
}

export async function getScenarios(): Promise<Scenario[]> {
  const res = await fetch(`${DEFAULT_BASE}/api/scenarios`);
  if (!res.ok) throw new Error(`Failed to load scenarios: ${res.status}`);
  return res.json();
}

export async function analyzeScenario(
  scenarioId: string,
  tcpHost = "127.0.0.1",
  tcpPort = 9000,
): Promise<BridgeAnalyzeResponse> {
  const res = await fetch(`${DEFAULT_BASE}/api/analyze`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      scenario_id: scenarioId,
      tcp_host: tcpHost,
      tcp_port: tcpPort,
    }),
  });
  if (!res.ok) {
    throw new Error(`Bridge HTTP error: ${res.status}`);
  }
  return res.json();
}

export async function sendChat(
  message: string,
  currentGemini: GeminiBriefing,
  context: Omit<SafetyResult, "gemini">,
  tcpHost = "127.0.0.1",
  tcpPort = 9000,
): Promise<BridgeChatResponse> {
  const res = await fetch(`${DEFAULT_BASE}/api/chat`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      message: message,
      current_gemini: currentGemini,
      context: context,
      tcp_host: tcpHost,
      tcp_port: tcpPort,
    }),
  });
  if (!res.ok) {
    throw new Error(`Bridge HTTP error: ${res.status}`);
  }
  return res.json();
}
