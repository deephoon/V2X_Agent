import { Activity } from "lucide-react";

const STEPS: { tool: string; note: string }[] = [
  { tool: "VehicleInfoTool", note: "NHTSA vPIC VIN 디코딩 / 제동 보정 계수 추정" },
  { tool: "RiskAnalysisTool", note: "TTC / 거리 / 차량 제동 보정 위험도 계산" },
  { tool: "NetworkQoSTool", note: "V2X latency / packet loss / message age 평가" },
  { tool: "WeatherContextTool", note: "Open-Meteo 현장 날씨 컨텍스트 수집" },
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
