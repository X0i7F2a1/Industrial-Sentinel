# src/agent_bus/bus.py
"""
The core Agent Bus implementation using an asynchronous Publish/Subscribe pattern.

It handles message routing, ensures all messages conform to the MCP standard, 
manages end-to-end tracing, and integrates token tracking hooks.
"""

import asyncio
from typing import Callable, Dict, List, Awaitable
from collections import defaultdict
from datetime import datetime
import logging
import structlog

# Import types and protocol logic
from .types import AgentMessage, DefectReportDict # Need to ensure these are available
from .mcp_protocol import MCPSerializer 

# Setup structured logging for tracing
logger = structlog.get_logger(__name__)

class MessageBus:
    """
    The central message bus service handling asynchronous Pub/Sub messaging.
    """
    def __init__(self):
        # Mapping of message types to a list of subscribed handlers (agent methods)
        self._subscribers: Dict[str, List[Callable[[AgentMessage], Awaitable[None]]]] = defaultdict(list)
        # Simple token log store for demonstration
        self.token_log: List[dict] = []

    async def subscribe(self, message_type: str, handler: Callable[[AgentMessage], Awaitable[None]]):
        """Registers an agent's method to listen for a specific message type."""
        self._subscribers[message_type].append(handler)
        logger.info("Subscription registered", message_type=message_type)

    async def publish(self, message: AgentMessage, trace_id: str):
        """
        Publishes a typed message to all interested subscribers asynchronously.
        Handles serialization and triggers token tracking hooks.
        """
        logger.info("Publishing message", 
                    message_type=message["message_type"], 
                    source_agent=message["agent_id"],
                    trace_id=trace_id)

        # 1. Serialize the message using MCP protocol for transport/logging
        try:
            serialized_message = MCPSerializer.serialize(message)
            logger.debug("Serialized Message", data=serialized_message[:200])
        except ValueError as e:
            logger.error("Message serialization failed", error=str(e))
            return

        # 2. Trigger Token Tracking Hook (Placeholder for real API call logging)
        await self._log_token_consumption(source_agent=message["agent_id"], op="publish", input_tokens=50, output_tokens=100)


        # 3. Dispatch message to all subscribers concurrently
        tasks = []
        for handler in self._subscribers.get(message["message_type"], []):
            # Create a copy of the message for each task to avoid race conditions
            awaitables = [handler(message) for handler in self._subscribers[message["message_type"]]]
            tasks.append(asyncio.create_task(handler(message)))

        if tasks:
             await asyncio.gather(*tasks, return_exceptions=True)
        else:
            logger.warning("No subscribers found for this message type.", 
                            message_type=message["message_type"])


    async def _log_token_consumption(self, source_agent: str, op: str, input_tokens: int, output_tokens: int):
        """Logs token usage to a structured log sink."""
        entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "agent_id": source_agent,
            "operation": op,
            "input_tokens": input_tokens,
            "output_tokens": output_tokens
        }
        self.token_log.append(entry)
        logger.info("Token Usage Logged", **entry)

    async def get_logs(self):
        """Returns the accumulated token usage log for analysis."""
        return self.token_log