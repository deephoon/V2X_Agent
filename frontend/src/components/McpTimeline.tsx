import { Activity } from "lucide-react";

const STEPS: { tool: string; note: string }[] = [
  { tool: "VehicleInfoTool", note: "NHTSA vPIC VIN 디코딩 / 제동 보정 계수 추정" },
  { tool: "WeatherContextTool", note: "KMA 우선 / Open-Meteo fallback 날씨 위험 보정" },
  { tool: "RoadTrafficContextTool", note: "국내 교통 API 확장 구조 / 혼잡도 보정" },
  { tool: "RiskAnalysisTool", note: "TTC / 거리 / 제동·날씨·교통 보정 위험도 계산" },
  { tool: "NetworkQoSTool", note: "V2X latency / packet loss / message age 평가" },
  { tool: "EVChargingStationTool", note: "HIGH 위험 이후 안전 정차 / 충전 후보 제안" },
  { tool: "GeminiBriefingAgent", note: "운전자용 한국어 브리핑 생성" },
  { tool: "Final safety briefing generated", note: "TCP Response 직렬화" },
];

export function McpTimeline({ usedTools }: { usedTools: string[] }) {
  const used = new Set(usedTools);
  return (
    <section className="panel">
      <h3 className="panel-title">
        <Activity size={14} /> MCP Tool Timeline
      </h3>
      <div className="timeline">
        {STEPS.map((s, i) => {
          const isFinal = i === STEPS.length - 1;
          const active = isFinal || used.has(s.tool);
          return (
            <div
              key={s.tool}
              className={`timeline-item ${isFinal ? "is-final" : ""}`}
              style={{ opacity: active ? 1 : 0.45 }}
            >
              {s.tool} <small>{s.note}</small>
            </div>
          );
        })}
      </div>
    </section>
  );
}
