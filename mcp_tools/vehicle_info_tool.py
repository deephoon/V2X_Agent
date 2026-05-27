import requests


BRAKING_PROFILE_NOTE = (
    "NHTSA vPIC does not provide direct braking performance. This profile is a "
    "conservative assignment multiplier for this project, estimated from vehicle "
    "type/body class."
)


def _clean(value) -> str:
    if value is None:
        return "Unknown"
    value = str(value).strip()
    return value if value else "Unknown"


def estimate_braking_profile(vehicle_type: str, body_class: str) -> dict:
    combined = f"{vehicle_type} {body_class}".upper()

    if any(token in combined for token in ["TRUCK", "SUV", "MULTIPURPOSE"]):
        category = "suv_or_truck"
        multiplier = 1.15
    elif "BUS" in combined:
        category = "bus"
        multiplier = 1.25
    elif "MOTORCYCLE" in combined:
        category = "motorcycle"
        multiplier = 0.95
    elif any(token in combined for token in ["PASSENGER", "SEDAN"]):
        category = "passenger_sedan"
        multiplier = 1.0
    else:
        category = "unknown_vehicle"
        multiplier = 1.1

    return {
        "category": category,
        "base_reaction_time_sec": 1.2,
        "braking_distance_multiplier": multiplier,
        "confidence": "estimated",
        "note": BRAKING_PROFILE_NOTE,
    }


def _fallback_vehicle_info(vin: str) -> dict:
    vehicle_type = "Unknown"
    body_class = "Unknown"
    return {
        "source": "NHTSA vPIC",
        "status": "fallback",
        "vin": vin,
        "make": "Unknown",
        "model": "Unknown",
        "model_year": "Unknown",
        "vehicle_type": vehicle_type,
        "body_class": body_class,
        "fuel_type": "Unknown",
        "braking_profile": estimate_braking_profile(vehicle_type, body_class),
    }


def get_vehicle_info(vin: str) -> dict:
    url = f"https://vpic.nhtsa.dot.gov/api/vehicles/DecodeVinValues/{vin}?format=json"
    
    try:
        response = requests.get(url, timeout=5)
        response.raise_for_status()
        data = response.json()
        
        results = data.get("Results", [])
        if not results:
            raise ValueError("No results found")
            
        result = results[0]
        vehicle_type = _clean(result.get("VehicleType"))
        body_class = _clean(result.get("BodyClass"))
        return {
            "source": "NHTSA vPIC",
            "status": "success",
            "vin": vin,
            "make": _clean(result.get("Make")),
            "model": _clean(result.get("Model")),
            "model_year": _clean(result.get("ModelYear")),
            "vehicle_type": vehicle_type,
            "body_class": body_class,
            "fuel_type": _clean(result.get("FuelTypePrimary")),
            "braking_profile": estimate_braking_profile(vehicle_type, body_class),
        }
    except Exception:
        return _fallback_vehicle_info(vin)
