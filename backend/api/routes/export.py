"""
Export endpoints for the Vault.
PDF generation from dossiers.
"""

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import Response
from sqlalchemy.ext.asyncio import AsyncSession

from db.init_db import get_session
from services.brief_store import BriefStore
from services.pdf_generator import PDFGenerator

router = APIRouter()


@router.get("/pdf/{brief_id}")
async def export_pdf(
    brief_id: int,
    session: AsyncSession = Depends(get_session),
) -> Response:
    """
    Export a dossier as PDF for extraction from the Vault.

    Returns a styled PDF document following the house style guide.
    For DEEP COVER classification, includes a cover page.
    """
    store = BriefStore(session)
    brief = await store.get_brief_with_content(brief_id)

    if not brief:
        raise HTTPException(status_code=404, detail="Dossier not found in Archive")

    # Generate PDF
    generator = PDFGenerator()

    try:
        pdf_bytes = generator.generate_pdf(
            title=brief["title"],
            content=brief["content"],
            classification=brief["classification"],
            sources=brief.get("sources"),
            created_at=brief["created_at"] if isinstance(brief["created_at"], str) else None,
            brief_id=brief["id"],
        )

        # Determine content type based on what was generated
        content_type = "application/pdf"
        filename = f"{brief['title']}.pdf"

        # Check if we got HTML fallback (when WeasyPrint not available)
        if pdf_bytes[:5] == b"<!DOC" or pdf_bytes[:5] == b"\n    ":
            content_type = "text/html"
            filename = f"{brief['title']}.html"

        return Response(
            content=pdf_bytes,
            media_type=content_type,
            headers={
                "Content-Disposition": f'attachment; filename="{filename}"'
            }
        )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"PDF generation failed: {str(e)}"
        )


@router.get("/html/{brief_id}")
async def export_html(
    brief_id: int,
    session: AsyncSession = Depends(get_session),
) -> Response:
    """
    Export a dossier as styled HTML.

    Useful for preview or when PDF generation is unavailable.
    """
    store = BriefStore(session)
    brief = await store.get_brief_with_content(brief_id)

    if not brief:
        raise HTTPException(status_code=404, detail="Dossier not found in Archive")

    generator = PDFGenerator()

    # Use the internal HTML rendering method
    from datetime import datetime
    created_at = datetime.fromisoformat(brief["created_at"]) if isinstance(brief["created_at"], str) else datetime.now()

    html = generator._render_html(
        title=brief["title"],
        content=brief["content"],
        classification=brief["classification"],
        sources=brief.get("sources"),
        created_at=created_at,
        brief_id=brief["id"],
    )

    # Add inline CSS for standalone viewing
    css = generator._get_css()
    html = html.replace("</head>", f"<style>{css}</style></head>")

    return Response(
        content=html,
        media_type="text/html",
    )
