# src/agents/execution_agent.py
"""
The Execution Agent closes the loop by validating and applying process adjustments 
to external systems (MES/PLC), monitoring quality, and reporting results.
Subscribes to 'action.recommended' and publishes final status reports.
"""

import asyncio
from typing import Optional, Dict, Any, List
# Assuming necessary imports: BaseAgent, MessageBus, TokenTracker, etc.
# from .base_agent import BaseAgent
# from ..utils.token_tracker import TokenTracker 

class ExecutionAgent(BaseAgent):
    def __init__(self, agent_id: str, bus: 'MessageBus', api_client: Any', token_tracker: 'TokenTracker'):
        super().__init__(agent_id, bus, api_client)
        self.token_tracker = token_tracker
        print("Execution Agent initialized. Subscribed to Optimization Recommendations.")

    def _register_capabilities(self) -> list[dict]:
        """Announces the ability to execute physical process changes."""
        return [
            {
                "name": "apply_adjustment",
                "description": "Commits verified parameter changes to external MES/PLC systems.",
                "input_schema": {"param_name": str, "value": float}, 
                "output_schema": ExecutionResult 
            }
        ]

    async def process_message(self, message: 'AgentMessage') -> None:
        """Handles recommended actions and initiates the closed loop."""
        if message["message_type"] == "action.recommended":
            await self._run_execution(payload=message["payload"], trace_id=message['trace_id'])

    async def _validate_adjustments(self, report: dict) -> bool:
        """Performs safety and feasibility checks before execution."""
        print("Running Safety and Feasibility Checks...")
        await asyncio.sleep(0.1) 
        
        validated = []
        for adj in report.get('parameter_adjustments', []):
            param = adj['param_name']
            suggested = adj['suggested_value']

            # Safety Check: Temperature limits (±15°C from baseline setpoint)
            if param == "solder_temperature":
                baseline = 235.0 # Assuming a global known baseline for this process type
                if abs(suggested - baseline) > 15.0:
                    print(f"🚨 WARNING: {param} adjustment ({suggested}) exceeds safety margin.")
                    return False

            # Feasibility Check: Hard stop (e.g., speed cannot be negative)
            if param == "conveyor_speed" and suggested < 0:
                 print("🚨 ERROR: Suggested speed is physically impossible (Negative).")
                 return False
            
            validated.append(adj)

        # Conflict check logic (omitted for brevity, but would go here)
        print("Validation passed: All adjustments are within safety parameters.")
        return True


    async def _push_to_mes(self, validated_adjustments: list[dict], trace_id: str) -> 'ExecutionResult':
        """Simulates calling the Manufacturing Execution System (MES) API."""
        print("Attempting connection and push to MES/PLC...")
        await asyncio.sleep(0.2) 

        # Simulate successful API interaction
        return {
            "result_id": str(uuid.uuid4()), 
            "optimization_reference": None, # Should link back to the source OptimizationReport ID
            "applied_changes": validated_adjustments,
            "verification_status": "SUCCESS",
            "quality_metrics_post": {"ohm": 1.0 + random.uniform(-0.05, 0.05), "defects_per_area": 0.01 * random.uniform(0.8, 1.2)}, # Slight variation simulating real-world results
            "timestamp": datetime.utcnow()
        }


    async def _monitor_post_adjustment(self, result: 'ExecutionResult', trace_id: str) -> None:
        """Simulates monitoring the quality metrics for a set duration."""
        print("Starting 1-hour post-adjustment quality monitoring...")
        await asyncio.sleep(0.2) # Simulate background process

        # Simulated outcome: Assume performance improvement based on successful adjustment
        improved_quality = {
            "ohm": result["quality_metrics_post"]["ohm"] * 1.05, # 5% expected improvement
            "defects_per_area": result["quality_metrics_post"]["defects_per_area"] * 0.95
        }

        final_report = {
            "result_id": str(uuid.uuid4()),
            "optimization_reference": None,
            "applied_changes": [{"param_name": "monitoring", "current_value": "N/A", "suggested_value": "N/A", "rationale": "Monitoring Complete"}],
            "verification_status": "SUCCESS - LOOP CLOSED",
            "quality_metrics_post": improved_quality, # Report the final measured metrics
            "timestamp": datetime.utcnow()
        }

        # Publish closure message back to bus (Completes the loop)
        await self.send_message(
            target_agent_id="system", # Broadcast completion status
            message_type="quality.monitoring.result", 
            payload=final_report, 
            trace_id=f"{trace_id}_CLOSED"
        )

    async def _run_execution(self, payload: dict, trace_id: str) -> None:
        """Orchestrates validation, execution, and monitoring."""
        if not await self._validate_adjustments(payload):
            print("Execution halted due to failed safety checks. Requesting human intervention.")
            return

        # 1. Execute the changes (MES push)
        execution_result = await self._push_to_mes(payload['parameter_adjustments'], trace_id)

        # 2. Close the loop by monitoring
        await self._monitor_post_adjustment(execution_result, trace_id)