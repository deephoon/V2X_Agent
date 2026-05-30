import { MapPin } from "lucide-react";
import type { TrafficContext } from "../types/v2x";

const FALLBACK_TRAFFIC: TrafficContext = {
  source: "fallback",
  status: "fallback",
  road_name: "Unknown road",
  traffic_status: "UNKNOWN",
  average_speed_kmh: null,
  traffic_risk_multiplier: 1.0,
  safety_note: "교통 컨텍스트가 포함되지 않은 응답입니다.",
};

export function TrafficContextCard({ traffic }: { traffic?: TrafficContext }) {
  const context = traffic ?? FALLBACK_TRAFFIC;

  return (
    <section className="panel">
      <h3 className="panel-title" style={{ justifyContent: "space-between", display: "flex" }}>
        <span style={{ display: "inline-flex", alignItems: "center", gap: 8 }}>
          <MapPin size={14} /> Traffic Context
        </span>
        <span className={`status-pill ${context.status === "success" ? "success" : "fallback"}`}>
          {context.source} · {context.status}
        </span>
      </h3>
      <div className="kv"><span>Road</span><b>{context.road_name}</b></div>
      <div className="kv"><span>Status</span><b>{context.traffic_status}</b></div>
      <div className="kv"><span>Avg Speed</span><b>{context.average_speed_kmh ?? "N/A"} km/h</b></div>
      <div className="kv"><span>Risk Multiplier</span><b>{context.traffic_risk_multiplier.toFixed(2)}x</b></div>
      <p className="scenario-meta" style={{ marginTop: 8 }}>{context.safety_note}</p>
    </section>
  );
}
