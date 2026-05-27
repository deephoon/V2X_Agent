import { Play, Radio } from "lucide-react";
import type { Scenario } from "../types/v2x";

interface Props {
  scenarios: Scenario[];
  selectedId: string;
  onSelect: (id: string) => void;
  tcpHost: string;
  tcpPort: number;
  bridgeBase: string;
  onTcpHostChange: (v: string) => void;
  onTcpPortChange: (v: number) => void;
  onAnalyze: () => void;
  loading: boolean;
}

export function ScenarioPanel({
  scenarios,
  selectedId,
  onSelect,
  tcpHost,
  tcpPort,
  bridgeBase,
  onTcpHostChange,
  onTcpPortChange,
  onAnalyze,
  loading,
}: Props) {
  const selected = scenarios.find((s) => s.scenario_id === selectedId);

  return (
    <aside className="panel cockpit-side col">
      <div>
        <h3 className="panel-title">
          <Radio size={14} /> Scenario Library
        </h3>
        <div className="scenario-list">
          {scenarios.map((s) => (
            <button
              key={s.scenario_id}
              className={`scenario-card ${s.scenario_id === selectedId ? "is-active" : ""}`}
              onClick={() => onSelect(s.scenario_id)}
            >
              <div className="scenario-id">{s.scenario_id}</div>
              <div className="scenario-name">{s.scenario_name}</div>
              <div className="scenario-meta">
                {s.object_type} · {s.source} · {s.latency_ms}ms
              </div>
            </button>
          ))}
        </div>
      </div>

      {selected && (
        <div>
          <h3 className="panel-title">Selected</h3>
          <div className="kv"><span>Scenario</span><b>{selected.scenario_name}</b></div>
          <div className="kv"><span>Object</span><b>{selected.object_type}</b></div>
          <div className="kv"><span>Source</span><b>{selected.source}</b></div>
          <div className="kv"><span>Location</span><b>{selected.location_name}</b></div>
          <div className="kv"><span>Latency</span><b>{selected.latency_ms} ms</b></div>
          <div className="kv"><span>Packet Loss</span><b>{(selected.packet_loss * 100).toFixed(1)}%</b></div>
          <div className="kv"><span>RSSI</span><b>{selected.network_rssi_dbm} dBm</b></div>
          <div className="kv"><span>Message Age</span><b>{selected.message_age_ms} ms</b></div>
          <div className="kv"><span>Road μ</span><b>{selected.road_friction}</b></div>
          <div className="kv"><span>Visibility</span><b>{selected.visibility_m} m</b></div>
        </div>
      )}

      <div>
        <h3 className="panel-title">Bridge / TCP</h3>
        <div style={{ display: "flex", gap: 6 }}>
          <input
            className="input"
            style={{ flex: 1, minWidth: 0 }}
            value={tcpHost}
            onChange={(e) => onTcpHostChange(e.target.value)}
            placeholder="TCP host"
          />
          <input
            className="input"
            style={{ width: 80, flexShrink: 0 }}
            type="number"
            value={tcpPort}
            onChange={(e) => onTcpPortChange(Number(e.target.value))}
          />
        </div>
        <div className="scenario-meta" style={{ marginTop: 6 }}>
          Bridge: <span style={{ color: "var(--cyan)" }}>{bridgeBase}</span>
        </div>
      </div>

      <button className="btn btn-primary" onClick={onAnalyze} disabled={loading || !selectedId}>
        <Play size={14} />
        {loading ? "Analyzing..." : "Analyze Scenario"}
      </button>
    </aside>
  );
}
