from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field


Rating = Literal["again", "hard", "good", "easy"]
StudyDirection = Literal["jp_to_en", "en_to_jp"]


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8)
    name: str = Field(min_length=2, max_length=120)


class UserRead(BaseModel):
    id: int
    email: EmailStr
    name: str

    model_config = ConfigDict(from_attributes=True)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class CardBase(BaseModel):
    japanese: str = Field(min_length=1, max_length=255)
    english: str = Field(min_length=1, max_length=255)
    reading: str | None = Field(default=None, max_length=255)
    example_sentence: str | None = None
    notes: str | None = ""
    audio_hint: str | None = None
    tags: list[str] = Field(default_factory=list)


class CardCreate(CardBase):
    pass


class CardUpdate(CardBase):
    pass


class CardRead(CardBase):
    id: int

    model_config = ConfigDict(from_attributes=True)


class DeckBase(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    description: str = ""
    difficulty: str = "Beginner"
    jlpt_level: str = "N5"


class DeckCreate(DeckBase):
    is_public: bool = False


class DeckUpdate(DeckBase):
    is_public: bool = False


class DeckSummary(BaseModel):
    id: int
    title: str
    description: str
    difficulty: str
    jlpt_level: str
    is_public: bool
    total_cards: int
    learned_cards: int
    due_today: int
    accuracy_percent: float


class DeckRead(DeckSummary):
    cards: list[CardRead]


class DashboardOverview(BaseModel):
    cards_learned: int
    due_today: int
    accuracy_percent: float
    daily_streak: int
    reviews_today: int


class DashboardResponse(BaseModel):
    overview: DashboardOverview
    difficulty_paths: dict[str, list[DeckSummary]]
    jlpt_paths: dict[str, list[DeckSummary]]
    custom_decks: list[DeckSummary]


class StudyCard(BaseModel):
    id: int
    deck_id: int
    japanese: str
    english: str
    reading: str | None
    example_sentence: str | None
    tags: list[str]
    ease_factor: float
    interval_days: float
    due_at: datetime | None


class StudyQueueResponse(BaseModel):
    deck_title: str
    direction: StudyDirection
    due_count: int
    cards: list[StudyCard]


class ReviewRequest(BaseModel):
    card_id: int
    rating: Rating
    direction: StudyDirection


class ReviewResult(BaseModel):
    card_id: int
    rating: Rating
    ease_factor: float
    interval_days: float
    next_review_at: datetime
    repetitions: int
    lapses: int


class GeneratedCardInput(BaseModel):
    japanese: str
    english: str
    reading: str | None = None
    example_sentence: str | None = None
    notes: str | None = ""
    tags: list[str] = Field(default_factory=list)


class GenerateCardsResponse(BaseModel):
    title: str
    summary: str
    cards: list[GeneratedCardInput]


class SaveGeneratedCardsRequest(BaseModel):
    deck_id: int | None = None
    deck_name: str | None = None
    description: str = ""
    difficulty: str = "Custom"
    jlpt_level: str = "Custom"
    cards: list[GeneratedCardInput]


class AIStatusResponse(BaseModel):
    enabled: bool
    model: str | None = None
