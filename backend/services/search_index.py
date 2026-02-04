"""
Full-Text Search Service using SQLite FTS5.
Provides fast search across all dossiers in the Archive.
"""

from pathlib import Path
from typing import Optional
import sqlite3

from config import settings


class SearchIndex:
    """FTS5-based search index for dossiers."""

    def __init__(self):
        # Use a separate database for FTS to avoid async issues
        db_path = Path(settings.briefs_path).parent / "search_index.db"
        self.db_path = str(db_path)
        self._init_index()

    def _init_index(self) -> None:
        """Initialize the FTS5 index table."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # Create FTS5 virtual table
        cursor.execute("""
            CREATE VIRTUAL TABLE IF NOT EXISTS briefs_fts USING fts5(
                brief_id,
                title,
                content,
                topic,
                classification,
                tokenize='porter unicode61'
            )
        """)

        conn.commit()
        conn.close()

    def index_brief(
        self,
        brief_id: int,
        title: str,
        content: str,
        topic: Optional[str] = None,
        classification: str = "flash",
    ) -> None:
        """Add or update a dossier in the search index."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # Remove existing entry if present
        cursor.execute("DELETE FROM briefs_fts WHERE brief_id = ?", (str(brief_id),))

        # Insert new entry
        cursor.execute(
            "INSERT INTO briefs_fts (brief_id, title, content, topic, classification) VALUES (?, ?, ?, ?, ?)",
            (str(brief_id), title, content, topic or "", classification),
        )

        conn.commit()
        conn.close()

    def remove_brief(self, brief_id: int) -> None:
        """Remove a dossier from the search index."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("DELETE FROM briefs_fts WHERE brief_id = ?", (str(brief_id),))
        conn.commit()
        conn.close()

    def search(
        self,
        query: str,
        limit: int = 20,
        classification: Optional[str] = None,
    ) -> list[dict]:
        """
        Search for dossiers matching the query.

        Returns list of results with brief_id, title, snippet, and relevance score.
        """
        if not query or len(query) < 2:
            return []

        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # Build FTS5 query
        # Escape special characters and add prefix matching
        safe_query = query.replace('"', '""')
        fts_query = f'"{safe_query}"*'

        sql = """
            SELECT
                brief_id,
                title,
                snippet(briefs_fts, 2, '<mark>', '</mark>', '...', 32) as snippet,
                topic,
                classification,
                bm25(briefs_fts) as score
            FROM briefs_fts
            WHERE briefs_fts MATCH ?
        """
        params = [fts_query]

        if classification:
            sql += " AND classification = ?"
            params.append(classification)

        sql += " ORDER BY score LIMIT ?"
        params.append(limit)

        cursor.execute(sql, params)
        results = cursor.fetchall()
        conn.close()

        return [
            {
                "brief_id": int(row[0]),
                "title": row[1],
                "snippet": row[2],
                "topic": row[3] or None,
                "classification": row[4],
                "score": row[5],
            }
            for row in results
        ]

    def reindex_all(self, briefs: list[dict]) -> int:
        """Rebuild the entire search index from a list of briefs."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # Clear existing index
        cursor.execute("DELETE FROM briefs_fts")

        # Insert all briefs
        count = 0
        for brief in briefs:
            cursor.execute(
                "INSERT INTO briefs_fts (brief_id, title, content, topic, classification) VALUES (?, ?, ?, ?, ?)",
                (
                    str(brief["id"]),
                    brief["title"],
                    brief.get("content", ""),
                    brief.get("topic", ""),
                    brief.get("classification", "flash"),
                ),
            )
            count += 1

        conn.commit()
        conn.close()
        return count

    def get_stats(self) -> dict:
        """Get search index statistics."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("SELECT COUNT(*) FROM briefs_fts")
        count = cursor.fetchone()[0]

        conn.close()

        return {
            "indexed_briefs": count,
            "database_path": self.db_path,
        }
