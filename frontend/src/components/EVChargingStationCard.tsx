import { BatteryCharging } from "lucide-react";
import type { EVChargingStationContext } from "../types/v2x";

const FALLBACK_CONTEXT: EVChargingStationContext = {
  source: "fallback",
  status: "fallback",
  nearest_station: {
    name: "Not requested",
    distance_km: 0,
    available_chargers: null,
  },
  safety_note: "위험도가 HIGH가 아닐 때는 안전 정차/충전 후보 Tool을 호출하지 않습니다.",
};

export function EVChargingStationCard({ stationContext }: { stationContext: EVChargingStationContext | null }) {
  const context = stationContext ?? FALLBACK_CONTEXT;
  return (
    <section className="panel">
      <h3 className="panel-title" style={{ justifyContent: "space-between", display: "flex" }}>
        <span style={{ display: "inline-flex", alignItems: "center", gap: 8 }}>
          <BatteryCharging size={14} /> EV Safe Stop
        </span>
        <span className={`status-pill ${context.status === "success" ? "success" : "fallback"}`}>
          {context.source} · {context.status}
        </span>
      </h3>
      <div className="kv"><span>Station</span><b>{context.nearest_station.name}</b></div>
      <div className="kv"><span>Distance</span><b>{context.nearest_station.distance_km.toFixed(1)} km</b></div>
      <div className="kv"><span>Available</span><b>{context.nearest_station.available_chargers ?? "N/A"}</b></div>
      <p className="scenario-meta" style={{ marginTop: 8 }}>{context.safety_note}</p>
    </section>
  );
}
