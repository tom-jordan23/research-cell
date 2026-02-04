"""
HANDLER - Research Cell Orchestrator

Coordinates the sequential execution of all operatives to produce research briefs.
"""

import asyncio
import json
import uuid
from dataclasses import asdict, dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any, Callable

from config import settings

from .base import (
    AgentContext,
    AgentResult,
    AnalystAgent,
    ArchivistAgent,
    Classification,
    IntakeAgent,
    OperativeCode,
    RedactorAgent,
    ScoutAgent,
    SentinelAgent,
    VerifierAgent,
)
from .parallel_scouts import ScoutCoordinator


@dataclass
class ResearchJob:
    """Represents a research job in progress or completed."""

    job_id: str
    topic: str
    classification: Classification
    status: str = "pending"
    started_at: datetime = field(default_factory=datetime.now)
    completed_at: datetime | None = None
    brief_id: int | None = None
    error: str | None = None
    progress: int = 0
    current_phase: str = "initialized"
    results: dict[str, Any] = field(default_factory=dict)


class Orchestrator:
    """
    HANDLER - Orchestrates the Research Cell workflow.

    Executes operatives in sequence:
    1. INTAKE - Scope the research
    2. SCOUT - Gather intelligence
    3. ANALYST - Synthesize findings
    4. VERIFIER - Fact-check claims
    5. ARCHIVIST - Curate sources
    6. REDACTOR - Edit final brief
    7. SENTINEL - QA review
    """

    def __init__(self):
        """Initialize the orchestrator with all operatives."""
        self.jobs: dict[str, ResearchJob] = {}

        # Initialize operatives
        self.intake = IntakeAgent()
        self.scout = ScoutAgent()
        self.analyst = AnalystAgent()
        self.verifier = VerifierAgent()
        self.archivist = ArchivistAgent()
        self.redactor = RedactorAgent()
        self.sentinel = SentinelAgent()

    def create_job(
        self,
        topic: str,
        classification: str,
        progress_callback: Callable[[str, str, str, int], None] | None = None,
    ) -> str:
        """
        Create a new research job.

        Args:
            topic: Research topic
            classification: Tier (flash, priority, deep-cover)
            progress_callback: Optional callback for progress updates
                              (job_id, phase, detail, percent)

        Returns:
            Job ID
        """
        job_id = str(uuid.uuid4())[:8]

        # Parse classification
        try:
            class_enum = Classification(classification)
        except ValueError:
            class_enum = Classification.FLASH

        job = ResearchJob(
            job_id=job_id,
            topic=topic,
            classification=class_enum,
        )

        self.jobs[job_id] = job
        return job_id

    def get_job(self, job_id: str) -> ResearchJob | None:
        """Get job by ID."""
        return self.jobs.get(job_id)

    async def execute(
        self,
        job_id: str,
        progress_callback: Callable[[str, str, str, int], None] | None = None,
    ) -> ResearchJob:
        """
        Execute the full research workflow for a job.

        Args:
            job_id: The job to execute
            progress_callback: Callback for progress updates

        Returns:
            The completed ResearchJob
        """
        job = self.jobs.get(job_id)
        if not job:
            raise ValueError(f"Job not found: {job_id}")

        job.status = "running"
        job.started_at = datetime.now()

        # Create agent context
        def emit_progress(phase: str, detail: str, percent: int) -> None:
            job.current_phase = phase
            job.progress = percent
            if progress_callback:
                progress_callback(job_id, phase, detail, percent)

        context = AgentContext(
            topic=job.topic,
            classification=job.classification,
            session_id=job_id,
            progress_callback=emit_progress,
        )

        try:
            # Phase 1: INTAKE
            emit_progress("intake", "Scoping research requirements", 5)
            intake_result = await self.intake.execute(context)
            if not intake_result.success:
                raise Exception(f"INTAKE failed: {intake_result.errors}")
            job.results["intake"] = intake_result.output

            # Phase 2: SCOUT (Research) - Parallel scouts based on tier
            emit_progress("research", "Deploying SCOUT team for intelligence gathering", 15)
            scout_coordinator = ScoutCoordinator(job.classification)
            scout_results = await scout_coordinator.deploy_scouts(context, emit_progress)

            # Aggregate scout findings
            aggregated_findings = scout_coordinator.aggregate_findings(scout_results)
            context.raw_research = aggregated_findings

            # Check if we have at least some successful scouts
            successful_scouts = [r for r in scout_results if r.success]
            if not successful_scouts:
                raise Exception("All SCOUTs failed - no intelligence gathered")

            job.results["scouts"] = {
                "total": len(scout_results),
                "successful": len(successful_scouts),
                "findings": aggregated_findings,
            }

            # Phase 3: ANALYST (Synthesis)
            emit_progress("synthesis", "ANALYST synthesizing findings", 40)
            analyst_result = await self.analyst.execute(context)
            if not analyst_result.success:
                raise Exception(f"ANALYST failed: {analyst_result.errors}")
            job.results["analyst"] = analyst_result.output

            # Phase 4: VERIFIER (Fact-check)
            emit_progress("verification", "VERIFIER checking claims", 55)
            verifier_result = await self.verifier.execute(context)
            if not verifier_result.success:
                raise Exception(f"VERIFIER failed: {verifier_result.errors}")
            job.results["verifier"] = verifier_result.output

            # Phase 5: ARCHIVIST (Sources)
            emit_progress("curation", "ARCHIVIST curating sources", 70)
            archivist_result = await self.archivist.execute(context)
            if not archivist_result.success:
                raise Exception(f"ARCHIVIST failed: {archivist_result.errors}")
            job.results["archivist"] = archivist_result.output

            # Phase 6: REDACTOR (Editing)
            emit_progress("editing", "REDACTOR preparing final brief", 80)
            redactor_result = await self.redactor.execute(context)
            if not redactor_result.success:
                raise Exception(f"REDACTOR failed: {redactor_result.errors}")
            job.results["redactor"] = redactor_result.output

            # Phase 7: SENTINEL (QA)
            emit_progress("qa", "SENTINEL conducting quality review", 90)
            sentinel_result = await self.sentinel.execute(context)
            if not sentinel_result.success:
                raise Exception(f"SENTINEL failed: {sentinel_result.errors}")
            job.results["sentinel"] = sentinel_result.output

            # Save the brief
            emit_progress("complete", "Saving brief to archive", 95)
            brief_id = await self._save_brief(job, context)
            job.brief_id = brief_id

            # Complete
            job.status = "completed"
            job.completed_at = datetime.now()
            job.progress = 100
            emit_progress("complete", "Research complete", 100)

        except Exception as e:
            job.status = "failed"
            job.error = str(e)
            job.completed_at = datetime.now()
            if progress_callback:
                progress_callback(job_id, "error", str(e), job.progress)

        return job

    async def _save_brief(self, job: ResearchJob, context: AgentContext) -> int:
        """
        Save the completed brief to the filesystem and database.

        Returns the brief ID.
        """
        # Generate a simple brief ID (in production, this would come from DB)
        brief_id = int(datetime.now().timestamp())

        # Create brief directory
        brief_dir = settings.briefs_path / str(brief_id)
        brief_dir.mkdir(parents=True, exist_ok=True)

        # Save markdown content
        content_file = brief_dir / "content.md"
        content_file.write_text(context.final_content or context.draft)

        # Save metadata
        metadata = {
            "id": brief_id,
            "title": self._generate_title(job.topic),
            "topic": job.topic,
            "classification": job.classification.value,
            "created_at": datetime.now().isoformat(),
            "job_id": job.job_id,
        }
        metadata_file = brief_dir / "metadata.json"
        metadata_file.write_text(json.dumps(metadata, indent=2))

        # Save sources
        sources_file = brief_dir / "sources.json"
        sources_data = context.curated_sources or []
        sources_file.write_text(json.dumps(sources_data, indent=2))

        # Save verification
        verification_file = brief_dir / "verification.json"
        verification_file.write_text(json.dumps(context.verification, indent=2))

        return brief_id

    def _generate_title(self, topic: str) -> str:
        """Generate a brief title from the topic."""
        # Simple title generation - capitalize and truncate
        title = topic.strip().title()
        if len(title) > 100:
            title = title[:97] + "..."
        return title


# Singleton instance for the application
_orchestrator: Orchestrator | None = None


def get_orchestrator() -> Orchestrator:
    """Get the singleton orchestrator instance."""
    global _orchestrator
    if _orchestrator is None:
        _orchestrator = Orchestrator()
    return _orchestrator
