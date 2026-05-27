import { Brain, Sparkles, Zap } from "lucide-react";
import type { GeminiBriefing } from "../types/v2x";

export function GeminiBriefingCard({ gemini }: { gemini: GeminiBriefing }) {
  const isLive = gemini.source === "Gemini";
  return (
    <section className="panel">
      <h3 className="panel-title" style={{ display: "flex", justifyContent: "space-between" }}>
        <span style={{ display: "inline-flex", alignItems: "center", gap: 8 }}>
          <Sparkles size={14} /> XAI Reasoning Detail
        </span>
        <span className={`status-pill ${isLive ? "success" : "fallback"}`}>
          {gemini.source} · {gemini.model}
        </span>
      </h3>
      <div style={{ fontSize: 12, color: "var(--text-2)", marginBottom: 12 }}>{gemini.summary}</div>

      <div className="xai-row">
        <div className="xai-row-icon"><Zap size={14} /></div>
        <div>
          <div className="xai-row-label">Immediate Action</div>
          <div className="xai-row-text" style={{ color: "var(--danger)" }}>{gemini.immediate_action}</div>
        </div>
      </div>

      <div className="xai-row">
        <div className="xai-row-icon"><Brain size={14} /></div>
        <div>
          <div className="xai-row-label">Agent Reasoning</div>
          <div className="xai-row-text">{gemini.agent_reasoning}</div>
        </div>
      </div>

      <div className="xai-row">
        <div className="xai-row-icon"><Sparkles size={14} /></div>
        <div>
          <div className="xai-row-label">Voice Briefing</div>
          <div className="xai-row-text">{gemini.driver_briefing}</div>
        </div>
      </div>

      {!isLive && (
        <p className="scenario-meta" style={{ marginTop: 10 }}>
          ※ GEMINI_API_KEY 미설정 또는 호출 실패로 fallback 출력입니다.
        </p>
      )}
    </section>
  );
}
