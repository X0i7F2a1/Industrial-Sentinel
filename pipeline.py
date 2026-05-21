# src/pipeline.py
"""
The primary orchestrator script for running an end-to-end simulation of the 
Industrial Sentinel closed-loop quality inspection process.

This module initializes all agents, manages the Agent Bus lifecycle, and simulates 
the input data stream to demonstrate full functionality.
"""

import asyncio
import time
from typing import Dict, Any
# Assume necessary imports: MessageBus, TokenTracker, PerceptionAgent, DiagnosisAgent, DecisionAgent, ExecutionAgent
# from src.agent_bus.bus import MessageBus
# from src.utils.token_tracker import TokenTracker 
# from src.agents.perception_agent import PerceptionAgent
# from src.agents.diagnosis_agent import DiagnosisAgent
# from src.agents.decision_agent import DecisionAgent
# from src.agents.execution_agent import ExecutionAgent
# from src.utils.mock_data import generate_multiple_alerts

async def run_industrial_sentinel_pipeline(alert_count: int = 5, verbose: bool = False):
    """
    Runs the full closed-loop inspection process pipeline end-to-end.
    """
    print("="*60)
    print("🚀 STARTING INDUSTRIAL SENTINEL FULL PIPELINE SIMULATION")
    print(f"Processing {alert_count} mock AOI defect alerts.")
    start_time = time.time()

    # 1. Initialization (Simulated Setup)
    bus = MessageBus() # Use the actual bus instance
    token_tracker = TokenTracker()
    # Initialize all agents, passing in their required dependencies
    perception_agent = PerceptionAgent("perception", bus, None, token_tracker)
    diagnosis_agent = DiagnosisAgent("diagnosis", bus, None, token_tracker)
    decision_agent = DecisionAgent("decision", bus, None, token_tracker)
    execution_agent = ExecutionAgent("execution", bus, None, token_tracker)

    # 2. Agent Initialization Phase (Announcing Capabilities)
    await perception_agent.initialize()
    await diagnosis_agent.initialize()
    await decision_agent.initialize()
    await execution_agent.initialize()
    print("\n[SYSTEM] All agents initialized and capabilities announced.")

    # 3. Injection of Initial Data Stream (The Trigger)
    mock_alerts = generate_multiple_alerts(alert_count)
    initial_task_list = []
    
    for i, alert in enumerate(mock_alerts):
        trace_id = f"CYCLE_{i+1}_{int(time.time())}"
        # Publish the initial mock AOI alert to trigger Perception Agent
        alert_message = {
            "message_id": str(uuid.uuid4()), 
            "agent_id": "sensor", 
            "message_type": "aoi.defect_alert", 
            "payload": alert, 
            "timestamp": datetime.utcnow(), 
            "context_chain": [], 
            "trace_id": trace_id
        }
        initial_task_list.append(bus.publish(alert_message, trace_id))

    print("\n[SYSTEM] Injecting initial defect alerts into the bus...")
    # Run all starting tasks concurrently
    await asyncio.gather(*initial_task_list)


    # 4. Wait for the loop to complete (A complex system like this requires a wait/polling mechanism or event loop synchronization).
    # For simulation purposes, we wait for logs to settle and give time for async tasks to finish their retries/monitoring phase.
    print("\n[SYSTEM] Awaiting message propagation and monitoring completion...")
    await asyncio.sleep(3) # Give enough time for all asynchronous stages (including monitoring sleep)

    # 5. Final Report Generation
    end_time = time.time()
    total_tokens = token_tracker.get_summary()

    print("\n" + "="*60)
    print("✅ PIPELINE EXECUTION COMPLETE")
    print(f"Total Cycle Time: {end_time - start_time:.2f} seconds.")
    print("-" * 30)
    print("📊 FINAL RESOURCE UTILIZATION SUMMARY:")
    print(f"  - Total Messages Processed (Approx): {len(bus.token_log)}")
    print(f"  - Total MiMo API Calls Tracked: {total_tokens['total_operations']}")
    print(f"  - Cumulative Input Tokens: {total_tokens['total_input_tokens']:,}")
    print(f"  - Cumulative Output Tokens: {total_tokens['total_output_tokens']:,}")

if __name__ == "__main__":
    # This block is for local testing/debugging of the orchestrator
    try:
        asyncio.run(run_industrial_sentinel_pipeline())
    except KeyboardInterrupt:
        print("\nSimulation manually interrupted.")