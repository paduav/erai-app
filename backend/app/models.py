from __future__ import annotations

from datetime import datetime

from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Table,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, relationship

from app.core.database import Base


card_tags = Table(
    "card_tags",
    Base.metadata,
    Column("card_id", ForeignKey("cards.id", ondelete="CASCADE"), primary_key=True),
    Column("tag_id", ForeignKey("tags.id", ondelete="CASCADE"), primary_key=True),
)


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    name = Column(String(120), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    decks: Mapped[list["Deck"]] = relationship("Deck", back_populates="owner")
    review_states: Mapped[list["ReviewState"]] = relationship("ReviewState", back_populates="user")
    study_events: Mapped[list["StudyEvent"]] = relationship("StudyEvent", back_populates="user")
    tags: Mapped[list["Tag"]] = relationship("Tag", back_populates="owner")


class Deck(Base):
    __tablename__ = "decks"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False)
    description = Column(Text, default="", nullable=False)
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=True, index=True)
    is_public = Column(Boolean, default=False, nullable=False)
    difficulty = Column(String(32), default="Beginner", nullable=False)
    jlpt_level = Column(String(16), default="N5", nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    owner: Mapped[User | None] = relationship("User", back_populates="decks")
    cards: Mapped[list["Card"]] = relationship("Card", back_populates="deck", cascade="all, delete-orphan")


class Card(Base):
    __tablename__ = "cards"

    id = Column(Integer, primary_key=True, index=True)
    deck_id = Column(Integer, ForeignKey("decks.id", ondelete="CASCADE"), nullable=False, index=True)
    japanese = Column(String(255), nullable=False)
    english = Column(String(255), nullable=False)
    reading = Column(String(255), nullable=True)
    example_sentence = Column(Text, nullable=True)
    notes = Column(Text, default="", nullable=False)
    audio_hint = Column(String(255), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    deck: Mapped[Deck] = relationship("Deck", back_populates="cards")
    tags: Mapped[list["Tag"]] = relationship("Tag", secondary=card_tags, back_populates="cards")
    review_states: Mapped[list["ReviewState"]] = relationship("ReviewState", back_populates="card")
    study_events: Mapped[list["StudyEvent"]] = relationship("StudyEvent", back_populates="card")


class Tag(Base):
    __tablename__ = "tags"
    __table_args__ = (UniqueConstraint("owner_id", "name", name="uq_tag_owner_name"),)

    id = Column(Integer, primary_key=True, index=True)
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=True, index=True)
    name = Column(String(64), nullable=False)

    owner: Mapped[User | None] = relationship("User", back_populates="tags")
    cards: Mapped[list[Card]] = relationship("Card", secondary=card_tags, back_populates="tags")


class ReviewState(Base):
    __tablename__ = "review_states"
    __table_args__ = (UniqueConstraint("user_id", "card_id", name="uq_review_user_card"),)

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    card_id = Column(Integer, ForeignKey("cards.id", ondelete="CASCADE"), nullable=False, index=True)
    ease_factor = Column(Float, default=2.5, nullable=False)
    interval_days = Column(Float, default=0.0, nullable=False)
    repetitions = Column(Integer, default=0, nullable=False)
    lapses = Column(Integer, default=0, nullable=False)
    next_review_at = Column(DateTime, nullable=True)
    last_reviewed_at = Column(DateTime, nullable=True)
    last_rating = Column(String(16), nullable=True)

    user: Mapped[User] = relationship("User", back_populates="review_states")
    card: Mapped[Card] = relationship("Card", back_populates="review_states")


class StudyEvent(Base):
    __tablename__ = "study_events"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    card_id = Column(Integer, ForeignKey("cards.id", ondelete="CASCADE"), nullable=False, index=True)
    deck_id = Column(Integer, ForeignKey("decks.id", ondelete="CASCADE"), nullable=False, index=True)
    rating = Column(String(16), nullable=False)
    direction = Column(String(16), default="jp_to_en", nullable=False)
    correct = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    user: Mapped[User] = relationship("User", back_populates="study_events")
    card: Mapped[Card] = relationship("Card", back_populates="study_events")
