import { CloudRain } from "lucide-react";
import type { WeatherContext } from "../types/v2x";

export function WeatherCard({ weather }: { weather: WeatherContext }) {
  return (
    <section className="panel">
      <h3 className="panel-title" style={{ justifyContent: "space-between", display: "flex" }}>
        <span style={{ display: "inline-flex", alignItems: "center", gap: 8 }}>
          <CloudRain size={14} /> Weather Context
        </span>
        <span className={`status-pill ${weather.status === "success" ? "success" : "fallback"}`}>
          {weather.source} · {weather.status}
        </span>
      </h3>
      <div className="kv"><span>Weather</span><b>{weather.weather_status}</b></div>
      <div className="kv"><span>Temperature</span><b>{weather.temperature_c ?? "N/A"} °C</b></div>
      <div className="kv"><span>Precipitation</span><b>{weather.precipitation_mm} mm</b></div>
      <div className="kv"><span>Rain</span><b>{weather.rain_mm} mm</b></div>
      <div className="kv"><span>Wind</span><b>{weather.wind_speed_mps ?? weather.wind_speed_10m ?? "N/A"} m/s</b></div>
      <div className="kv"><span>Road</span><b>{weather.road_context}</b></div>
      <div className="kv"><span>Risk Multiplier</span><b>{(weather.weather_risk_multiplier ?? 1).toFixed(2)}x</b></div>
      <p className="scenario-meta" style={{ marginTop: 8 }}>{weather.safety_note}</p>
    </section>
  );
}
