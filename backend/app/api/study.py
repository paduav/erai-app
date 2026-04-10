from __future__ import annotations

from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import and_, func, or_, select
from sqlalchemy.orm import Session, selectinload

from app.core.database import get_db
from app.dependencies import get_current_user
from app.models import Card, Deck, ReviewState, StudyEvent, User
from app.schemas import ReviewRequest, ReviewResult, StudyCard, StudyDirection, StudyQueueResponse
from app.services.srs import schedule_review


router = APIRouter(prefix="/study", tags=["study"])


def get_accessible_deck(db: Session, deck_id: int, user: User) -> Deck:
    deck = db.get(Deck, deck_id)
    if not deck:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Deck not found")
    if not deck.is_public and deck.owner_id != user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You do not have access to this deck")
    return deck


@router.get("/queue/{deck_id}", response_model=StudyQueueResponse)
def study_queue(
    deck_id: int,
    direction: StudyDirection = "jp_to_en",
    limit: int = 20,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> StudyQueueResponse:
    deck = get_accessible_deck(db, deck_id, current_user)

    rows = db.execute(
        select(Card, ReviewState)
        .select_from(Card)
        .outerjoin(
            ReviewState,
            and_(ReviewState.card_id == Card.id, ReviewState.user_id == current_user.id),
        )
        .options(selectinload(Card.tags))
        .where(Card.deck_id == deck.id)
        .where(or_(ReviewState.next_review_at.is_(None), ReviewState.next_review_at <= func.datetime("now")))
        .order_by(ReviewState.next_review_at.asc().nullsfirst(), Card.id.asc())
        .limit(limit)
    ).all()

    cards = [
        StudyCard(
            id=card.id,
            deck_id=card.deck_id,
            japanese=card.japanese,
            english=card.english,
            reading=card.reading,
            example_sentence=card.example_sentence,
            tags=[tag.name for tag in card.tags],
            ease_factor=review_state.ease_factor if review_state else 2.5,
            interval_days=review_state.interval_days if review_state else 0.0,
            due_at=review_state.next_review_at if review_state else None,
        )
        for card, review_state in rows
    ]

    due_count = (
        db.scalar(
            select(func.count(Card.id))
            .select_from(Card)
            .outerjoin(
                ReviewState,
                and_(ReviewState.card_id == Card.id, ReviewState.user_id == current_user.id),
            )
            .where(Card.deck_id == deck.id)
            .where(or_(ReviewState.next_review_at.is_(None), ReviewState.next_review_at <= func.datetime("now")))
        )
        or 0
    )

    return StudyQueueResponse(deck_title=deck.title, direction=direction, due_count=due_count, cards=cards)


@router.post("/review", response_model=ReviewResult)
def review_card(
    payload: ReviewRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> ReviewResult:
    card = db.get(Card, payload.card_id)
    if not card:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Card not found")

    deck = get_accessible_deck(db, card.deck_id, current_user)
    review_state = db.scalar(
        select(ReviewState).where(ReviewState.user_id == current_user.id, ReviewState.card_id == card.id)
    )
    if not review_state:
        review_state = ReviewState(user_id=current_user.id, card_id=card.id)
        db.add(review_state)
        db.flush()

    now = datetime.utcnow()
    result = schedule_review(
        rating=payload.rating,
        ease_factor=review_state.ease_factor,
        interval_days=review_state.interval_days,
        repetitions=review_state.repetitions,
        lapses=review_state.lapses,
        now=now,
    )

    review_state.ease_factor = result.ease_factor
    review_state.interval_days = result.interval_days
    review_state.repetitions = result.repetitions
    review_state.lapses = result.lapses
    review_state.last_reviewed_at = now
    review_state.last_rating = payload.rating
    review_state.next_review_at = result.next_review_at

    event = StudyEvent(
        user_id=current_user.id,
        card_id=card.id,
        deck_id=deck.id,
        rating=payload.rating,
        direction=payload.direction,
        correct=payload.rating in {"good", "easy"},
    )
    db.add(event)
    db.commit()

    return ReviewResult(
        card_id=card.id,
        rating=payload.rating,
        ease_factor=result.ease_factor,
        interval_days=result.interval_days,
        next_review_at=result.next_review_at,
        repetitions=result.repetitions,
        lapses=result.lapses,
    )
