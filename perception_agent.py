# src/agents/perception_agent.py
"""
The Perception Agent is responsible for initial image processing 
and detecting physical defects on the SMT PCB boards using multi-modal reasoning.
Subscribes to 'aoi.defect_alert' and publishes structured DefectReport messages.
"""

import asyncio
from typing import Optional, Dict, Any, List
# Assuming necessary imports: BaseAgent, MessageBus, TokenTracker, etc.
# from .base_agent import BaseAgent
# from ..utils.token_tracker import TokenTracker 
# from ..utils.mock_data import generate_production_params

class PerceptionAgent(BaseAgent):
    def __init__(self, agent_id: str, bus: 'MessageBus', api_client: Any, token_tracker: 'TokenTracker'):
        super().__init__(agent_id, bus, api_client)
        self.token_tracker = token_tracker
        print("Perception Agent initialized. Subscribed to AOI alerts.")

    def _register_capabilities(self) -> list[dict]:
        """Announces the ability to detect defects from an image."""
        return [
            {
                "name": "detect_defects",
                "description": "Uses MiMo-V2.5-Pro multi-modal input (Image + Context) to locate and characterize physical PCB defects.",
                "input_schema": {"image_data_b64": str, "board_spec": dict}, 
                "output_schema": DefectReport 
            }
        ]

    async def process_message(self, message: 'AgentMessage') -> None:
        """Handles incoming AOI defect alerts."""
        if message["message_type"] == "aoi.defect_alert":
            await self._analyze_defect(payload=message["payload"], trace_id=message['trace_id'])

    async def _call_mimo_with_retry(self, prompt: str, image_b64: str) -> Optional[str]:
        """Wrapper for MiMo API call with retry logic."""
        MAX_RETRIES = 3
        for attempt in range(MAX_RETRIES):
            try:
                # Simulate calling self.api_client.call()
                await asyncio.sleep(0.1) # Simulate network latency
                
                # In a real scenario, this would handle the complex multi-modal API call
                print(f"Attempt {attempt+1}: Calling MiMo for defect analysis...")

                # Simulated Success Response JSON structure expected from MiMo:
                mock_json = f"""{{
                    "defect_id": "{str(uuid.uuid4())}", 
                    "defect_type": "short", 
                    "severity": {random.uniform(0.6, 1.0):.2f}, 
                    "location": {{"x": {random.uniform(5, 195):.2f}, "y": {random.uniform(5, 195):.2f}, "w": {random.uniform(0.1, 5.0):.2f}, "h": {random.uniform(0.1, 5.0):.2f}}},
                    "confidence": {random.uniform(0.8, 0.99):.2f}, 
                    "image_reference": "{image_b64}",
                    "timestamp": "{datetime.utcnow().isoformat()}"
                }}"""
                return mock_json

            except Exception as e:
                if attempt < MAX_RETRIES - 1:
                    print(f"API call failed, retrying in {2**attempt}s. Error: {e}")
                    await asyncio.sleep(2**attempt) # Exponential backoff
                else:
                    print("Max retries exceeded.")
                    return None
        return None


    async def _analyze_defect(self, payload: dict, trace_id: str) -> None:
        """
        Core method: Takes AOI alert and generates a structured DefectReport using MiMo.
        """
        print("--- Starting defect analysis pipeline ---")
        
        # 1. Prepare data for MiMo call
        image_b64 = payload.get("image_path", "N/A").encode('base64') # Simulation: base64 encoding of path
        process_params = generate_production_params()

        context = f"Current line parameters: {process_params}"

        # 2. Craft the detailed prompt for MiMo
        system_prompt = "You are an expert SMT quality inspector. Analyze the PCB image defect and provide structured assessment."
        user_prompt = (
            f"Analyze this AOI defect alert: Type={payload['defect_type']}, Coords={payload['coordinates']}. "
            f"Context provided: {context}. Identify the defect type, assess severity (0-1), "
            "and suggest immediate containment actions. Output MUST be a strict JSON object matching schema."
        )

        # 3. Call MiMo API with retries
        mock_json_output = await self._call_mimo_with_retry(user_prompt, image_b64)

        if not mock_json_output:
            print("Failed to get defect report after multiple retries.")
            return 

        try:
            # 4. Parse and validate output (Simulated JSON parsing)
            import json
            data = json.loads(mock_json_output)
            
            # We assume data matches DefectReport structure for this implementation
            defect_report = {
                "defect_id": data["defect_id"], 
                "defect_type": data["defect_type"], 
                "severity": data["severity"], 
                "location": data["location"], 
                "confidence": data["confidence"], 
                "image_reference": data["image_reference"],
                "timestamp": datetime.fromisoformat(data["timestamp"])
            }

            # 5. Publish the validated report
            await self.send_message(
                target_agent_id="diagnosis", # Target Diagnosis Agent
                message_type="defect.detected", 
                payload=defect_report, 
                trace_id=f"{trace_id}_DETECTED"
            )
        except (json.JSONDecodeError, KeyError) as e:
            print(f"Critical Error: Failed to parse MiMo output or missing keys: {e}")

# Helper function needed by the agent
def generate_production_params() -> dict:
    """Generates a mock set of current production line parameters."""
    import random, datetime
    return {
        "temperature_profile": {"reflow_peak": 235.0, "soak_zone": 180.0},
        "solder_paste_viscosity_mPaS": round(random.uniform(50, 150), 1),
        "placement_speed_mm/s": round(random.uniform(20, 60), 1),
        "pick_and_place_z_offset_microns": round(random.uniform(-5, 5), 1)
    }