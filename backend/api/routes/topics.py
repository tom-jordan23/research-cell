"""
Topic endpoints for Archive organization.
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from db.init_db import get_session
from db.models import Brief, Topic

router = APIRouter()


@router.get("/")
async def list_topics(
    session: AsyncSession = Depends(get_session),
) -> list[dict]:
    """List all topics with dossier counts."""
    # Get topics with brief counts
    result = await session.execute(
        select(Topic, func.count(Brief.id).label("brief_count"))
        .outerjoin(Brief)
        .group_by(Topic.id)
        .order_by(Topic.name)
    )

    topics = []
    for topic, count in result.all():
        topics.append({
            "id": topic.id,
            "name": topic.name,
            "parent_id": topic.parent_id,
            "brief_count": count,
        })

    return topics


@router.get("/{topic_id}")
async def get_topic(
    topic_id: int,
    session: AsyncSession = Depends(get_session),
) -> dict:
    """Get a specific topic."""
    result = await session.execute(select(Topic).where(Topic.id == topic_id))
    topic = result.scalar_one_or_none()

    if not topic:
        raise HTTPException(status_code=404, detail="Topic not found")

    return {
        "id": topic.id,
        "name": topic.name,
        "parent_id": topic.parent_id,
        "created_at": topic.created_at.isoformat(),
    }


@router.get("/{topic_id}/briefs")
async def get_topic_briefs(
    topic_id: int,
    session: AsyncSession = Depends(get_session),
    skip: int = 0,
    limit: int = 50,
) -> list[dict]:
    """List all dossiers for a topic."""
    # Verify topic exists
    result = await session.execute(select(Topic).where(Topic.id == topic_id))
    if not result.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Topic not found")

    # Get briefs
    result = await session.execute(
        select(Brief)
        .where(Brief.topic_id == topic_id)
        .order_by(Brief.created_at.desc())
        .offset(skip)
        .limit(limit)
    )
    briefs = result.scalars().all()

    return [
        {
            "id": b.id,
            "title": b.title,
            "classification": b.classification,
            "status": b.status,
            "created_at": b.created_at.isoformat(),
        }
        for b in briefs
    ]


@router.post("/")
async def create_topic(
    name: str,
    parent_id: int | None = None,
    session: AsyncSession = Depends(get_session),
) -> dict:
    """Create a new topic."""
    topic = Topic(name=name, parent_id=parent_id)
    session.add(topic)
    await session.commit()
    await session.refresh(topic)

    return {
        "id": topic.id,
        "name": topic.name,
        "parent_id": topic.parent_id,
        "created_at": topic.created_at.isoformat(),
    }
