"""
Database models for Research Cell.
Dossiers, topics, chat sessions, and intelligence records.
"""

from datetime import datetime
from typing import Optional

from sqlalchemy import ForeignKey, Text, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    """Base class for all models."""
    pass


class Topic(Base):
    """Topic/category for organizing dossiers."""

    __tablename__ = "topics"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(unique=True, index=True)
    parent_id: Mapped[Optional[int]] = mapped_column(ForeignKey("topics.id"), nullable=True)
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())

    # Relationships
    parent: Mapped[Optional["Topic"]] = relationship("Topic", remote_side=[id], backref="children")
    briefs: Mapped[list["Brief"]] = relationship("Brief", back_populates="topic")

    def __repr__(self) -> str:
        return f"<Topic(id={self.id}, name='{self.name}')>"


class Brief(Base):
    """Intelligence dossier produced by The Cell."""

    __tablename__ = "briefs"

    id: Mapped[int] = mapped_column(primary_key=True)
    topic_id: Mapped[Optional[int]] = mapped_column(ForeignKey("topics.id"), nullable=True)
    title: Mapped[str] = mapped_column(index=True)
    classification: Mapped[str] = mapped_column(default="flash")  # flash, priority, deep-cover
    content_path: Mapped[str] = mapped_column()  # Path to markdown file
    sources_path: Mapped[Optional[str]] = mapped_column(nullable=True)  # Path to sources.json
    verification_path: Mapped[Optional[str]] = mapped_column(nullable=True)  # Path to verification.json
    status: Mapped[str] = mapped_column(default="complete")  # in_progress, complete, failed
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())
    updated_at: Mapped[Optional[datetime]] = mapped_column(onupdate=func.now(), nullable=True)

    # Relationships
    topic: Mapped[Optional["Topic"]] = relationship("Topic", back_populates="briefs")
    chat_sessions: Mapped[list["ChatSession"]] = relationship("ChatSession", back_populates="brief")

    def __repr__(self) -> str:
        return f"<Brief(id={self.id}, title='{self.title}', classification='{self.classification}')>"


class ChatSession(Base):
    """Console session with The Cell."""

    __tablename__ = "chat_sessions"

    id: Mapped[int] = mapped_column(primary_key=True)
    brief_id: Mapped[Optional[int]] = mapped_column(ForeignKey("briefs.id"), nullable=True)
    status: Mapped[str] = mapped_column(default="active")  # active, completed, abandoned
    started_at: Mapped[datetime] = mapped_column(server_default=func.now())
    completed_at: Mapped[Optional[datetime]] = mapped_column(nullable=True)

    # Relationships
    brief: Mapped[Optional["Brief"]] = relationship("Brief", back_populates="chat_sessions")
    messages: Mapped[list["ChatMessage"]] = relationship(
        "ChatMessage", back_populates="session", order_by="ChatMessage.created_at"
    )

    def __repr__(self) -> str:
        return f"<ChatSession(id={self.id}, status='{self.status}')>"


class ChatMessage(Base):
    """Individual message in a console session."""

    __tablename__ = "chat_messages"

    id: Mapped[int] = mapped_column(primary_key=True)
    session_id: Mapped[int] = mapped_column(ForeignKey("chat_sessions.id"))
    role: Mapped[str] = mapped_column()  # user, assistant, system
    content: Mapped[str] = mapped_column(Text)
    operative: Mapped[Optional[str]] = mapped_column(nullable=True)  # HANDLER, INTAKE, SCOUT, etc.
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())

    # Relationships
    session: Mapped["ChatSession"] = relationship("ChatSession", back_populates="messages")

    def __repr__(self) -> str:
        return f"<ChatMessage(id={self.id}, role='{self.role}', operative='{self.operative}')>"
