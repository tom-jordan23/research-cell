"""
Brief Storage Service for the Archive.
Handles CRUD operations for dossiers and their associated files.
"""

import json
from datetime import datetime
from pathlib import Path
from typing import Optional

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from config import settings
from db.models import Brief, Topic


class BriefStore:
    """Service for managing dossiers in the Archive."""

    def __init__(self, session: AsyncSession):
        self.session = session
        self.briefs_path = Path(settings.briefs_path)
        self.briefs_path.mkdir(parents=True, exist_ok=True)

    # ═══════════════════════════════════════════════════════════════════════
    # BRIEF CRUD
    # ═══════════════════════════════════════════════════════════════════════

    async def create_brief(
        self,
        title: str,
        content: str,
        classification: str = "flash",
        topic_name: Optional[str] = None,
        sources: Optional[list[dict]] = None,
        verification: Optional[dict] = None,
    ) -> Brief:
        """Create a new dossier in the Archive."""
        # Get or create topic
        topic_id = None
        if topic_name:
            topic = await self._get_or_create_topic(topic_name)
            topic_id = topic.id

        # Create safe filename from title
        safe_title = self._safe_filename(title)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        brief_dir = self.briefs_path / f"{timestamp}_{safe_title}"
        brief_dir.mkdir(parents=True, exist_ok=True)

        # Write content file
        content_path = brief_dir / "brief.md"
        content_path.write_text(content, encoding="utf-8")

        # Write sources file
        sources_path = None
        if sources:
            sources_path = brief_dir / "sources.json"
            sources_path.write_text(json.dumps(sources, indent=2), encoding="utf-8")

        # Write verification file
        verification_path = None
        if verification:
            verification_path = brief_dir / "verification.json"
            verification_path.write_text(json.dumps(verification, indent=2), encoding="utf-8")

        # Create database record
        brief = Brief(
            title=title,
            classification=classification,
            topic_id=topic_id,
            content_path=str(content_path),
            sources_path=str(sources_path) if sources_path else None,
            verification_path=str(verification_path) if verification_path else None,
            status="complete",
        )
        self.session.add(brief)
        await self.session.commit()
        await self.session.refresh(brief)

        return brief

    async def get_brief(self, brief_id: int) -> Optional[Brief]:
        """Retrieve a dossier by ID."""
        result = await self.session.execute(
            select(Brief).where(Brief.id == brief_id)
        )
        return result.scalar_one_or_none()

    async def get_brief_with_content(self, brief_id: int) -> Optional[dict]:
        """Retrieve a dossier with its full content."""
        brief = await self.get_brief(brief_id)
        if not brief:
            return None

        content = self._read_file(brief.content_path)
        sources = self._read_json(brief.sources_path) if brief.sources_path else []
        verification = self._read_json(brief.verification_path) if brief.verification_path else {}

        return {
            "id": brief.id,
            "title": brief.title,
            "classification": brief.classification,
            "topic_id": brief.topic_id,
            "status": brief.status,
            "content": content,
            "sources": sources,
            "verification": verification,
            "created_at": brief.created_at.isoformat(),
            "updated_at": brief.updated_at.isoformat() if brief.updated_at else None,
        }

    async def list_briefs(
        self,
        topic_id: Optional[int] = None,
        classification: Optional[str] = None,
        skip: int = 0,
        limit: int = 50,
    ) -> list[dict]:
        """List dossiers with optional filtering."""
        query = select(Brief).order_by(Brief.created_at.desc())

        if topic_id:
            query = query.where(Brief.topic_id == topic_id)
        if classification:
            query = query.where(Brief.classification == classification)

        query = query.offset(skip).limit(limit)
        result = await self.session.execute(query)
        briefs = result.scalars().all()

        return [
            {
                "id": b.id,
                "title": b.title,
                "classification": b.classification,
                "topic_id": b.topic_id,
                "status": b.status,
                "created_at": b.created_at.isoformat(),
                "excerpt": self._get_excerpt(b.content_path),
            }
            for b in briefs
        ]

    async def search_briefs(self, query: str, limit: int = 20) -> list[dict]:
        """Search dossiers by title and content."""
        # Basic search - will be enhanced with FTS5
        search_term = f"%{query}%"
        result = await self.session.execute(
            select(Brief)
            .where(Brief.title.ilike(search_term))
            .order_by(Brief.created_at.desc())
            .limit(limit)
        )
        briefs = result.scalars().all()

        # Also search content
        content_matches = []
        for brief_dir in self.briefs_path.iterdir():
            if brief_dir.is_dir():
                content_file = brief_dir / "brief.md"
                if content_file.exists():
                    content = content_file.read_text(encoding="utf-8")
                    if query.lower() in content.lower():
                        content_matches.append(str(content_file))

        # Combine results
        brief_ids = {b.id for b in briefs}
        for content_path in content_matches:
            result = await self.session.execute(
                select(Brief).where(Brief.content_path == content_path)
            )
            brief = result.scalar_one_or_none()
            if brief and brief.id not in brief_ids:
                briefs.append(brief)
                brief_ids.add(brief.id)

        return [
            {
                "id": b.id,
                "title": b.title,
                "classification": b.classification,
                "topic_id": b.topic_id,
                "created_at": b.created_at.isoformat(),
                "excerpt": self._get_excerpt(b.content_path, highlight=query),
            }
            for b in briefs[:limit]
        ]

    async def delete_brief(self, brief_id: int) -> bool:
        """Delete a dossier from the Archive."""
        brief = await self.get_brief(brief_id)
        if not brief:
            return False

        # Delete files
        if brief.content_path:
            content_path = Path(brief.content_path)
            if content_path.exists():
                # Delete the entire brief directory
                brief_dir = content_path.parent
                for file in brief_dir.iterdir():
                    file.unlink()
                brief_dir.rmdir()

        # Delete database record
        await self.session.delete(brief)
        await self.session.commit()
        return True

    # ═══════════════════════════════════════════════════════════════════════
    # TOPIC MANAGEMENT
    # ═══════════════════════════════════════════════════════════════════════

    async def _get_or_create_topic(self, name: str) -> Topic:
        """Get existing topic or create new one."""
        result = await self.session.execute(
            select(Topic).where(Topic.name == name)
        )
        topic = result.scalar_one_or_none()

        if not topic:
            topic = Topic(name=name)
            self.session.add(topic)
            await self.session.commit()
            await self.session.refresh(topic)

        return topic

    async def list_topics_with_counts(self) -> list[dict]:
        """List all topics with their dossier counts."""
        result = await self.session.execute(
            select(Topic, func.count(Brief.id).label("count"))
            .outerjoin(Brief)
            .group_by(Topic.id)
            .order_by(Topic.name)
        )

        return [
            {
                "id": topic.id,
                "name": topic.name,
                "parent_id": topic.parent_id,
                "brief_count": count,
            }
            for topic, count in result.all()
        ]

    # ═══════════════════════════════════════════════════════════════════════
    # UTILITIES
    # ═══════════════════════════════════════════════════════════════════════

    def _safe_filename(self, title: str) -> str:
        """Convert title to safe filename."""
        safe = "".join(c if c.isalnum() or c in " -_" else "" for c in title)
        return safe.replace(" ", "_")[:50]

    def _read_file(self, path: Optional[str]) -> str:
        """Read file content safely."""
        if not path:
            return ""
        try:
            return Path(path).read_text(encoding="utf-8")
        except (FileNotFoundError, IOError):
            return "[Content unavailable]"

    def _read_json(self, path: Optional[str]) -> dict | list:
        """Read JSON file safely."""
        if not path:
            return {}
        try:
            content = Path(path).read_text(encoding="utf-8")
            return json.loads(content)
        except (FileNotFoundError, IOError, json.JSONDecodeError):
            return {}

    def _get_excerpt(self, content_path: Optional[str], max_length: int = 200, highlight: Optional[str] = None) -> str:
        """Get excerpt from content file."""
        content = self._read_file(content_path)
        if not content:
            return ""

        # Skip markdown headers for excerpt
        lines = content.split("\n")
        text_lines = [line for line in lines if not line.startswith("#") and line.strip()]
        text = " ".join(text_lines)

        # If highlighting, try to include the match
        if highlight and highlight.lower() in text.lower():
            idx = text.lower().find(highlight.lower())
            start = max(0, idx - 50)
            end = min(len(text), idx + max_length - 50)
            excerpt = text[start:end]
            if start > 0:
                excerpt = "..." + excerpt
            if end < len(text):
                excerpt = excerpt + "..."
            return excerpt

        # Default excerpt from beginning
        if len(text) > max_length:
            return text[:max_length] + "..."
        return text
