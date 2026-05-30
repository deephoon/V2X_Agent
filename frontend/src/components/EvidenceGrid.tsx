import { Database } from "lucide-react";
import type { Evidence } from "../types/v2x";

function Cell({ label, value, tone }: { label: string; value: React.ReactNode; tone?: string }) {
  return (
    <div className="evidence-cell">
      <div className="evidence-label">{label}</div>
      <div className={`evidence-value ${tone ?? ""}`}>{value}</div>
    </div>
  );
}

export function EvidenceGrid({ evidence }: { evidence: Evidence }) {
  return (
    <section className="panel">
      <h3 className="panel-title">
        <Database size={14} /> Evidence (MCP)
      </h3>
      <div className="evidence-grid">
        <Cell label="Critical Object" value={evidence.critical_object} tone="cyan" />
        <Cell label="Object Type" value={evidence.object_type} />
        <Cell label="Detection Source" value={evidence.source} />
        <Cell label="Object Heading" value={`${evidence.object_heading_deg}°`} />
        <Cell label="Confidence" value={`${(evidence.confidence * 100).toFixed(0)}%`} />
        <Cell label="Distance" value={`${evidence.distance_m.toFixed(2)} m`} />
        <Cell label="TTC" value={`${evidence.ttc_sec.toFixed(2)} s`} tone="danger" />
        <Cell label="Ego Accel" value={`${evidence.ego_accel_mps2} m/s²`} />
        <Cell label="Road μ" value={evidence.road_friction.toFixed(2)} tone={evidence.road_friction < 0.5 ? "warning" : ""} />
        <Cell label="Visibility" value={`${evidence.visibility_m} m`} tone={evidence.visibility_m < 100 ? "warning" : ""} />
        <Cell label="Latency" value={`${evidence.latency_ms} ms`} tone={evidence.latency_ms > 100 ? "warning" : ""} />
        <Cell label="Packet Loss" value={`${(evidence.packet_loss * 100).toFixed(1)}%`} tone={evidence.packet_loss > 0.03 ? "warning" : ""} />
        <Cell label="RSSI" value={`${evidence.rssi_dbm} dBm`} tone={evidence.rssi_dbm < -85 ? "warning" : ""} />
        <Cell label="Message Age" value={`${evidence.message_age_ms} ms`} tone={evidence.message_age_ms > 150 ? "warning" : ""} />
        <Cell label="Base Risk" value={(evidence.base_risk_score ?? 0).toFixed(2)} />
        <Cell label="Adjusted Risk" value={(evidence.adjusted_risk_score ?? 0).toFixed(2)} tone="danger" />
        <Cell label="Brake x" value={(evidence.braking_multiplier ?? 1).toFixed(2)} />
        <Cell label="Weather x" value={(evidence.weather_risk_multiplier ?? 1).toFixed(2)} />
        <Cell label="Traffic x" value={(evidence.traffic_risk_multiplier ?? 1).toFixed(2)} />
      </div>
    </section>
  );
}
