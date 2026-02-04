"""
Parallel Scout System

Spawns multiple SCOUT operatives to research different angles simultaneously.
"""

import asyncio
from dataclasses import dataclass
from datetime import datetime
from typing import Any

from .base import (
    Agent,
    AgentContext,
    AgentResult,
    Classification,
    OperativeCode,
)


# Research angles for parallel scouts
RESEARCH_ANGLES = [
    {
        "id": "current_state",
        "name": "Current State",
        "prompt": "Focus on the current state of the art. What is the latest understanding, technology, or approach? What are the most recent developments?",
    },
    {
        "id": "historical",
        "name": "Historical Context",
        "prompt": "Focus on historical context. How did we get here? What are the key historical events, decisions, or developments that shaped the current situation?",
    },
    {
        "id": "debates",
        "name": "Key Debates",
        "prompt": "Focus on debates and controversies. What are the main points of disagreement? What are the competing perspectives? Who are the key voices on each side?",
    },
    {
        "id": "practical",
        "name": "Practical Applications",
        "prompt": "Focus on practical implementations and applications. How is this being used in practice? What are real-world examples? What works and what doesn't?",
    },
    {
        "id": "contrarian",
        "name": "Contrarian Views",
        "prompt": "Focus on contrarian and minority perspectives. What are the unconventional views? What criticisms exist? What might the mainstream be missing?",
    },
    {
        "id": "future",
        "name": "Future Outlook",
        "prompt": "Focus on future trends and projections. Where is this headed? What are experts predicting? What scenarios should we consider?",
    },
    {
        "id": "stakeholders",
        "name": "Stakeholder Analysis",
        "prompt": "Focus on key stakeholders and their interests. Who are the major players? What are their motivations? How do power dynamics affect the situation?",
    },
]


# Scout count by classification tier
SCOUT_COUNTS = {
    Classification.FLASH: 2,
    Classification.PRIORITY: 4,
    Classification.DEEP_COVER: 6,
}


@dataclass
class ScoutAssignment:
    """Assignment for a single scout."""

    scout_id: str
    angle: dict[str, str]
    context: AgentContext


class ParallelScoutAgent(Agent):
    """
    A SCOUT operative assigned to a specific research angle.

    Unlike the base ScoutAgent, this receives a specific angle to focus on.
    """

    operative = OperativeCode.SCOUT
    max_tokens = 8192
    temperature = 0.5

    def __init__(self, angle: dict[str, str]):
        """Initialize with a specific research angle."""
        super().__init__()
        self.angle = angle
        self.scout_id = angle["id"]

    def _build_user_message(self, context: AgentContext) -> str:
        scope_info = context.scope.get("raw_response", "No scope provided")

        return f"""Research Assignment:
Topic: {context.topic}
Classification: {context.classification.value}

Scope:
{scope_info}

YOUR SPECIFIC ANGLE: {self.angle['name']}
{self.angle['prompt']}

Conduct focused research on this specific angle. For each finding:
1. State the information clearly
2. Note the source type (academic, news, official, etc.)
3. Assess reliability
4. Flag any uncertainties

Remember: FABRICATION IS NOT TOLERATED. Only report what you can verify.

Provide your findings in a structured format."""

    async def execute(self, context: AgentContext) -> AgentResult:
        start = datetime.now()

        try:
            response = await self._call_claude([
                {"role": "user", "content": self._build_user_message(context)}
            ])

            duration = (datetime.now() - start).total_seconds()

            return AgentResult(
                success=True,
                operative=self.operative,
                output={
                    "scout_id": self.scout_id,
                    "angle": self.angle["name"],
                    "findings": response,
                },
                duration_seconds=duration,
            )
        except Exception as e:
            return AgentResult(
                success=False,
                operative=self.operative,
                output={"scout_id": self.scout_id, "angle": self.angle["name"]},
                errors=[str(e)],
            )


class ScoutCoordinator:
    """
    Coordinates parallel scout operations.

    Spawns multiple scouts, manages their execution, and aggregates results.
    """

    def __init__(self, classification: Classification):
        """Initialize coordinator with classification tier."""
        self.classification = classification
        self.scout_count = SCOUT_COUNTS.get(classification, 2)

    def get_angles(self) -> list[dict[str, str]]:
        """Get research angles for this classification tier."""
        # Select angles based on tier
        if self.classification == Classification.FLASH:
            # Quick: current state + one other
            return [RESEARCH_ANGLES[0], RESEARCH_ANGLES[3]]  # current + practical
        elif self.classification == Classification.PRIORITY:
            # Standard: 4 key angles
            return RESEARCH_ANGLES[:4]  # current, historical, debates, practical
        else:
            # Comprehensive: 6 angles
            return RESEARCH_ANGLES[:6]

    async def deploy_scouts(
        self,
        context: AgentContext,
        progress_callback: callable | None = None,
    ) -> list[AgentResult]:
        """
        Deploy scouts in parallel to research different angles.

        Args:
            context: Research context
            progress_callback: Optional callback for progress updates

        Returns:
            List of AgentResults from all scouts
        """
        angles = self.get_angles()

        # Create scout tasks
        scouts = [ParallelScoutAgent(angle) for angle in angles]
        tasks = [scout.execute(context) for scout in scouts]

        # Track progress
        completed = 0
        total = len(tasks)
        results: list[AgentResult] = []

        # Execute with progress tracking
        for coro in asyncio.as_completed(tasks):
            result = await coro
            results.append(result)
            completed += 1

            if progress_callback:
                # Calculate progress (scouts are 15-35% of total)
                base_progress = 15
                scout_progress = int((completed / total) * 20)  # 20% of total
                progress_callback(
                    "research",
                    f"SCOUT {completed}/{total}: {result.output.get('angle', 'Unknown')} complete",
                    base_progress + scout_progress,
                )

        return results

    def aggregate_findings(self, results: list[AgentResult]) -> list[dict[str, Any]]:
        """
        Aggregate findings from all scouts into a unified format.

        Args:
            results: List of AgentResults from scouts

        Returns:
            List of findings suitable for the context
        """
        aggregated = []

        for result in results:
            if result.success:
                aggregated.append({
                    "scout_id": result.output.get("scout_id"),
                    "angle": result.output.get("angle"),
                    "findings": result.output.get("findings", ""),
                    "timestamp": datetime.now().isoformat(),
                })
            else:
                # Include failed scouts with error note
                aggregated.append({
                    "scout_id": result.output.get("scout_id"),
                    "angle": result.output.get("angle"),
                    "findings": f"[SCOUT FAILED: {', '.join(result.errors)}]",
                    "timestamp": datetime.now().isoformat(),
                    "failed": True,
                })

        return aggregated
