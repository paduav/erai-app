from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import and_, func, or_, select
from sqlalchemy.orm import Session, selectinload

from app.core.database import get_db
from app.dependencies import get_current_user
from app.models import Card, Deck, ReviewState, StudyEvent, Tag, User
from app.schemas import CardCreate, CardRead, CardUpdate, DeckCreate, DeckRead, DeckSummary, DeckUpdate


router = APIRouter(tags=["decks"])


def upsert_tags(db: Session, user: User, names: list[str]) -> list[Tag]:
    normalized = sorted({name.strip().lower() for name in names if name.strip()})
    tags: list[Tag] = []
    for name in normalized:
        tag = db.scalar(select(Tag).where(Tag.owner_id == user.id, Tag.name == name))
        if not tag:
            tag = Tag(owner_id=user.id, name=name)
            db.add(tag)
            db.flush()
        tags.append(tag)
    return tags


def card_to_schema(card: Card) -> CardRead:
    return CardRead(
        id=card.id,
        japanese=card.japanese,
        english=card.english,
        reading=card.reading,
        example_sentence=card.example_sentence,
        notes=card.notes,
        audio_hint=card.audio_hint,
        tags=[tag.name for tag in card.tags],
    )


def compute_deck_summary(db: Session, deck: Deck, user: User) -> DeckSummary:
    total_cards = db.scalar(select(func.count(Card.id)).where(Card.deck_id == deck.id)) or 0
    learned_cards = (
        db.scalar(
            select(func.count(ReviewState.id)).where(
                ReviewState.user_id == user.id,
                ReviewState.card_id.in_(select(Card.id).where(Card.deck_id == deck.id)),
                ReviewState.repetitions > 0,
            )
        )
        or 0
    )
    due_today = (
        db.scalar(
            select(func.count(Card.id))
            .select_from(Card)
            .outerjoin(
                ReviewState,
                and_(ReviewState.card_id == Card.id, ReviewState.user_id == user.id),
            )
            .where(Card.deck_id == deck.id)
            .where(or_(ReviewState.next_review_at.is_(None), ReviewState.next_review_at <= func.datetime("now")))
        )
        or 0
    )
    total_reviews = db.scalar(select(func.count(StudyEvent.id)).where(StudyEvent.user_id == user.id, StudyEvent.deck_id == deck.id)) or 0
    correct_reviews = (
        db.scalar(
            select(func.count(StudyEvent.id)).where(
                StudyEvent.user_id == user.id,
                StudyEvent.deck_id == deck.id,
                StudyEvent.correct.is_(True),
            )
        )
        or 0
    )
    accuracy = round((correct_reviews / total_reviews) * 100, 1) if total_reviews else 0.0

    return DeckSummary(
        id=deck.id,
        title=deck.title,
        description=deck.description,
        difficulty=deck.difficulty,
        jlpt_level=deck.jlpt_level,
        is_public=deck.is_public,
        total_cards=total_cards,
        learned_cards=learned_cards,
        due_today=due_today,
        accuracy_percent=accuracy,
    )


def require_deck_access(deck: Deck | None, user: User) -> Deck:
    if not deck:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Deck not found")
    if not deck.is_public and deck.owner_id != user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You do not have access to this deck")
    return deck


def require_deck_owner(deck: Deck | None, user: User) -> Deck:
    deck = require_deck_access(deck, user)
    if deck.is_public or deck.owner_id != user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only custom decks can be edited")
    return deck


@router.get("/decks", response_model=list[DeckSummary])
def list_decks(
    scope: str = "all",
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[DeckSummary]:
    query = select(Deck).order_by(Deck.is_public.desc(), Deck.title.asc())
    if scope == "custom":
        query = query.where(Deck.owner_id == current_user.id, Deck.is_public.is_(False))
    elif scope == "public":
        query = query.where(Deck.is_public.is_(True))
    else:
        query = query.where(or_(Deck.is_public.is_(True), Deck.owner_id == current_user.id))

    decks = db.scalars(query).all()
    return [compute_deck_summary(db, deck, current_user) for deck in decks]


@router.post("/decks", response_model=DeckRead, status_code=status.HTTP_201_CREATED)
def create_deck(
    payload: DeckCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> DeckRead:
    deck = Deck(
        title=payload.title.strip(),
        description=payload.description.strip(),
        owner_id=current_user.id,
        is_public=False,
        difficulty=payload.difficulty,
        jlpt_level=payload.jlpt_level,
    )
    db.add(deck)
    db.commit()
    db.refresh(deck)
    summary = compute_deck_summary(db, deck, current_user)
    return DeckRead(**summary.model_dump(), cards=[])


@router.get("/decks/{deck_id}", response_model=DeckRead)
def get_deck(
    deck_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> DeckRead:
    deck = db.scalar(select(Deck).where(Deck.id == deck_id).options(selectinload(Deck.cards).selectinload(Card.tags)))
    deck = require_deck_access(deck, current_user)
    summary = compute_deck_summary(db, deck, current_user)
    cards = [card_to_schema(card) for card in deck.cards]
    return DeckRead(**summary.model_dump(), cards=cards)


@router.put("/decks/{deck_id}", response_model=DeckRead)
def update_deck(
    deck_id: int,
    payload: DeckUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> DeckRead:
    deck = require_deck_owner(db.get(Deck, deck_id), current_user)
    deck.title = payload.title.strip()
    deck.description = payload.description.strip()
    deck.difficulty = payload.difficulty
    deck.jlpt_level = payload.jlpt_level
    db.commit()
    db.refresh(deck)
    summary = compute_deck_summary(db, deck, current_user)
    cards = [card_to_schema(card) for card in deck.cards]
    return DeckRead(**summary.model_dump(), cards=cards)


@router.delete("/decks/{deck_id}")
def delete_deck(
    deck_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> dict[str, str]:
    deck = require_deck_owner(db.get(Deck, deck_id), current_user)
    db.delete(deck)
    db.commit()
    return {"status": "deleted"}


@router.post("/decks/{deck_id}/cards", response_model=CardRead, status_code=status.HTTP_201_CREATED)
def create_card(
    deck_id: int,
    payload: CardCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> CardRead:
    deck = require_deck_owner(db.get(Deck, deck_id), current_user)
    card = Card(
        deck_id=deck.id,
        japanese=payload.japanese.strip(),
        english=payload.english.strip(),
        reading=(payload.reading or "").strip() or None,
        example_sentence=(payload.example_sentence or "").strip() or None,
        notes=(payload.notes or "").strip(),
        audio_hint=(payload.audio_hint or "").strip() or None,
    )
    card.tags = upsert_tags(db, current_user, payload.tags)
    db.add(card)
    db.commit()
    db.refresh(card)
    return card_to_schema(card)


@router.put("/cards/{card_id}", response_model=CardRead)
def update_card(
    card_id: int,
    payload: CardUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> CardRead:
    card = db.scalar(select(Card).where(Card.id == card_id).options(selectinload(Card.tags), selectinload(Card.deck)))
    if not card:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Card not found")
    require_deck_owner(card.deck, current_user)
    card.japanese = payload.japanese.strip()
    card.english = payload.english.strip()
    card.reading = (payload.reading or "").strip() or None
    card.example_sentence = (payload.example_sentence or "").strip() or None
    card.notes = (payload.notes or "").strip()
    card.audio_hint = (payload.audio_hint or "").strip() or None
    card.tags = upsert_tags(db, current_user, payload.tags)
    db.commit()
    db.refresh(card)
    return card_to_schema(card)


@router.delete("/cards/{card_id}")
def delete_card(
    card_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> dict[str, str]:
    card = db.scalar(select(Card).where(Card.id == card_id).options(selectinload(Card.deck)))
    if not card:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Card not found")
    require_deck_owner(card.deck, current_user)
    db.delete(card)
    db.commit()
    return {"status": "deleted"}
