from __future__ import annotations

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.api.decks import card_to_schema
from app.core.config import get_settings
from app.core.database import get_db
from app.dependencies import get_current_user
from app.models import Deck, User
from app.schemas import AIStatusResponse, CardRead, GenerateCardsResponse, SaveGeneratedCardsRequest
from app.services.ai_flashcards import generate_cards_from_text
from app.services.text_extraction import extract_text_from_upload


router = APIRouter(prefix="/ai", tags=["ai"])
settings = get_settings()


@router.get("/status", response_model=AIStatusResponse)
def ai_status() -> AIStatusResponse:
    return AIStatusResponse(enabled=bool(settings.openai_api_key), model=settings.openai_model if settings.openai_api_key else None)


@router.post("/generate", response_model=GenerateCardsResponse)
async def generate_cards(
    text: str | None = Form(default=None),
    title_hint: str | None = Form(default=None),
    file: UploadFile | None = File(default=None),
    current_user: User = Depends(get_current_user),
) -> GenerateCardsResponse:
    _ = current_user
    source = (text or "").strip()
    if file:
        uploaded_text = await extract_text_from_upload(file)
        source = f"{source}\n\n{uploaded_text}".strip()

    if not source:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Provide text or upload a file")

    try:
        return generate_cards_from_text(source_text=source, title_hint=title_hint)
    except RuntimeError as exc:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=f"Card generation failed: {exc}") from exc


@router.post("/save", response_model=list[CardRead], status_code=status.HTTP_201_CREATED)
def save_generated_cards(
    payload: SaveGeneratedCardsRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[CardRead]:
    if not payload.cards:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="No cards to save")

    if payload.deck_id:
        deck = db.get(Deck, payload.deck_id)
        if not deck or deck.owner_id != current_user.id or deck.is_public:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Custom deck not found")
    else:
        if not payload.deck_name:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Deck name is required for a new deck")
        deck = Deck(
            title=payload.deck_name.strip(),
            description=payload.description.strip(),
            owner_id=current_user.id,
            difficulty=payload.difficulty,
            jlpt_level=payload.jlpt_level,
            is_public=False,
        )
        db.add(deck)
        db.flush()

    from app.api.decks import upsert_tags
    from app.models import Card

    saved_cards = []
    for card_payload in payload.cards:
        card = Card(
            deck_id=deck.id,
            japanese=card_payload.japanese.strip(),
            english=card_payload.english.strip(),
            reading=(card_payload.reading or "").strip() or None,
            example_sentence=(card_payload.example_sentence or "").strip() or None,
            notes=(card_payload.notes or "").strip(),
        )
        card.tags = upsert_tags(db, current_user, card_payload.tags)
        db.add(card)
        saved_cards.append(card)

    db.commit()
    for card in saved_cards:
        db.refresh(card)
    return [card_to_schema(card) for card in saved_cards]
