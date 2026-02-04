"""
Base Agent class for Research Cell operatives.

All agents inherit from this base class which provides:
- Claude API integration via Anthropic SDK
- Prompt loading from markdown files
- Standardized result formatting
- Error handling with retries
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Any, Callable

import anthropic
from tenacity import retry, stop_after_attempt, wait_exponential

from config import settings


class OperativeCode(str, Enum):
    """Codenames for Research Cell operatives."""

    HANDLER = "handler"  # Orchestrator
    INTAKE = "intake"  # Intake/Scoping
    SCOUT = "scout"  # Researcher
    ANALYST = "analyst"  # Synthesizer
    VERIFIER = "verifier"  # Fact Checker
    ARCHIVIST = "archivist"  # Source Curator
    REDACTOR = "redactor"  # Editor
    SENTINEL = "sentinel"  # QA Agent


class Classification(str, Enum):
    """Research depth tiers."""

    FLASH = "flash"  # 5-10 minute quick brief
    PRIORITY = "priority"  # 20-30 minute standard research
    DEEP_COVER = "deep-cover"  # 60+ minute comprehensive analysis


@dataclass
class AgentContext:
    """Context passed between agents during a research operation."""

    topic: str
    classification: Classification
    session_id: str
    started_at: datetime = field(default_factory=datetime.now)

    # Accumulated during research
    scope: dict[str, Any] = field(default_factory=dict)
    raw_research: list[dict[str, Any]] = field(default_factory=list)
    sources: list[dict[str, Any]] = field(default_factory=list)
    synthesis: str = ""
    verification: dict[str, Any] = field(default_factory=dict)
    curated_sources: list[dict[str, Any]] = field(default_factory=list)
    draft: str = ""
    final_content: str = ""
    qa_feedback: dict[str, Any] = field(default_factory=dict)

    # Progress tracking
    current_phase: str = "initialized"
    progress_percent: int = 0
    progress_callback: Callable[[str, str, int], None] | None = None

    def emit_progress(self, phase: str, detail: str, percent: int) -> None:
        """Emit progress update."""
        self.current_phase = phase
        self.progress_percent = percent
        if self.progress_callback:
            self.progress_callback(phase, detail, percent)


@dataclass
class AgentResult:
    """Result from an agent execution."""

    success: bool
    operative: OperativeCode
    output: dict[str, Any]
    errors: list[str] = field(default_factory=list)
    duration_seconds: float = 0.0


class Agent:
    """
    Base class for Research Cell operatives.

    Each operative has:
    - A codename (OperativeCode)
    - A system prompt loaded from markdown
    - The ability to call Claude API
    - Standardized input/output handling
    """

    operative: OperativeCode
    model: str = "claude-sonnet-4-20250514"
    max_tokens: int = 4096
    temperature: float = 0.7

    def __init__(self):
        """Initialize the agent with Anthropic client."""
        if not settings.anthropic_api_key:
            raise ValueError("ANTHROPIC_API_KEY not configured")

        self.client = anthropic.Anthropic(api_key=settings.anthropic_api_key)
        self.system_prompt = self._load_prompt()

    def _load_prompt(self) -> str:
        """Load system prompt from markdown file."""
        prompts_dir = Path(__file__).parent.parent / "prompts"
        prompt_file = prompts_dir / f"{self.operative.value}.md"

        if not prompt_file.exists():
            raise FileNotFoundError(f"Prompt file not found: {prompt_file}")

        return prompt_file.read_text()

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
    )
    async def _call_claude(self, messages: list[dict[str, str]]) -> str:
        """
        Call Claude API with retry logic.

        Args:
            messages: List of message dicts with 'role' and 'content'

        Returns:
            Claude's response text
        """
        response = self.client.messages.create(
            model=self.model,
            max_tokens=self.max_tokens,
            temperature=self.temperature,
            system=self.system_prompt,
            messages=messages,
        )

        # Extract text from response
        if response.content and len(response.content) > 0:
            return response.content[0].text
        return ""

    async def execute(self, context: AgentContext) -> AgentResult:
        """
        Execute the agent's task.

        Override this method in subclasses to implement specific behavior.

        Args:
            context: The shared research context

        Returns:
            AgentResult with success status and output
        """
        raise NotImplementedError("Subclasses must implement execute()")

    def _build_user_message(self, context: AgentContext) -> str:
        """
        Build the user message for this agent.

        Override in subclasses for custom message formatting.
        """
        raise NotImplementedError("Subclasses must implement _build_user_message()")


class IntakeAgent(Agent):
    """INTAKE operative - scopes research requirements."""

    operative = OperativeCode.INTAKE
    temperature = 0.3  # More deterministic for scoping

    def _build_user_message(self, context: AgentContext) -> str:
        return f"""Research Request:
Topic: {context.topic}
Classification: {context.classification.value}

Please scope this research request and provide:
1. Key questions to answer
2. Recommended source types
3. Depth expectations for this classification level
4. Any clarifying questions needed"""

    async def execute(self, context: AgentContext) -> AgentResult:
        start = datetime.now()
        context.emit_progress("intake", "Scoping research requirements", 5)

        try:
            response = await self._call_claude([
                {"role": "user", "content": self._build_user_message(context)}
            ])

            # Parse response into structured scope
            context.scope = {
                "raw_response": response,
                "topic": context.topic,
                "classification": context.classification.value,
            }

            duration = (datetime.now() - start).total_seconds()
            context.emit_progress("intake", "Scope defined", 10)

            return AgentResult(
                success=True,
                operative=self.operative,
                output=context.scope,
                duration_seconds=duration,
            )
        except Exception as e:
            return AgentResult(
                success=False,
                operative=self.operative,
                output={},
                errors=[str(e)],
            )


class ScoutAgent(Agent):
    """SCOUT operative - conducts research."""

    operative = OperativeCode.SCOUT
    max_tokens = 8192  # More tokens for research
    temperature = 0.5

    def _build_user_message(self, context: AgentContext) -> str:
        scope_info = context.scope.get("raw_response", "No scope provided")
        return f"""Research Assignment:
Topic: {context.topic}
Classification: {context.classification.value}

Scope:
{scope_info}

Conduct thorough research on this topic. For each finding:
1. State the information clearly
2. Note the source type (academic, news, official, etc.)
3. Assess reliability
4. Flag any uncertainties

Provide your findings in a structured format."""

    async def execute(self, context: AgentContext) -> AgentResult:
        start = datetime.now()
        context.emit_progress("research", "Gathering intelligence", 15)

        try:
            response = await self._call_claude([
                {"role": "user", "content": self._build_user_message(context)}
            ])

            context.raw_research.append({
                "scout_id": "primary",
                "findings": response,
                "timestamp": datetime.now().isoformat(),
            })

            duration = (datetime.now() - start).total_seconds()
            context.emit_progress("research", "Intelligence gathered", 35)

            return AgentResult(
                success=True,
                operative=self.operative,
                output={"findings": response},
                duration_seconds=duration,
            )
        except Exception as e:
            return AgentResult(
                success=False,
                operative=self.operative,
                output={},
                errors=[str(e)],
            )


class AnalystAgent(Agent):
    """ANALYST operative - synthesizes research into coherent narrative."""

    operative = OperativeCode.ANALYST
    max_tokens = 8192
    temperature = 0.6

    def _build_user_message(self, context: AgentContext) -> str:
        # Combine all research findings
        research_text = "\n\n".join(
            f"=== Scout Report ===\n{r['findings']}"
            for r in context.raw_research
        )

        return f"""Synthesis Assignment:
Topic: {context.topic}
Classification: {context.classification.value}

Research Findings:
{research_text}

Synthesize these findings into a coherent narrative. Structure your synthesis to:
1. Present key findings clearly
2. Connect related information
3. Note any contradictions or gaps
4. Maintain source attribution throughout"""

    async def execute(self, context: AgentContext) -> AgentResult:
        start = datetime.now()
        context.emit_progress("synthesis", "Synthesizing intelligence", 40)

        try:
            response = await self._call_claude([
                {"role": "user", "content": self._build_user_message(context)}
            ])

            context.synthesis = response
            duration = (datetime.now() - start).total_seconds()
            context.emit_progress("synthesis", "Synthesis complete", 50)

            return AgentResult(
                success=True,
                operative=self.operative,
                output={"synthesis": response},
                duration_seconds=duration,
            )
        except Exception as e:
            return AgentResult(
                success=False,
                operative=self.operative,
                output={},
                errors=[str(e)],
            )


class VerifierAgent(Agent):
    """VERIFIER operative - fact-checks claims."""

    operative = OperativeCode.VERIFIER
    temperature = 0.2  # Very deterministic for fact-checking
    max_tokens = 4096

    def _build_user_message(self, context: AgentContext) -> str:
        return f"""Verification Assignment:
Topic: {context.topic}

Content to Verify:
{context.synthesis}

Your mission is critical. For each factual claim:
1. Identify the claim
2. Assess verifiability
3. Note if verified, unverified, or contradicted
4. Flag any potential fabrications immediately

Remember: FABRICATION IS NOT TOLERATED. Any unverifiable claims must be clearly marked."""

    async def execute(self, context: AgentContext) -> AgentResult:
        start = datetime.now()
        context.emit_progress("verification", "Verifying claims", 55)

        try:
            response = await self._call_claude([
                {"role": "user", "content": self._build_user_message(context)}
            ])

            context.verification = {
                "raw_report": response,
                "timestamp": datetime.now().isoformat(),
            }

            duration = (datetime.now() - start).total_seconds()
            context.emit_progress("verification", "Verification complete", 65)

            return AgentResult(
                success=True,
                operative=self.operative,
                output=context.verification,
                duration_seconds=duration,
            )
        except Exception as e:
            return AgentResult(
                success=False,
                operative=self.operative,
                output={},
                errors=[str(e)],
            )


class ArchivistAgent(Agent):
    """ARCHIVIST operative - curates and formats sources."""

    operative = OperativeCode.ARCHIVIST
    temperature = 0.3

    def _build_user_message(self, context: AgentContext) -> str:
        research_text = "\n".join(
            r["findings"] for r in context.raw_research
        )

        return f"""Source Curation Assignment:
Topic: {context.topic}

Research Content:
{research_text}

Extract and format all sources used. For each source provide:
1. Title
2. Type (academic, news, government, industry, etc.)
3. URL if available
4. Scope/coverage
5. Utility rating
6. Any caveats

Format as a structured list."""

    async def execute(self, context: AgentContext) -> AgentResult:
        start = datetime.now()
        context.emit_progress("curation", "Curating sources", 70)

        try:
            response = await self._call_claude([
                {"role": "user", "content": self._build_user_message(context)}
            ])

            context.curated_sources = [{"raw_list": response}]
            duration = (datetime.now() - start).total_seconds()
            context.emit_progress("curation", "Sources curated", 75)

            return AgentResult(
                success=True,
                operative=self.operative,
                output={"sources": response},
                duration_seconds=duration,
            )
        except Exception as e:
            return AgentResult(
                success=False,
                operative=self.operative,
                output={},
                errors=[str(e)],
            )


class RedactorAgent(Agent):
    """REDACTOR operative - edits and formats final brief."""

    operative = OperativeCode.REDACTOR
    max_tokens = 8192
    temperature = 0.4

    def _build_user_message(self, context: AgentContext) -> str:
        # Load appropriate template
        templates_dir = Path(__file__).parent.parent / "templates"
        template_file = templates_dir / f"{context.classification.value}.md"

        template = ""
        if template_file.exists():
            template = template_file.read_text()

        return f"""Editorial Assignment:
Topic: {context.topic}
Classification: {context.classification.value}

Template:
{template}

Synthesis:
{context.synthesis}

Verification Notes:
{context.verification.get('raw_report', 'No verification data')}

Sources:
{context.curated_sources[0].get('raw_list', 'No sources') if context.curated_sources else 'No sources'}

Edit this content into a polished brief following the template structure.
Apply house style guidelines:
- Clear, direct prose
- Active voice
- Specific over vague
- Properly attributed claims"""

    async def execute(self, context: AgentContext) -> AgentResult:
        start = datetime.now()
        context.emit_progress("editing", "Preparing final brief", 80)

        try:
            response = await self._call_claude([
                {"role": "user", "content": self._build_user_message(context)}
            ])

            context.draft = response
            duration = (datetime.now() - start).total_seconds()
            context.emit_progress("editing", "Brief drafted", 85)

            return AgentResult(
                success=True,
                operative=self.operative,
                output={"draft": response},
                duration_seconds=duration,
            )
        except Exception as e:
            return AgentResult(
                success=False,
                operative=self.operative,
                output={},
                errors=[str(e)],
            )


class SentinelAgent(Agent):
    """SENTINEL operative - QA review."""

    operative = OperativeCode.SENTINEL
    temperature = 0.3

    def _build_user_message(self, context: AgentContext) -> str:
        return f"""Quality Assurance Review:
Topic: {context.topic}
Classification: {context.classification.value}

Draft Brief:
{context.draft}

Review this brief for:
1. Completeness - Does it answer the core questions?
2. Accuracy - Are claims properly supported?
3. Clarity - Is the writing clear and accessible?
4. Structure - Does it follow the expected format?
5. Sources - Are attributions proper?

Provide your assessment and any required corrections."""

    async def execute(self, context: AgentContext) -> AgentResult:
        start = datetime.now()
        context.emit_progress("qa", "Quality review", 90)

        try:
            response = await self._call_claude([
                {"role": "user", "content": self._build_user_message(context)}
            ])

            context.qa_feedback = {
                "raw_feedback": response,
                "timestamp": datetime.now().isoformat(),
            }

            # For now, use draft as final (in future, could loop back)
            context.final_content = context.draft

            duration = (datetime.now() - start).total_seconds()
            context.emit_progress("qa", "Review complete", 95)

            return AgentResult(
                success=True,
                operative=self.operative,
                output=context.qa_feedback,
                duration_seconds=duration,
            )
        except Exception as e:
            return AgentResult(
                success=False,
                operative=self.operative,
                output={},
                errors=[str(e)],
            )
