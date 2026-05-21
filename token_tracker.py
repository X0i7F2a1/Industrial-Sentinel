# src/utils/token_tracker.py
"""
Utility class to track and manage token consumption across different system modules 
and agents, essential for the MiMo Orbit grant application.
"""

import asyncio
from typing import List, Dict
from datetime import datetime

class TokenTracker:
    """Tracks input and output token counts per operation."""

    def __init__(self):
        # Stores historical logs of token usage
        self.log_entries: List[Dict] = []

    async def log_usage(self, agent_id: str, operation: str, input_tokens: int, output_tokens: int) -> None:
        """Logs a single token consumption event."""
        entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "agent_id": agent_id,
            "operation": operation,
            "input_tokens": input_tokens,
            "output_tokens": output_tokens
        }
        self.log_entries.append(entry)

    def get_summary(self) -> Dict:
        """Generates a summary report of token usage."""
        total_input = sum(e['input_tokens'] for e in self.log_entries)
        total_output = sum(e['output_tokens'] for e in self.log_entries)
        return {
            "total_operations": len(self.log_entries),
            "total_input_tokens": total_input,
            "total_output_tokens": total_output,
            "average_cost": (total_input + total_output) / max(1, len(self.log_entries))
        }