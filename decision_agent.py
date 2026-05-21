# src/agents/decision_agent.py
"""
The Decision Agent processes root cause diagnoses and historical quality trends to 
determine optimal corrective process parameters, completing the intelligence loop.
Subscribes to 'diagnosis.complete' and publishes optimization recommendations.
"""

import asyncio
from typing import Optional, Dict, Any, List
# Assuming necessary imports: BaseAgent, MessageBus, TokenTracker, etc.
# from .base_agent import BaseAgent
# from ..utils.token_tracker import TokenTracker 

class DecisionAgent(BaseAgent):
    def __init__(self, agent_id: str, bus: 'MessageBus', api_client: Any', token_tracker: 'TokenTracker'):
        super().__init__(agent_id, bus, api_client)
        self.token_tracker = token_tracker
        print("Decision Agent initialized. Subscribed to Diagnosis Reports.")

    def _register_capabilities(self) -> list[dict]:
        """Announces the ability to assess risk and recommend changes."""
        return [
            {
                "name": "assess_risk",
                "description": "Analyzes diagnosis reports, historical trends, and process controls (SPC) to recommend precise parameter adjustments.",
                "input_schema": {"diagnosis_report": dict, "process_metrics": dict}, 
                "output_schema": OptimizationReport 
            }
        ]

    async def process_message(self, message: 'AgentMessage') -> None:
        """Handles incoming diagnosis reports."""
        if message["message_type"] == "diagnosis.complete":
            await self._optimize_parameters(payload=message["payload"], trace_id=message['trace_id'])

    async def _simulate_data_loading(self) -> tuple[dict, dict]:
        """Simulates loading time-series data from InfluxDB and historical trends."""
        print("Loading SPC and historical trend data...")
        await asyncio.sleep(0.1)
        # Mock Time-Series Data (InfluxDB compatible structure)
        process_metrics = {
            "time_window": "last 24 hours",
            "cpk_trend": "Declining (Target: >1.33)",
            "defect_rate_trend": {"misalignment": "Increasing by 15%", "short": "Stable"},
            "control_limits": {
                "solder_temp": {"UCL": 240.0, "LCL": 220.0}, # Example: Temperature control limits
                "viscosity": {"UCL": 200.0, "LCL": 50.0}
            }
        }
        # Mock historical parameters (e.g., last known optimal set points)
        historical_params = {
            "solder_temp_setpoint": 235.0,
            "paste_viscosity_setpoint": 100.0,
            "conveyor_speed_setpoint": 45.0
        }
        return process_metrics, historical_params


    async def _optimize_parameters(self, payload: dict, trace_id: str) -> None:
        """Performs the optimization calculation and decision making."""
        print("--- Starting parameter optimization pipeline ---")

        # 1. Data Loading (Simulation)
        process_metrics, historical_params = await self._simulate_data_loading()

        # 2. Crafting the Optimization Prompt for MiMo CoT
        system_prompt = "You are a senior SMT process engineer specializing in statistical process control. Based on root cause diagnosis and process trends, recommend precise parameter adjustments."
        user_context = f"""
            Diagnosis Report: {payload}
            Process Trends (Last 24h): CPK={process_metrics['cpk_trend']}, Defect Rate=...
            SPC Control Limits: Temperature UCL/LCL ({process_metrics['control_limits']['solder_temp']['UCL']}/{process_metrics['control_limits']['solder_temp']['LCL']}).
        """
        user_prompt = (
            f"{system_prompt}\n\n"
            f"Process Parameters: {historical_params}\n"
            f"Current State/Diagnosis Context:\n{user_context}\n\n"
            f"Task: Recommend specific parameter adjustments. Output MUST be structured JSON matching OptimizationReport."
        )

        # 3. Call MiMo API (Simulated)
        print("Calling MiMo CoT for optimization recommendation...")
        await asyncio.sleep(0.15) # Simulate work

        # Simulated successful JSON output
        mock_json_output = f"""{{
            "report_id": "{str(uuid.uuid4())}", 
            "parameter_adjustments": [
                {{"param_name": "solder_temperature", "current_value": {historical_params['solder_temp_setpoint']}, "suggested_value": 237.0, "rationale": "Required to counter the root cause of misalignment identified by Diagnosis Agent.", "expected_impact": "High", "risk_assessment": "Medium"}},
                {{"param_name": "viscosity_target", "current_value": {historical_params['paste_viscosity_setpoint']}, "suggested_value": 95.0, "rationale": "Suggested to reduce excessive solder bridging.", "expected_impact": "Medium", "risk_assessment": "Low"}}
            ],
            "spc_analysis": "Adjustments are required due to declining CPK and increasing misalignment defects.",
            "risk_assessment": 0.7,
            "timestamp": "{datetime.utcnow().isoformat()}"
        }}"""

        try:
            import json
            data = json.loads(mock_json_output)
            
            # 4. Create OptimizationReport structure
            optimization_report = {
                "report_id": data["report_id"], 
                "parameter_adjustments": [
                    {k: v for k, v in item.items() if k not in ['expected_impact', 'risk_assessment']} # Clean up complex fields
                    for item in data["parameter_adjustments"]
                ],
                "spc_analysis": data["spc_analysis"],
                "risk_assessment": data["risk_assessment"],
                "timestamp": datetime.fromisoformat(data["timestamp"])
            }

            # 5. Publish the recommended action
            await self.send_message(
                target_agent_id="execution", # Target Execution Agent
                message_type="action.recommended", 
                payload=optimization_report, 
                trace_id=f"{trace_id}_OPTIMIZE"
            )

        except (json.JSONDecodeError, KeyError) as e:
            print(f"Critical Error in Optimization stage: {e}")