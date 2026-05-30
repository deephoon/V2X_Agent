import { Network } from "lucide-react";

interface Props {
  tcpHost: string;
  tcpPort: number;
  roundtripMs?: number;
  requestId?: string;
  status?: string;
}

const NODES: { label: string; sub: string; tcp?: boolean }[] = [
  { label: "React UI", sub: "browser" },
  { label: "FastAPI Bridge", sub: "HTTP → TCP" },
  { label: "Python TCP Client", sub: "socket.connect", tcp: true },
  { label: "Python TCP Server", sub: "socket.accept", tcp: true },
  { label: "AI Agent Controller", sub: "server-side" },
  { label: "MCP Tools", sub: "Vehicle · Weather · Traffic · Risk · QoS · EV" },
  { label: "Gemini", sub: "briefing or fallback" },
  { label: "TCP Response", sub: "JSON + <END>", tcp: true },
  { label: "React UI", sub: "render result" },
];

export function TcpFlowPanel({ tcpHost, tcpPort, roundtripMs, requestId, status }: Props) {
  return (
    <section className="panel panel--glow-cyan">
      <h3 className="panel-title" style={{ display: "flex", justifyContent: "space-between" }}>
        <span style={{ display: "inline-flex", alignItems: "center", gap: 8 }}>
          <Network size={14} /> TCP/IP Communication Flow
        </span>
        <span className="badge badge--lime">core requirement</span>
      </h3>
      <div className="tcp-flow">
        {NODES.map((n, i) => (
          <div key={i} className={`tcp-node ${n.tcp ? "tcp" : ""}`}>
            <b>{n.label}</b>
            <small>{n.sub}</small>
          </div>
        ))}
      </div>
      <div className="tcp-meta">
        TCP endpoint: <b>{tcpHost}:{tcpPort}</b>
        {roundtripMs != null && <> · roundtrip: <b>{roundtripMs} ms</b></>}
        {requestId && <> · request_id: <b>{requestId}</b></>}
        {status && <> · status: <b>{status}</b></>}
      </div>
    </section>
  );
}
