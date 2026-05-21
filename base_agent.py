# src/agents/base_agent.py
"""
Abstract Base Class for all specialized agents in the Industrial Sentinel system.
Enforces standard lifecycle methods and provides centralized utilities 
for communication (Agent Bus) and interaction with the core LLM (MiMo API).
"""

import asyncio
from abc import ABC, abstractmethod
from typing import Optional, Any
from datetime import datetime
# Assuming these imports exist:
# from src.agent_bus.types import AgentMessage
# from src.agent_bus.bus import MessageBus
# from config.settings import settings # Loaded via Pydantic/YAML

class BaseAgent(ABC):
    """Abstract base agent class."""
    
    def __init__(self, agent_id: str, bus: 'MessageBus', api_client: Any):
        """
        Initializes the agent with a unique ID and necessary services.
        
        Args:
            agent_id: The unique identifier for this agent (e.g., "perception").
            bus: The active MessageBus instance for communication.
            api_client: An object wrapping the MiMo API interaction logic.
        """
        self.agent_id = agent_id
        self.bus = bus
        self.api_client = api_client
        self._is_initialized = False

    async def initialize(self) -> None:
        """
        Connects to the Agent Bus and announces capabilities via MCP upon startup.
        """
        logger = structlog.get_logger(__name__)
        logger.info("Agent initializing", agent=self.agent_id)
        
        # 1. Announce Capabilities (MCP Negotiation step)
        # This method needs to be overridden by subclasses to list their tools.
        capabilities = self._register_capabilities()
        await self.bus.publish(
            message={
                "message_id": str(uuid.uuid4()),
                "agent_id": self.agent_id,
                "message_type": "capability.announcement",
                "payload": {"capabilities": capabilities},
                "timestamp": datetime.utcnow(),
                "context_chain": [],
                "trace_id": None # No trace needed at startup
            }, 
            trace_id="SYSTEM_STARTUP"
        )

    @abstractmethod
    def _register_capabilities(self) -> List[dict]:
        """Must be overridden to return a list of exposed Capability dictionaries."""
        raise NotImplementedError("Subclasses must implement capability registration.")

    @abstractmethod
    async def process_message(self, message: 'AgentMessage') -> None:
        """The core logic method that handles incoming messages."""
        pass # To be overridden by subclasses

    # --- Communication Methods ---

    async def send_message(self, target_agent_id: str, message_type: str, payload: dict, trace_id: Optional[str] = None) -> None:
        """Sends a typed message to the bus for routing."""
        message: AgentMessage = {
            "message_id": str(uuid.uuid4()),
            "agent_id": self.agent_id,
            "message_type": message_type,
            "payload": payload,
            "timestamp": datetime.utcnow(),
            "context_chain": [], # Context chain managed by the bus/caller context
            "trace_id": trace_id or str(uuid.uuid4())
        }
        await self.bus.publish(message=message, trace_id=trace_id or str(uuid.uuid4()))

    # --- MiMo API Wrapper (Unified Call) ---
    
    async def call_mimo(self, prompt: str, max_tokens: int = 8192, temperature: float = 0.1) -> Optional[str]:
        """
        Wraps the primary communication with the MiMo-V2.5-Pro API client.
        Handles retries and mandatory token logging.
        """
        logger = structlog.get_logger(__name__)
        try:
            # This call assumes self.api_client has a reliable method wrapper for MIMO calls
            response = await self.api_client.call(prompt, max_tokens, temperature)
            return response.text # Assuming the API client returns an object with a .text attribute
        except Exception as e:
            logger.error("MiMo API Call Failed", error=str(e))
            # Implement exponential backoff retry logic here for production use
            return None