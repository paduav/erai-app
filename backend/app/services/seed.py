from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Card, Deck


PREBUILT_DECKS = [
    {
        "title": "Hiragana Essentials",
        "description": "Starter vocabulary for first-time learners.",
        "difficulty": "Beginner",
        "jlpt_level": "N5",
        "cards": [
            {"japanese": "猫", "english": "cat", "reading": "ねこ", "example_sentence": "猫が好きです。"},
            {"japanese": "水", "english": "water", "reading": "みず", "example_sentence": "水を飲みます。"},
            {"japanese": "学校", "english": "school", "reading": "がっこう", "example_sentence": "学校へ行きます。"},
            {"japanese": "食べる", "english": "to eat", "reading": "たべる", "example_sentence": "寿司を食べる。"},
        ],
    },
    {
        "title": "Everyday N5 Verbs",
        "description": "Useful daily verbs for survival Japanese.",
        "difficulty": "Beginner",
        "jlpt_level": "N5",
        "cards": [
            {"japanese": "行く", "english": "to go", "reading": "いく", "example_sentence": "駅に行く。"},
            {"japanese": "見る", "english": "to see", "reading": "みる", "example_sentence": "映画を見る。"},
            {"japanese": "話す", "english": "to speak", "reading": "はなす", "example_sentence": "日本語を話す。"},
            {"japanese": "読む", "english": "to read", "reading": "よむ", "example_sentence": "本を読む。"},
        ],
    },
    {
        "title": "Daily N4 Conversations",
        "description": "Common expressions for daily conversation.",
        "difficulty": "Intermediate",
        "jlpt_level": "N4",
        "cards": [
            {"japanese": "遅れる", "english": "to be late", "reading": "おくれる", "example_sentence": "会議に遅れました。"},
            {"japanese": "約束", "english": "promise; appointment", "reading": "やくそく", "example_sentence": "友だちと約束があります。"},
            {"japanese": "手伝う", "english": "to help", "reading": "てつだう", "example_sentence": "母を手伝います。"},
            {"japanese": "必要", "english": "necessary", "reading": "ひつよう", "example_sentence": "パスポートが必要です。"},
        ],
    },
    {
        "title": "Core N3 Grammar Phrases",
        "description": "Bridge into intermediate grammar and nuance.",
        "difficulty": "Intermediate",
        "jlpt_level": "N3",
        "cards": [
            {"japanese": "〜ようにする", "english": "to make an effort to", "reading": None, "example_sentence": "毎日復習するようにしています。"},
            {"japanese": "慣れる", "english": "to get used to", "reading": "なれる", "example_sentence": "新しい仕事に慣れてきた。"},
            {"japanese": "〜ことにする", "english": "to decide to", "reading": None, "example_sentence": "来年日本へ行くことにした。"},
            {"japanese": "増える", "english": "to increase", "reading": "ふえる", "example_sentence": "語彙が増えた。"},
        ],
    },
    {
        "title": "Advanced N2 Nuance",
        "description": "Subtle expressions for reading and discussion.",
        "difficulty": "Advanced",
        "jlpt_level": "N2",
        "cards": [
            {"japanese": "きっかけ", "english": "trigger; opportunity", "reading": None, "example_sentence": "留学が勉強のきっかけになった。"},
            {"japanese": "あいまい", "english": "ambiguous", "reading": None, "example_sentence": "あいまいな返事をした。"},
            {"japanese": "見直す", "english": "to review; reconsider", "reading": "みなおす", "example_sentence": "計画を見直す必要がある。"},
            {"japanese": "省略", "english": "omission; abbreviation", "reading": "しょうりゃく", "example_sentence": "主語はよく省略される。"},
        ],
    },
    {
        "title": "Formal N1 Expressions",
        "description": "High-level vocabulary for essays and formal writing.",
        "difficulty": "Advanced",
        "jlpt_level": "N1",
        "cards": [
            {"japanese": "顕著", "english": "remarkable; notable", "reading": "けんちょ", "example_sentence": "顕著な成果が見られた。"},
            {"japanese": "懸念", "english": "concern", "reading": "けねん", "example_sentence": "安全面への懸念がある。"},
            {"japanese": "促進", "english": "promotion; acceleration", "reading": "そくしん", "example_sentence": "国際交流を促進する。"},
            {"japanese": "妥当", "english": "valid; appropriate", "reading": "だとう", "example_sentence": "妥当な判断だと思う。"},
        ],
    },
]


def seed_prebuilt_decks(db: Session) -> None:
    existing = db.scalar(select(Deck.id).where(Deck.is_public.is_(True)).limit(1))
    if existing:
        return

    for deck_data in PREBUILT_DECKS:
        deck = Deck(
            title=deck_data["title"],
            description=deck_data["description"],
            is_public=True,
            difficulty=deck_data["difficulty"],
            jlpt_level=deck_data["jlpt_level"],
        )
        db.add(deck)
        db.flush()
        for card_data in deck_data["cards"]:
            db.add(Card(deck_id=deck.id, **card_data))
    db.commit()
