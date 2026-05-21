# Industrial Sentinel - Multi-Agent Quality Closed-Loop System for Discrete Manufacturing
Licensed under MIT License.

## Overview
Industrial Sentinel is a production-grade multi-agent AI system designed to automate and enhance quality inspection processes on SMT PCB assembly lines. By leveraging the advanced capabilities of Xiaomi MiMo-V2.5-Pro, our system forms a closed-loop cycle: Perception $\rightarrow$ Diagnosis $\rightarrow$ Decision $\rightarrow$ Execution.

The architecture utilizes an Agent Bus built on the Model Context Protocol (MCP) standard, allowing specialized AI agents to communicate reliably, trace operations end-to-end, and collaboratively solve complex quality control problems with minimal human intervention.

## Architecture Diagram
```ascii
+-----------------+      (AOI Alert / Raw Data Feed)      +----------------+
|  [Sensor Input] | <-----> 1. Perception Agent (Defect Detection)  |   MiMo Engine   |
+--------+--------+                                         | (Multi-Modal Inference) |
         ^                                                     v                ^
         | (DefectReport)                                    | (Structured Output) |
    (Data Stream)                                          / / \             |
      |                                                 / /   \           |
[DefectBus] <-----> 2. Diagnosis Agent (Root Cause Analysis) ----> | [Agent Bus Core] | <-----> 4. Execution Agent (Action Layer)
      | (DiagnosisReport)                                | (MCP Router, PubSub)|
      v                                                 +--------+---------+
   [DefectBus/Topics] <-------> 3. Decision Agent (Control Logic) <--

*Agent Bus:* Manages all communication using MCP and ensures message tracing via `trace_id`.
*MiMo Engine:* Provides the core intelligence, running complex tasks like reasoning, tool invocation, and report generation.
```

## Module C & D: Process Optimization & Execution (The Closed Loop Completion)
This phase takes the root cause analysis from Diagnosis and determines physical actions.
1.  **Decision Agent:** Subscribes to `diagnosis.complete`. It performs a Statistical Process Control (SPC) analysis using simulated historical data (InfluxDB/Neo4j). It then uses MiMo's CoT reasoning to recommend precise, actionable process parameter adjustments (`OptimizationReport`), which are published via the bus.
2.  **Execution Agent:** Subscribes to `action.recommended`. It first performs safety and feasibility checks against predefined system constraints. If safe, it simulates pushing commands to external systems (MES/PLC), executes the change, and finally monitors quality metrics post-adjustment (`quality.monitoring.result`), thus closing the entire closed loop back toward the Perception phase for validation.

## Quickstart Guide
1. **Prerequisites**: Ensure Docker and Docker Compose are installed.
2. **Setup**: Clone the repository and install dependencies:
   ```bash
   pip install -r requirements.txt
   # Or via docker-compose:
   docker-compose up --build
   ```
3. **Run**: Start the system agents using the main entry point script (e.g., `python src/pipeline.py` for end-to-end test).
| Decision Agent | Optimization Strategy | 8,000 - 12,000 | 2,000 | ~10,000 - 14,000 | 10-20 | Medium |
| Execution Agent | Adjustment/Monitor | 500 - 2,000 | 500 | ~1,000 - 2,500 | 5-10 | Low to Medium |

*Note: The overall token budget must account for the cumulative usage across all active agents in a single run cycle.*
... (Rest remains the same)
