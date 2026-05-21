# src/agent_bus/types.py
"""
Defines all common data structures (TypedDicts) used across the multi-agent system, 
ensuring type safety and clear message contracts via Python's typing module and pydantic.

All reports should use standard fields for traceability:
- report_id: Unique identifier for the report.
- source_agent_id: ID of the agent that generated the report.
- timestamp: ISO format time of generation.
"""

from typing import TypedDict, List, Optional, Literal
from pydantic import BaseModel, Field
from datetime import datetime
import uuid

# --- Core Message Structures (TypedDict) ---

class AgentMessage(TypedDict):
    """The core message structure passed through the bus."""
    message_id: str
    agent_id: str
    message_type: str # e.g., "defect.detected", "action.recommended"
    payload: dict      # Structured data payload (e.g., DefectReport instance)
    timestamp: datetime
    trace_id: Optional[str] # For end-to-end tracing
    context_chain: List[str]  # History of context/decisions leading to this message

class AgentMessageSource(TypedDict):
    """Used for initial message routing (e.g., from a sensor feed)."""
    source_type: Literal["sensor", "manual"]
    data: dict

# --- Report Structures (Pydantic Models for strict validation) ---

class DefectReport(BaseModel):
    """A detailed report of a physical defect found during inspection."""
    defect_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    defect_type: Literal["scratch", "misalignment", "missing_component", "solder_ball_issue"]
    severity: int = Field(description="Severity score (0-1, 1 being highest).")
    location: dict = Field(description={"x": float, "y": float, "w": float, "h": float})
    confidence: float = Field(ge=0.0, le=1.0) # Confidence of detection model
    image_reference: Optional[str] = None # Path or URI to the defect image
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class RootCause(BaseModel):
    """Details a potential cause for a defect."""
    cause: str
    probability: float = Field(ge=0.0, le=1.0) # Probability of this cause being correct
    evidence: Optional[str] = None # Supporting evidence/measurement

class DiagnosisReport(BaseModel):
    """The diagnosis provided by the Diagnosis Agent."""
    diagnosis_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    defect_reference: str # References DefectReport defect_id
    root_causes: List[RootCause]
    suggested_actions: str # High-level recommendations (e.g., "Calibrate feeder X")
    confidence_score: float = Field(ge=0.0, le=1.0) # Confidence in the diagnosis
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class ParameterAdjustment(BaseModel):
    """A single suggested physical process adjustment."""
    param_name: str # e.g., "solder_temperature", "vacuum_pressure"
    current_value: float
    suggested_value: float
    rationale: str # Why this change is needed

class OptimizationReport(BaseModel):
    """A report detailing suggested process optimization changes."""
    report_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    parameter_adjustments: List[ParameterAdjustment]
    spc_analysis: Optional[str] # Statistical Process Control analysis summary (e.g., "Process is in control")
    risk_assessment: float = Field(ge=0.0, le=1.0) # Overall risk associated with the suggested changes
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class ExecutionResult(BaseModel):
    """The final outcome after an action has been applied."""
    result_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    optimization_reference: Optional[str] # Links back to OptimizationReport ID
    applied_changes: List[ParameterAdjustment]
    verification_status: Literal["SUCCESS", "FAILURE", "INSUFFICIENT_DATA"]
    quality_metrics_post: dict = Field(description={"ohm": float, "defects_per_area": float})
    timestamp: datetime = Field(default_factory=datetime.utcnow)

# --- Type Aliases for Clarity ---
DefectReportDict = dict[str, object] # For flexibility in payload
DiagnosisReportDict = dict[str, object]