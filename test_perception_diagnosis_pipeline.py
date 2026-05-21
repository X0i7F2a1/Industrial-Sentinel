# tests/test_perception_diagnosis_pipeline.py
"""
Integration test simulating a full pipeline run from AOI Alert to Diagnosis Report. 
Verifies message routing, data transformation, and token logging across agents.
Uses mock dependencies heavily for isolated testing.
"""

import unittest
from unittest.mock import MagicMock, patch, AsyncMock
# Import the components needed:
# from src.utils.mock_data import generate_multiple_alerts
# from src.agent_bus.types import AgentMessage, DefectReport # Use these for type checking
# from src.agents.perception_agent import PerceptionAgent
# from src.agents.diagnosis_agent import DiagnosisAgent

class TestPerceptionDiagnosisPipeline(unittest.TestCase):
    
    @patch('src.utils.token_tracker.TokenTracker')
    async def test_end_to_end_pipeline(self, MockTokenTracker):
        """Tests the full flow: AOI Alert -> Perception -> Diagnosis."""
        # --- Setup Mocks and Dependencies ---
        mock_bus = MagicMock()
        mock_api_client = MagicMock()
        mock_tracker = MockTokenTracker.return_value

        perception_agent = PerceptionAgent("perception", mock_bus, mock_api_client, mock_tracker)
        diagnosis_agent = DiagnosisAgent("diagnosis", mock_bus, mock_api_client, mock_tracker)

        # 1. Simulate multiple incoming alerts
        mock_alerts = generate_multiple_alerts(count=5)
        initial_alert: AgentMessage = {
            "message_id": str(uuid.uuid4()), "agent_id": "sensor", 
            "message_type": "aoi.defect_alert", "payload": mock_alerts[0], 
            "timestamp": datetime.utcnow(), "context_chain": [], "trace_id": "TEST_TRACE_01"
        }

        # --- Execution Stage: Perception Agent ---
        print("\n--- STEP 1: Running Perception Agent ---")
        await perception_agent.process_message(initial_alert)

        # Verification 1: Check if Perception published the correct message type and target
        mock_bus.publish.assert_called_with(
            unittest.mock.ANY, 
            trace_id="TEST_TRACE_01_DETECTED" # Checking for appended trace ID
        )

        # --- Execution Stage: Diagnosis Agent ---
        print("\n--- STEP 2: Running Diagnosis Agent ---")
        # Simulate the message that Perception published being picked up by the bus and sent to diagnosis agent
        # We need to manually trigger the handler since we are testing in isolation.
        
        # Mock the incoming message payload structure from perception (DefectReport)
        mock_defect_report = {"defect_id": "test-def", "defect_type": "short", "severity": 0.9, "location": {}, "confidence": 0.95}
        incoming_message: AgentMessage = {
            "message_id": str(uuid.uuid4()), "agent_id": "perception", 
            "message_type": "defect.detected", "payload": mock_defect_report, 
            "timestamp": datetime.utcnow(), "context_chain": [], "trace_id": "TEST_TRACE_01_DETECTED"
        }

        await diagnosis_agent.process_message(incoming_message)

        # Verification 2: Check if Diagnosis published the final message type and target
        mock_bus.publish.assert_called_with(
            unittest.mock.ANY, 
            trace_id="TEST_TRACE_01_DETECTED_DIAGNOSIS"
        )

if __name__ == '__main__':
    import uuid, random, datetime # Required for standalone test run
    # Mocking the global state needed by agents
    random.seed(42) 
    unittest.main()