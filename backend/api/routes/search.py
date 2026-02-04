"""
Search endpoints for the Archive.
Full-text search across all dossiers.
"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional

from db.init_db import get_session
from services.brief_store import BriefStore
from services.search_index import SearchIndex

router = APIRouter()


@router.get("/")
async def search_briefs(
    q: str = Query(..., min_length=2, description="Search query"),
    classification: Optional[str] = Query(None, description="Filter by classification"),
    use_fts: bool = Query(True, description="Use FTS5 index if available"),
    session: AsyncSession = Depends(get_session),
    limit: int = Query(20, ge=1, le=100),
) -> dict:
    """
    Search the Archive for dossiers matching query.

    Uses FTS5 full-text search for fast, relevance-ranked results.
    Falls back to basic search if FTS index is unavailable.
    """
    results = []

    if use_fts:
        try:
            # Use FTS5 search
            index = SearchIndex()
            fts_results = index.search(q, limit=limit, classification=classification)

            # Enrich results with full brief data
            store = BriefStore(session)
            for result in fts_results:
                brief = await store.get_brief(result["brief_id"])
                if brief:
                    results.append({
                        "id": brief.id,
                        "title": brief.title,
                        "classification": brief.classification,
                        "topic_id": brief.topic_id,
                        "created_at": brief.created_at.isoformat(),
                        "snippet": result["snippet"],
                        "score": result["score"],
                    })
        except Exception:
            # Fall back to basic search
            use_fts = False

    if not use_fts or not results:
        # Basic search fallback
        store = BriefStore(session)
        results = await store.search_briefs(q, limit=limit)

    return {
        "query": q,
        "results": results,
        "total": len(results),
        "search_type": "fts5" if use_fts else "basic",
    }


@router.get("/stats")
async def search_stats() -> dict:
    """Get search index statistics."""
    try:
        index = SearchIndex()
        return index.get_stats()
    except Exception as e:
        return {"error": str(e), "indexed_briefs": 0}


@router.post("/reindex")
async def reindex_all(
    session: AsyncSession = Depends(get_session),
) -> dict:
    """Rebuild the search index from all briefs."""
    store = BriefStore(session)
    briefs = await store.list_briefs(limit=10000)

    # Get full content for each brief
    full_briefs = []
    for brief in briefs:
        full = await store.get_brief_with_content(brief["id"])
        if full:
            full_briefs.append(full)

    index = SearchIndex()
    count = index.reindex_all(full_briefs)

    return {
        "status": "complete",
        "indexed": count,
    }
