import { ShieldCheck } from "lucide-react";

export function CockpitHeader({ bridgeOnline }: { bridgeOnline: boolean | null }) {
  return (
    <header className="header cockpit-header">
      <div className="header-brand">
        <div className="brand-logo">V2X</div>
        <div>
          <small>SOONGSIL · DATA COMMUNICATIONS</small>
          <h1>V2X SAFETY COCKPIT</h1>
        </div>
      </div>

      <div style={{ display: "flex", alignItems: "center", gap: 16 }}>
        <div className="flow-chip">
          React UI &nbsp;→&nbsp; <b>FastAPI Bridge</b> &nbsp;→&nbsp;{" "}
          <b>Python TCP Client</b> &nbsp;→&nbsp; <b>TCP Server</b>
        </div>
        <div className="header-badges">
          <span className="badge badge--lime">TCP/IP</span>
          <span className="badge badge--cyan">MCP Agent</span>
          <span className="badge badge--violet">Gemini</span>
          <span className="badge">Weather</span>
          <span className="badge">Vehicle</span>
          <span
            className="badge"
            style={{
              display: "inline-flex",
              gap: 6,
              alignItems: "center",
              color: bridgeOnline ? "var(--success)" : "var(--danger)",
            }}
          >
            <ShieldCheck size={12} />
            {bridgeOnline == null ? "checking..." : bridgeOnline ? "Bridge ON" : "Bridge OFF"}
          </span>
        </div>
      </div>
    </header>
  );
}
