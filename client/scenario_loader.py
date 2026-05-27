from pathlib import Path
import pandas as pd

DEFAULT_CSV_PATH = str(Path(__file__).resolve().parent.parent / "data" / "v2x_scenarios.csv")


def load_all_scenarios(csv_path: str = DEFAULT_CSV_PATH) -> pd.DataFrame:
    return pd.read_csv(csv_path)


def load_scenario(scenario_id: str, csv_path: str = DEFAULT_CSV_PATH) -> dict:
    df = pd.read_csv(csv_path)
    row = df[df["scenario_id"] == scenario_id]
    if row.empty:
        raise ValueError(f"Scenario ID {scenario_id} not found in {csv_path}")
    row = row.iloc[0]

    return {
        "scenario_id": str(row["scenario_id"]),
        "scenario_name": str(row["scenario_name"]),
        "ego": {
            "x": 0.0,
            "y": 0.0,
            "speed_mps": float(row["ego_speed_mps"]),
            "accel_mps2": float(row["ego_accel_mps2"]),
            "heading_deg": float(row["ego_heading_deg"]),
        },
        "object": {
            "object_id": str(row["object_id"]),
            "object_type": str(row["object_type"]),
            "x": float(row["object_x"]),
            "y": float(row["object_y"]),
            "speed_mps": float(row["object_speed_mps"]),
            "heading_deg": float(row["object_heading_deg"]),
            "source": str(row["source"]),
            "confidence": float(row["confidence"]),
        },
        "network": {
            "latency_ms": int(row["latency_ms"]),
            "packet_loss": float(row["packet_loss"]),
            "rssi_dbm": int(row["network_rssi_dbm"]),
            "message_age_ms": int(row["message_age_ms"]),
        },
        "environment": {
            "road_friction": float(row["road_friction"]),
            "visibility_m": int(row["visibility_m"]),
        },
        "vehicle": {
            "vin": str(row["vin"]),
        },
        "location": {
            "lat": float(row["lat"]),
            "lon": float(row["lon"]),
            "name": str(row["location_name"]),
        },
    }
