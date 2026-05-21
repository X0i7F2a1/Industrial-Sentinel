# src/utils/mock_data.py
"""
Generates realistic mock data for testing and demonstrating the system flow,
especially raw AOI defect alerts and process parameters.
"""
from typing import Dict, Any, List
import random
from datetime import datetime

def generate_aoi_defect_alert(board_id: str) -> Dict[str, Any]:
    """Generates a single mock AOI alert payload."""
    
    # 1. Select defect type randomly from the defined set of issues
    defect_type = random.choice(["short", "open", "tombstone", "bridge", "insufficient solder", "excess solder", "misalignment", "void"])

    # 2. Generate coordinates within a simulated PCB area (e.g., 0-200mm)
    coords = {
        "x": round(random.uniform(5, 195), 2),
        "y": round(random.uniform(5, 195), 2),
        "w": round(random.uniform(0.1, 5.0), 2),
        "h": round(random.uniform(0.1, 5.0), 2)
    }
    
    # 3. Generate realistic severity (biased toward minor to moderate defects)
    severity = round(random.uniform(0.4, 0.95), 2)
    
    return {
        "board_id": board_id,
        "alert_timestamp": datetime.utcnow().isoformat(),
        "defect_type": defect_type,
        "coordinates": coords,
        "preliminary_severity": severity,
        "image_path": f"/mock/images/{board_id}_{datetime.now().strftime('%Y%m%d_%H%M')}.jpg", # Placeholder image path
    }

def generate_production_params() -> Dict[str, Any]:
    """Generates a mock set of current production line parameters."""
    return {
        "temperature_profile": {"reflow_peak": 235.0, "soak_zone": 180.0},
        "solder_paste_viscosity_mPaS": round(random.uniform(50, 150), 1),
        "placement_speed_mm/s": round(random.uniform(20, 60), 1),
        "pick_and_place_z_offset_microns": round(random.uniform(-5, 5), 1)
    }

def generate_multiple_alerts(count: int, board_id: str = "PCB-TEST-001") -> List[Dict[str, Any]]:
    """Generates a list of 'N' mock AOI defect alerts."""
    return [generate_aoi_defect_alert(board_id) for _ in range(count)]