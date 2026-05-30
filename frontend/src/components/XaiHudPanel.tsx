import { useState, useEffect } from "react";
import { Brain, Zap, Send, Loader2, Volume2, VolumeX } from "lucide-react";
import type { GeminiBriefing, RiskLevel, Scene } from "../types/v2x";
import { VehicleRadarView } from "./VehicleRadarView";

interface Props {
  riskLevel: RiskLevel;
  riskScore: number;
  baseRiskScore: number;
  adjustedRiskScore: number;
  brakingMultiplier: number;
  weatherRiskMultiplier: number;
  trafficRiskMultiplier: number;
  scene: Scene;
  gemini: GeminiBriefing;
  evidence: { distance_m: number; ttc_sec: number; object_type: string; source: string };
  onChat?: (message: string) => void;
  isChatting?: boolean;
  chatHistory?: { role: 'user'|'agent', text: string }[];
}

export function XaiHudPanel({
  riskLevel,
  riskScore,
  baseRiskScore,
  adjustedRiskScore,
  brakingMultiplier,
  weatherRiskMultiplier,
  trafficRiskMultiplier,
  scene,
  gemini,
  evidence,
  onChat,
  isChatting,
  chatHistory = [],
}: Props) {
  const [chatMessage, setChatMessage] = useState("");
  const [voiceEnabled, setVoiceEnabled] = useState(true);

  useEffect(() => {
    if (!voiceEnabled || !('speechSynthesis' in window)) return;
    
    let textToSpeak = gemini.driver_briefing;
    if (gemini.proactive_suggestion) textToSpeak += " " + gemini.proactive_suggestion;
    
    window.speechSynthesis.cancel();
    const u = new SpeechSynthesisUtterance(textToSpeak);
    u.lang = 'ko-KR';
    u.rate = 1.0;
    u.pitch = 0.95;
    
    // We need to wait for voices to load in some browsers, but if they are ready:
    const voices = window.speechSynthesis.getVoices();
    const koVoice = voices.find(v => /ko-KR|Korean|한국/i.test(v.lang + ' ' + v.name));
    if (koVoice) u.voice = koVoice;
    
    window.speechSynthesis.speak(u);
    
    return () => { window.speechSynthesis.cancel(); }
  }, [gemini.driver_briefing, gemini.proactive_suggestion]);

  const glow =
    riskLevel === "HIGH"
      ? "panel--glow-danger"
      : riskLevel === "MEDIUM"
      ? "panel--glow-warning"
      : "panel--glow-cyan";

  return (
    <section className={`panel ${glow} xai-hud`}>
      <div className="xai-top">
        <div className="xai-top-left">
          <span className="hud-eyebrow">V2X SAFETY AGENT · EXPLAINABLE AI</span>
          <h2 className={`xai-action ${riskLevel}`}>
            <Zap size={28} />
            {gemini.immediate_action}
          </h2>
          <div className="xai-reasoning">
            <Brain size={16} />
            <p>{gemini.agent_reasoning}</p>
          </div>
        </div>
        <div className="xai-risk">
          <span className="hud-eyebrow">Risk</span>
          <h1 className={`risk-level ${riskLevel}`}>{riskLevel}</h1>
          <div className="risk-score-line">
            score <b>{riskScore.toFixed(2)}</b>
          </div>
          <div className="risk-score-line">
            base <b>{baseRiskScore.toFixed(2)}</b>
          </div>
          <div className="risk-score-line">
            adjusted <b>{adjustedRiskScore.toFixed(2)}</b>
          </div>
          <div className="risk-score-line">
            braking x<b>{brakingMultiplier.toFixed(2)}</b>
          </div>
          <div className="risk-score-line">
            weather x<b>{weatherRiskMultiplier.toFixed(2)}</b>
          </div>
          <div className="risk-score-line">
            traffic x<b>{trafficRiskMultiplier.toFixed(2)}</b>
          </div>
        </div>
      </div>

      <VehicleRadarView
        scene={scene}
        evidence={{
          distance_m: evidence.distance_m,
          ttc_sec: evidence.ttc_sec,
          object_type: evidence.object_type,
          source: evidence.source,
        }}
      />

      <div className="xai-voice">
        <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
          <span className="voice-tag">
            {voiceEnabled && (
              <div className="audio-visualizer">
                <div className="bar"></div>
                <div className="bar"></div>
                <div className="bar"></div>
                <div className="bar"></div>
              </div>
            )}
            V2X AI AGENT
          </span>
          <button 
            onClick={() => {
              setVoiceEnabled(!voiceEnabled);
              if (voiceEnabled) window.speechSynthesis.cancel();
            }}
            className="voice-toggle-btn"
            title="TTS 음성 토글"
          >
            {voiceEnabled ? <Volume2 size={14} /> : <VolumeX size={14} />}
          </button>
        </div>
        <div className="xai-voice-content">
          <div className="chat-history-container">
            {chatHistory.length > 0 ? (
              chatHistory.map((msg, idx) => (
                <div key={idx} className={`chat-bubble ${msg.role === 'agent' ? 'chat-agent' : 'chat-user'}`}>
                  {msg.role === 'agent' && <div className="chat-avatar"><Brain size={12} /></div>}
                  <div className="chat-text">
                    {msg.text.split('\n').map((line, i) => (
                      <span key={i}>{line}<br/></span>
                    ))}
                  </div>
                </div>
              ))
            ) : (
              <div className="chat-bubble chat-agent">
                <div className="chat-avatar"><Brain size={12} /></div>
                <div className="chat-text">
                  {gemini.driver_briefing}
                  {gemini.proactive_suggestion && (
                    <>
                      <br/><br/>
                      <span className="proactive-text"><Zap size={12} /> {gemini.proactive_suggestion}</span>
                    </>
                  )}
                </div>
              </div>
            )}
            {isChatting && (
              <div className="chat-bubble chat-agent">
                <div className="chat-avatar"><Brain size={12} /></div>
                <div className="chat-text"><Loader2 size={14} className="spin" /></div>
              </div>
            )}
          </div>
          
          {onChat && (
            <form 
              className="chat-form" 
              onSubmit={(e) => {
                e.preventDefault();
                if (chatMessage.trim() && !isChatting) {
                  onChat(chatMessage);
                  setChatMessage("");
                }
              }}
              style={{ marginTop: 16, display: 'flex', gap: 8 }}
            >
              <input
                type="text"
                className="chat-input"
                placeholder="AI 에이전트에게 답변하기..."
                value={chatMessage}
                onChange={(e) => setChatMessage(e.target.value)}
                disabled={isChatting}
              />
              <button 
                type="submit" 
                className="chat-send-btn" 
                disabled={!chatMessage.trim() || isChatting}
              >
                {isChatting ? <Loader2 size={16} className="spin" /> : <Send size={16} />}
              </button>
            </form>
          )}
        </div>
      </div>
    </section>
  );
}
