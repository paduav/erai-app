from __future__ import annotations

from datetime import date, timedelta

from fastapi import APIRouter, Depends
from sqlalchemy import and_, func, or_, select
from sqlalchemy.orm import Session

from app.api.decks import compute_deck_summary
from app.core.database import get_db
from app.dependencies import get_current_user
from app.models import Card, Deck, ReviewState, StudyEvent, User
from app.schemas import DashboardOverview, DashboardResponse


router = APIRouter(prefix="/dashboard", tags=["dashboard"])


def calculate_streak(dates: list[date]) -> int:
    date_set = set(dates)
    streak = 0
    cursor = date.today()
    while cursor in date_set:
        streak += 1
        cursor -= timedelta(days=1)
    return streak


@router.get("", response_model=DashboardResponse)
def get_dashboard(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> DashboardResponse:
    decks = db.scalars(
        select(Deck).where(or_(Deck.is_public.is_(True), Deck.owner_id == current_user.id)).order_by(Deck.title.asc())
    ).all()
    summaries = [compute_deck_summary(db, deck, current_user) for deck in decks]

    cards_learned = (
        db.scalar(
            select(func.count(ReviewState.id)).where(ReviewState.user_id == current_user.id, ReviewState.repetitions > 0)
        )
        or 0
    )
    due_today = (
        db.scalar(
            select(func.count(Card.id))
            .select_from(Card)
            .join(Deck, Deck.id == Card.deck_id)
            .outerjoin(
                ReviewState,
                and_(ReviewState.card_id == Card.id, ReviewState.user_id == current_user.id),
            )
            .where(or_(Deck.is_public.is_(True), Deck.owner_id == current_user.id))
            .where(or_(ReviewState.next_review_at.is_(None), ReviewState.next_review_at <= func.datetime("now")))
        )
        or 0
    )

    total_reviews = db.scalar(select(func.count(StudyEvent.id)).where(StudyEvent.user_id == current_user.id)) or 0
    correct_reviews = (
        db.scalar(select(func.count(StudyEvent.id)).where(StudyEvent.user_id == current_user.id, StudyEvent.correct.is_(True)))
        or 0
    )
    accuracy = round((correct_reviews / total_reviews) * 100, 1) if total_reviews else 0.0

    review_dates = db.scalars(
        select(func.date(StudyEvent.created_at)).where(StudyEvent.user_id == current_user.id).distinct()
    ).all()
    streak = calculate_streak([date.fromisoformat(item) for item in review_dates if item])

    reviews_today = (
        db.scalar(
            select(func.count(StudyEvent.id)).where(
                StudyEvent.user_id == current_user.id,
                func.date(StudyEvent.created_at) == func.date("now"),
            )
        )
        or 0
    )

    difficulty_paths: dict[str, list] = {"Beginner": [], "Intermediate": [], "Advanced": []}
    jlpt_paths: dict[str, list] = {"N5": [], "N4": [], "N3": [], "N2": [], "N1": []}
    custom_decks = []

    for summary in summaries:
        if summary.is_public and summary.difficulty in difficulty_paths:
            difficulty_paths[summary.difficulty].append(summary)
        if summary.is_public and summary.jlpt_level in jlpt_paths:
            jlpt_paths[summary.jlpt_level].append(summary)
        if not summary.is_public:
            custom_decks.append(summary)

    return DashboardResponse(
        overview=DashboardOverview(
            cards_learned=cards_learned,
            due_today=due_today,
            accuracy_percent=accuracy,
            daily_streak=streak,
            reviews_today=reviews_today,
        ),
        difficulty_paths=difficulty_paths,
        jlpt_paths=jlpt_paths,
        custom_decks=custom_decks,
    )
