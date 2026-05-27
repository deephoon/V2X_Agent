import { Car } from "lucide-react";
import type { VehicleInfo } from "../types/v2x";

export function VehicleInfoCard({ vehicle }: { vehicle: VehicleInfo }) {
  const profile = vehicle.braking_profile ?? {
    category: "unknown_vehicle",
    base_reaction_time_sec: 1.2,
    braking_distance_multiplier: 1.0,
    confidence: "unknown",
    note: "Braking profile was not included in this response.",
  };

  return (
    <section className="panel">
      <h3 className="panel-title" style={{ display: "flex", justifyContent: "space-between" }}>
        <span style={{ display: "inline-flex", alignItems: "center", gap: 8 }}>
          <Car size={14} /> Vehicle Info
        </span>
        <span className={`status-pill ${vehicle.status === "success" ? "success" : "fallback"}`}>
          {vehicle.source} · {vehicle.status}
        </span>
      </h3>
      <div className="kv"><span>VIN</span><b>{vehicle.vin}</b></div>
      <div className="kv"><span>Make</span><b>{vehicle.make}</b></div>
      <div className="kv"><span>Model</span><b>{vehicle.model}</b></div>
      <div className="kv"><span>Year</span><b>{vehicle.model_year}</b></div>
      <div className="kv"><span>Type</span><b>{vehicle.vehicle_type}</b></div>
      <div className="kv"><span>Body</span><b>{vehicle.body_class}</b></div>
      <div className="kv"><span>Fuel</span><b>{vehicle.fuel_type}</b></div>
      <div className="kv"><span>Brake Category</span><b>{profile.category}</b></div>
      <div className="kv"><span>Reaction Time</span><b>{profile.base_reaction_time_sec.toFixed(1)} s</b></div>
      <div className="kv"><span>Brake Multiplier</span><b>{profile.braking_distance_multiplier.toFixed(2)}x</b></div>
      <div className="kv"><span>Confidence</span><b>{profile.confidence}</b></div>
      <p className="muted-note">{profile.note}</p>
    </section>
  );
}
