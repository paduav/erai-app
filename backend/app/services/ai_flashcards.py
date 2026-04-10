from __future__ import annotations

from pydantic import BaseModel, Field
from openai import OpenAI

from app.core.config import get_settings
from app.schemas import GenerateCardsResponse, GeneratedCardInput


settings = get_settings()


class GeneratedCardModel(BaseModel):
    japanese: str
    english: str
    reading: str | None = None
    example_sentence: str | None = None
    notes: str | None = ""
    tags: list[str] = Field(default_factory=list)


class GeneratedDeckModel(BaseModel):
    title: str
    summary: str
    cards: list[GeneratedCardModel]


def generate_cards_from_text(source_text: str, title_hint: str | None = None) -> GenerateCardsResponse:
    if not settings.openai_api_key:
        raise RuntimeError("OpenAI API key is not configured on the server")

    client = OpenAI(api_key=settings.openai_api_key)
    prompt = (
        "You create Japanese learning flashcards for spaced repetition.\n"
        "Read the source text and extract the most useful Japanese vocabulary or phrases for study.\n"
        "Return 8 to 12 cards unless the source is too short.\n"
        "If the source text is English notes about Japanese, infer the best Japanese expressions.\n"
        "Every card must have natural Japanese, concise English, optional kana reading, and one example sentence."
    )

    response = client.responses.parse(
        model=settings.openai_model,
        input=[
            {"role": "system", "content": prompt},
            {
                "role": "user",
                "content": (
                    f"Deck title hint: {title_hint or 'Auto-generated Japanese deck'}\n\n"
                    "Generate JSON flashcards from this source material:\n"
                    f"{source_text[:14000]}"
                ),
            },
        ],
        text_format=GeneratedDeckModel,
    )

    parsed: GeneratedDeckModel = response.output_parsed
    return GenerateCardsResponse(
        title=parsed.title,
        summary=parsed.summary,
        cards=[GeneratedCardInput(**card.model_dump()) for card in parsed.cards],
    )
