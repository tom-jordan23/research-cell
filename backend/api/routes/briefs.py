"""
Brief (Dossier) endpoints for the Archive.
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional

from db.init_db import get_session
from services.brief_store import BriefStore

router = APIRouter()


@router.get("/")
async def list_briefs(
    session: AsyncSession = Depends(get_session),
    topic_id: Optional[int] = Query(None, description="Filter by topic ID"),
    classification: Optional[str] = Query(None, description="Filter by classification (flash, priority, deep-cover)"),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
) -> list[dict]:
    """List all dossiers in the Archive."""
    store = BriefStore(session)
    return await store.list_briefs(
        topic_id=topic_id,
        classification=classification,
        skip=skip,
        limit=limit,
    )


@router.get("/{brief_id}")
async def get_brief(
    brief_id: int,
    session: AsyncSession = Depends(get_session),
) -> dict:
    """Retrieve a specific dossier from the Archive."""
    store = BriefStore(session)
    brief = await store.get_brief_with_content(brief_id)

    if not brief:
        raise HTTPException(status_code=404, detail="Dossier not found in Archive")

    return brief


@router.get("/{brief_id}/sources")
async def get_brief_sources(
    brief_id: int,
    session: AsyncSession = Depends(get_session),
) -> dict:
    """Retrieve sources for a dossier."""
    store = BriefStore(session)
    brief = await store.get_brief_with_content(brief_id)

    if not brief:
        raise HTTPException(status_code=404, detail="Dossier not found in Archive")

    return {
        "brief_id": brief_id,
        "sources": brief.get("sources", []),
    }


@router.get("/{brief_id}/verification")
async def get_brief_verification(
    brief_id: int,
    session: AsyncSession = Depends(get_session),
) -> dict:
    """Retrieve VERIFIER report for a dossier."""
    store = BriefStore(session)
    brief = await store.get_brief_with_content(brief_id)

    if not brief:
        raise HTTPException(status_code=404, detail="Dossier not found in Archive")

    return {
        "brief_id": brief_id,
        "verification": brief.get("verification", {}),
    }


@router.delete("/{brief_id}")
async def delete_brief(
    brief_id: int,
    session: AsyncSession = Depends(get_session),
) -> dict:
    """Delete a dossier from the Archive."""
    store = BriefStore(session)
    success = await store.delete_brief(brief_id)

    if not success:
        raise HTTPException(status_code=404, detail="Dossier not found in Archive")

    return {"status": "deleted", "brief_id": brief_id}
