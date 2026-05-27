import { Radar } from "lucide-react";
import type { Scene } from "../types/v2x";

interface Props {
  scene: Scene;
  evidence: {
    distance_m: number;
    ttc_sec: number;
    object_type: string;
    source: string;
  };
}

// Map (x forward, y lateral) onto an "ego-down" radar canvas.
//   forward (object.x>0) → up on screen
//   right (object.y>0)   → right on screen
export function VehicleRadarView({ scene, evidence }: Props) {
  const MAX_RANGE = 40;
  const x = Math.max(-MAX_RANGE, Math.min(scene.object.x, MAX_RANGE));
  const y = Math.max(-MAX_RANGE, Math.min(scene.object.y, MAX_RANGE));

  const verticalPct = 14 + (Math.max(x, 0) / MAX_RANGE) * 72; // 14% to 86% from bottom
  const horizontalPct = 50 + (y / MAX_RANGE) * 42;

  const objClass =
    evidence.object_type === "pedestrian"
      ? "pedestrian"
      : evidence.object_type === "vehicle"
      ? "vehicle"
      : "unknown";

  return (
    <div className="radar">
      <div className="radar-rings" />
      <div className="radar-grid" />
      <div className="radar-axis" />
      <div className="radar-scan-line" />
      <div className="radar-legend">
        <Radar size={11} style={{ verticalAlign: -1, marginRight: 4 }} />
        EGO · {MAX_RANGE}m range
      </div>
      {evidence.source === "infrastructure" && (
        <div className="rsu-pill">RSU DETECTED</div>
      )}

      {/* range labels */}
      <div className="range-label" style={{ bottom: "30%" }}>10m</div>
      <div className="range-label" style={{ bottom: "55%" }}>20m</div>
      <div className="range-label" style={{ bottom: "80%" }}>30m</div>

      <div className="radar-ego">
        <div className="ego-cone" />
      </div>

      <div
        className={`radar-obj ${objClass}`}
        style={{ left: `${horizontalPct}%`, bottom: `${verticalPct}%` }}
      >
        <span className="radar-obj-pulse" />
      </div>
      <div
        className="radar-label"
        style={{ left: `${horizontalPct}%`, bottom: `calc(${verticalPct}% + 18px)` }}
      >
        {evidence.object_type.toUpperCase()} · {evidence.distance_m.toFixed(1)}m · TTC {evidence.ttc_sec.toFixed(1)}s
      </div>
    </div>
  );
}
