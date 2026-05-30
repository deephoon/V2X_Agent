import { useEffect, useMemo, useState } from "react";
import { Loader2, ServerCrash, PanelRightOpen, PanelRightClose } from "lucide-react";

import { analyzeScenario, getApiBase, getHealth, getScenarios, sendChat } from "./api/v2xApi";
import type { BridgeAnalyzeResponse, Scenario, SafetyResult } from "./types/v2x";

import { CockpitHeader } from "./components/CockpitHeader";
import { ScenarioPanel } from "./components/ScenarioPanel";
import { XaiHudPanel } from "./components/XaiHudPanel";
import { EvidenceGrid } from "./components/EvidenceGrid";
import { WeatherCard } from "./components/WeatherCard";
import { TrafficContextCard } from "./components/TrafficContextCard";
import { EVChargingStationCard } from "./components/EVChargingStationCard";
import { VehicleInfoCard } from "./components/VehicleInfoCard";
import { RecommendedActions } from "./components/RecommendedActions";
import { McpTimeline } from "./components/McpTimeline";
import { TcpFlowPanel } from "./components/TcpFlowPanel";

export default function App() {
  const [scenarios, setScenarios] = useState<Scenario[]>([]);
  const [selectedId, setSelectedId] = useState<string>("S002");
  const [tcpHost, setTcpHost] = useState("127.0.0.1");
  const [tcpPort, setTcpPort] = useState(9000);

  const [bridgeOnline, setBridgeOnline] = useState<boolean | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [response, setResponse] = useState<BridgeAnalyzeResponse | null>(null);
  const [showDevPanel, setShowDevPanel] = useState(false);
  const [chatHistory, setChatHistory] = useState<{role: 'user'|'agent', text: string}[]>([]);

  useEffect(() => {
    getHealth()
      .then(() => setBridgeOnline(true))
      .catch(() => setBridgeOnline(false));

    getScenarios()
      .then((data) => {
        setScenarios(data);
        if (!data.find((s) => s.scenario_id === "S002") && data.length > 0) {
          setSelectedId(data[0].scenario_id);
        }
      })
      .catch((e) => setError(
        `시나리오 로드 실패: ${e.message}. FastAPI Bridge가 켜져 있는지 확인하세요 ` +
        `(uvicorn backend.api_bridge:app --host 127.0.0.1 --port 8000)`
      ));
  }, []);

  const handleAnalyze = async () => {
    setLoading(true);
    setError(null);
    setResponse(null);
    setChatHistory([]); // Clear chat history on new analysis
    try {
      const data = await analyzeScenario(selectedId, tcpHost, tcpPort);
      setResponse(data);
      if (data.bridge_status === "error") {
        setError(`[${data.error_type}] ${data.message}`);
      } else if (data.tcp_response?.result?.gemini) {
        // Initialize history with the first briefing
        const briefing = data.tcp_response.result.gemini.driver_briefing;
        const proactive = data.tcp_response.result.gemini.proactive_suggestion;
        let initialText = briefing;
        if (proactive) initialText += `\n\n${proactive}`;
        setChatHistory([{ role: 'agent', text: initialText }]);
      }
    } catch (e: any) {
      setError(`FastAPI Bridge에 연결할 수 없습니다: ${e.message}`);
      setBridgeOnline(false);
    } finally {
      setLoading(false);
    }
  };

  const handleChat = async (message: string) => {
    if (!result || !result.gemini) return;
    
    // Optimistically add user message
    setChatHistory(prev => [...prev, { role: 'user', text: message }]);
    setLoading(true);
    
    try {
      const context = { ...result };
      // @ts-ignore
      delete context.gemini;
      
      const data = await sendChat(message, result.gemini, context, tcpHost, tcpPort);
      if (data.bridge_status === "success" && data.tcp_response.status === "success" && data.tcp_response.result) {
        const newGemini = data.tcp_response.result.gemini;
        
        // Add agent response
        let agentText = newGemini.driver_briefing;
        if (newGemini.proactive_suggestion) agentText += `\n\n${newGemini.proactive_suggestion}`;
        setChatHistory(prev => [...prev, { role: 'agent', text: agentText }]);

        // Update the current gemini briefing in the result
        setResponse(prev => {
          if (!prev || prev.bridge_status !== "success" || prev.tcp_response.status !== "success") return prev;
          return {
            ...prev,
            tcp_response: {
              ...prev.tcp_response,
              result: {
                ...prev.tcp_response.result!,
                gemini: {
                  ...prev.tcp_response.result!.gemini,
                  driver_briefing: newGemini.driver_briefing,
                  proactive_suggestion: newGemini.proactive_suggestion
                }
              }
            }
          };
        });
      }
    } catch (e: any) {
      setError(`채팅 전송 실패: ${e.message}`);
    } finally {
      setLoading(false);
    }
  };

  const result: SafetyResult | null = useMemo(() => {
    if (!response || response.bridge_status !== "success") return null;
    if (response.tcp_response.status !== "success") return null;
    return response.tcp_response.result ?? null;
  }, [response]);

  const success = response && response.bridge_status === "success";

  return (
    <div className="cockpit">
      <CockpitHeader bridgeOnline={bridgeOnline} />

      <ScenarioPanel
        scenarios={scenarios}
        selectedId={selectedId}
        onSelect={setSelectedId}
        tcpHost={tcpHost}
        tcpPort={tcpPort}
        bridgeBase={getApiBase()}
        onTcpHostChange={setTcpHost}
        onTcpPortChange={setTcpPort}
        onAnalyze={handleAnalyze}
        loading={loading}
      />

      <div className="cockpit-main">
        <div className="col-main">
          <div style={{ display: "flex", justifyContent: "flex-end", marginBottom: -10 }}>
            <button 
              className="btn" 
              style={{ width: "auto", padding: "6px 12px", background: "var(--panel-elev)", border: "1px solid var(--border)", color: "var(--text-2)" }}
              onClick={() => setShowDevPanel(!showDevPanel)}
            >
              {showDevPanel ? <PanelRightClose size={14} /> : <PanelRightOpen size={14} />}
              {showDevPanel ? "개발자 패널 숨기기" : "개발자 패널 열기"}
            </button>
          </div>
          {loading && (
            <div className="notice">
              <Loader2 className="spin" size={28} color="var(--cyan)" />
              <div>
                <h3>V2X Safety Agent 분석 중...</h3>
                <p>FastAPI Bridge → Python TCP Client → TCP Server → MCP Tools → Gemini</p>
              </div>
            </div>
          )}

          {error && !loading && (
            <div className="notice is-error">
              <ServerCrash size={28} color="var(--danger)" />
              <div>
                <h3>오류</h3>
                <p>{error}</p>
              </div>
            </div>
          )}

          {!loading && !result && !error && (
            <div className="panel empty">
              <div className="pulse-dot" />
              <h3>Scenario를 선택하고 Analyze를 누르세요</h3>
              <p>기본 시연 시나리오: S002 · blind_spot_pedestrian</p>
            </div>
          )}

          {result && (
            <>
              <XaiHudPanel
                riskLevel={result.risk_level}
                riskScore={result.risk_score}
                baseRiskScore={result.base_risk_score ?? result.risk_score}
                adjustedRiskScore={result.adjusted_risk_score ?? result.risk_score}
                brakingMultiplier={result.braking_multiplier ?? 1.0}
                weatherRiskMultiplier={result.weather_risk_multiplier ?? 1.0}
                trafficRiskMultiplier={result.traffic_risk_multiplier ?? 1.0}
                scene={result.scene}
                gemini={result.gemini}
                evidence={result.evidence}
                onChat={handleChat}
                isChatting={loading}
                chatHistory={chatHistory}
              />
            </>
          )}
        </div>

        <div className={`col-side ${showDevPanel ? "" : "is-collapsed"}`}>
          {result && (
            <EvidenceGrid evidence={result.evidence} />
          )}
          {success && response.bridge_status === "success" ? (
            <TcpFlowPanel
              tcpHost={response.tcp_host}
              tcpPort={response.tcp_port}
              roundtripMs={response.tcp_roundtrip_ms}
              requestId={response.tcp_response.request_id}
              status={response.tcp_response.status}
            />
          ) : (
            <TcpFlowPanel tcpHost={tcpHost} tcpPort={tcpPort} />
          )}

          {result && (
            <>
              <RecommendedActions
                actions={result.recommendations}
                highRisk={result.risk_level === "HIGH"}
              />
              <WeatherCard weather={result.weather} />
              <TrafficContextCard traffic={result.traffic} />
              <EVChargingStationCard stationContext={result.ev_charging_station} />
              <VehicleInfoCard vehicle={result.vehicle_info} />
              <McpTimeline usedTools={result.used_tools} />
            </>
          )}
        </div>
      </div>
    </div>
  );
}
