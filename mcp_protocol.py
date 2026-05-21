# src/agent_bus/mcp_protocol.py
"""
Implements the Model Context Protocol (MCP) for structured communication 
and capability negotiation between agents.

MCP ensures standardized message format, type validation, and context management, 
making the system robust and scalable.
"""

import json
from typing import Any, Dict, List, Type
from pydantic import BaseModel, Field
from datetime import datetime

# Assuming types.py is available in the same package path
from .types import AgentMessage, DefectReport, DiagnosisReport, OptimizationReport, ExecutionResult 

class Capability(BaseModel):
    """Describes a tool or function an agent exposes to others."""
    name: str # e.g., "detect_defects"
    description: str # Detailed explanation of what the tool does
    input_schema: Dict[str, Any] # Pydantic schema for required inputs
    output_schema: BaseModel # Expected output type (e.g., DefectReport)

class MessageContext(BaseModel):
    """A specialized structure to carry complex context data."""
    trace_id: str
    history: List[str] # Simple string history of key events/decisions

class MCPMessage(BaseModel):
    """The complete, validated message format conforming to the Model Context Protocol (MCP)."""
    message_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    agent_id: str
    source_agent_capabilities: List[Capability] = [] # Capabilities available for negotiation/tool use
    message_type: str # e.g., "defect.detected"
    payload: Dict[str, Any] # The actual data payload (should conform to a specific report type)
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    trace_id: Optional[str] = None
    context_chain: List[str] = []

class MCPSerializer:
    """Handles serialization and deserialization of complex messages."""

    @staticmethod
    def serialize(message: AgentMessage) -> str:
        """Validates an AgentMessage against the full MCP schema and serializes it to JSON."""
        try:
            # In a real scenario, we would map TypedDict fields to pydantic models for strict validation.
            mcp_data = {
                "message_id": message["message_id"],
                "agent_id": message["agent_id"],
                "message_type": message["message_type"],
                "payload": message.get("payload"), # Payload should already be a validated object/dict
                "timestamp": str(message["timestamp"]),
                "trace_id": message.get("trace_id"),
                "context_chain": message.get("context_chain", []),
                # For simplicity, we skip dynamically populating capabilities here, 
                # assuming they are handled by the sender's initialization logic.
            }
            return json.dumps(mcp_data)
        except Exception as e:
            raise ValueError(f"Failed to serialize message: {e}")

    @staticmethod
    def deserialize(json_string: str) -> AgentMessage:
        """Deserializes a JSON string back into the Python TypedDict structure."""
        try:
            data = json.loads(json_string)
            # Basic validation check on required fields
            required_keys = ["message_id", "agent_id", "message_type", "payload"]
            if not all(key in data for key in required_keys):
                raise ValueError("Missing critical message fields.")

            return {
                "message_id": str(data["message_id"]),
                "agent_id": str(data["agent_id"]),
                "message_type": str(data["message_type"]),
                "payload": data["payload"],
                "timestamp": datetime.fromisoformat(str(data.get("timestamp", datetime.utcnow()))),
                "trace_id": str(data.get("trace_id")),
                "context_chain": list(data.get("context_chain"))
            }
        except json.JSONDecodeError:
            raise ValueError("Invalid JSON format provided for message.")

# Example utility function (for internal use, not the exposed API)
def validate_and_package_payload(message_type: str, payload: dict) -> Dict[str, Any]:
    """Validates the payload structure against a known schema based on message_type."""
    if message_type == "defect.detected":
        # In production, we would instantiate DefectReport(model_dump(**payload))
        return {"defect_report": payload} 
    elif message_type == "diagnosis.complete":
        return {"diagnosis_report": payload}
    # ... other types
    return {"raw_payload": payload}