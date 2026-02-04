"""
Research Cell Agent System

Autonomous operatives for intelligence gathering and synthesis.
"""

from .base import Agent, AgentContext, AgentResult
from .orchestrator import Orchestrator, get_orchestrator
from .parallel_scouts import ScoutCoordinator, ParallelScoutAgent

__all__ = [
    "Agent",
    "AgentContext",
    "AgentResult",
    "Orchestrator",
    "get_orchestrator",
    "ScoutCoordinator",
    "ParallelScoutAgent",
]
