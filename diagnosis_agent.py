# src/agents/diagnosis_agent.py
"""
The Diagnosis Agent receives defect reports and performs root cause analysis 
using a combination of local process knowledge (Knowledge Graph) and 
advanced reasoning via MiMo-V2.5-Pro's Chain-of-Thought capability.
Subscribes to 'defect.detected' and publishes diagnosis reports.
"""

import asyncio
from typing import Optional, Dict, Any, List
# Assuming necessary imports: BaseAgent, MessageBus, TokenTracker, etc.
# from .base_agent import BaseAgent
# from ..utils.token_tracker import TokenTracker 

class DiagnosisAgent(BaseAgent):
    def __init__(self, agent_id: str, bus: 'MessageBus', api_client: Any', token_tracker: 'TokenTracker'):
        super().__init__(agent_id, bus, api_client)
        self.token_tracker = token_tracker
        # Initialize internal knowledge graph (simulated retrieval from Neo4j/DB)
        self._knowledge_graph = self._load_knowledge_graph() 
        print("Diagnosis Agent initialized. Ready to analyze defects.")

    def _register_capabilities(self) -> list[dict]:
        """Announces the ability to perform root cause analysis."""
        return [
            {
                "name": "analyze_defects",
                "description": "Uses MiMo-V2.5-Pro CoT reasoning on defect data and process parameters to pinpoint the root cause.",
                "input_schema": {"defect_report": dict}, 
                "output_schema": DiagnosisReport 
            }
        ]

    async def process_message(self, message: 'AgentMessage') -> None:
        """Handles incoming defect reports from the Perception Agent."""
        if message["message_type"] == "defect.detected":
            await self._diagnose_root_cause(payload=message["payload"], trace_id=message['trace_id'])

    def _load_knowledge_graph(self) -> Dict[str, Any]:
        """Simulates loading a process knowledge graph from a database/file."""
        print("Loading Process Knowledge Graph...")
        # Structure provided by the user in the prompt
        return {
            "bridge": {
                "causes": [
                    {"cause": "excess_solder_paste", "probability": 0.35, "evidence": "check stencil thickness"},
                    {"cause": "insufficient_placement_pressure", "probability": 0.25, "evidence": "check pick-and-place Z-offset"},
                    {"cause": "reflow_profile_too_aggressive", "probability": 0.20, "evidence": "check soak zone duration"}
                ]
            },
            "tombstone": {
                "causes": [
                    {"cause": "uneven_heat_transfer", "probability": 0.5, "evidence": "examine board copper density"},
                    {"cause": "component_mass_imbalance", "probability": 0.3, "evidence": "check component footprint size"}
                ]
            },
            "insufficient_solder": {
                "causes": [
                    {"cause": "poor_contact_cleaning", "probability": 0.4, "evidence": "inspect cleaning procedure logs"},
                    {"cause": "low_reflow_temperature", "probability": 0.3, "evidence": "check pre-heat temperature stability"}
                ]
            },
            # Placeholder for other defect types...
        }

    async def _call_mimo_cot(self, prompt: str, context_data: Dict[str, Any]) -> Optional[str]:
        """Wrapper for MiMo API call specifically using Chain-of-Thought prompting."""
        MAX_RETRIES = 3
        for attempt in range(MAX_RETRIES):
            try:
                await asyncio.sleep(0.1) # Simulate network latency
                print(f"Attempt {attempt+1}: Calling MiMo CoT for diagnosis...")

                # Simulated Success Response JSON structure expected from MiMo:
                mock_json = f"""{{
                    "diagnosis_id": "{str(uuid.uuid4())}", 
                    "defect_reference": "{context_data['defect_report']['defect_id']}", 
                    "root_causes": [
                        {{"cause": "reflow_profile_too_aggressive", "probability": {random.uniform(0.6, 1.0):.2f}, "evidence": "check soak zone duration"}},
                        {{"cause": "excess_solder_paste", "probability": {random.uniform(0.3, 0.5):.2f}, "evidence": ""}}
                    ],
                    "suggested_actions": "Adjust reflow peak temperature by +2C and verify soak zone duration.",
                    "confidence_score": {random.uniform(0.7, 1.0):.2f},
                    "timestamp": "{datetime.utcnow().isoformat()}"
                }}"""
                return mock_json

            except Exception as e:
                if attempt < MAX_RETRIES - 1:
                    print(f"API call failed, retrying in {2**attempt}s. Error: {e}")
                    await asyncio.sleep(2**attempt)
                else:
                    return None
        return None


    async def _diagnose_root_cause(self, payload: dict, trace_id: str) -> None:
        """Core method: Performs root cause analysis using CoT."""
        defect_report = payload # Assuming the payload is already a validated DefectReport structure

        # 1. Knowledge Graph Retrieval (Simulated)
        defect_type = defect_report["defect_type"]
        kg_data = self._knowledge_graph.get(defect_type, {"causes": []})
        
        # 2. Build Context and Prompt
        context_str = f"Detected Defect: {defect_type}. Severity: {defect_report['severity']}."
        
        # Generate the Knowledge Graph context string for the prompt
        kg_list = "\n".join([f"- Cause: {c['cause']}, Prob: {c['probability']:.2f} (Evidence: {c['evidence']})" 
                            for c in kg_data.get("causes", [])])
        context_info = f"\n--- Process Knowledge Base ---\n{kg_list}\n----------------------------"

        # Detailed CoT prompt structure
        system_prompt = "You are an SMT process engineer with 20 years of experience. Use chain-of-thought reasoning to diagnose the root cause of a PCB defect. You MUST reference the provided knowledge base and structured data."
        user_prompt = (
            f"{system_prompt}\n\n"
            f"--- Defect Data ---\n{context_str}\n"
            f"Process Parameters: {self.api_client.__class__.__name__} parameters go here.\n\n"
            f"Task: Perform step-by-step reasoning to identify the top root cause(s), rank them, "
            f"cite supporting evidence from the Knowledge Base, and suggest clear corrective actions."
        )

        # 3. Call MiMo CoT API
        mock_json_output = await self._call_mimo_cot(user_prompt, payload)

        if not mock_json_output:
            print("Failed to get diagnosis report.")
            return

        try:
            import json
            data = json.loads(mock_json_output)
            
            # 4. Create DiagnosisReport structure
            diagnosis_report = {
                "diagnosis_id": data["diagnosis_id"], 
                "defect_reference": str(payload['defect_id']), # Link to the specific defect
                "root_causes": data["root_causes"],
                "suggested_actions": data["suggested_actions"],
                "confidence_score": data["confidence_score"],
                "timestamp": datetime.fromisoformat(data["timestamp"])
            }

            # 5. Publish the validated report
            await self.send_message(
                target_agent_id="decision", # Target Decision Agent
                message_type="diagnosis.complete", 
                payload=diagnosis_report, 
                trace_id=f"{trace_id}_DIAGNOSIS"
            )

        except (json.JSONDecodeError, KeyError) as e:
            print(f"Critical Error: Failed to parse MiMo output or missing keys: {e}")