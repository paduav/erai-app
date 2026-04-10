from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta

from app.schemas import Rating


@dataclass
class SRSResult:
    ease_factor: float
    interval_days: float
    repetitions: int
    lapses: int
    next_review_at: datetime


MIN_EASE = 1.3


def schedule_review(
    rating: Rating,
    ease_factor: float,
    interval_days: float,
    repetitions: int,
    lapses: int,
    now: datetime | None = None,
) -> SRSResult:
    now = now or datetime.utcnow()
    ef = ease_factor or 2.5
    interval = interval_days or 0.0
    reps = repetitions or 0
    lapse_count = lapses or 0

    if reps == 0:
        if rating == "again":
            interval = 0.04
            ef = max(MIN_EASE, ef - 0.2)
            lapse_count += 1
        elif rating == "hard":
            interval = 0.2
            ef = max(MIN_EASE, ef - 0.15)
            reps = 1
        elif rating == "good":
            interval = 1.0
            reps = 1
        else:
            interval = 3.0
            ef += 0.15
            reps = 1
    else:
        if rating == "again":
            interval = max(0.04, interval * 0.2)
            ef = max(MIN_EASE, ef - 0.2)
            reps = 0
            lapse_count += 1
        elif rating == "hard":
            interval = max(interval + 0.5, interval * 1.2)
            ef = max(MIN_EASE, ef - 0.15)
            reps += 1
        elif rating == "good":
            interval = max(interval + 1.0, interval * ef)
            reps += 1
        else:
            interval = max(interval + 2.0, interval * ef * 1.3)
            ef += 0.15
            reps += 1

    interval = round(interval, 2)
    next_review_at = now + timedelta(days=interval)
    return SRSResult(
        ease_factor=round(ef, 2),
        interval_days=interval,
        repetitions=reps,
        lapses=lapse_count,
        next_review_at=next_review_at,
    )
