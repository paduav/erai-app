import { useEffect, useMemo, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { api } from "../api/client";
import StudyCard from "../components/StudyCard";

const ratingOrder = [
  { key: "again", label: "Again", hotkey: "1" },
  { key: "hard", label: "Hard", hotkey: "2" },
  { key: "good", label: "Good", hotkey: "3" },
  { key: "easy", label: "Easy", hotkey: "4" }
];

function speakJapanese(card) {
  if (!window.speechSynthesis) {
    return;
  }
  const utterance = new SpeechSynthesisUtterance(card.japanese);
  utterance.lang = "ja-JP";
  window.speechSynthesis.cancel();
  window.speechSynthesis.speak(utterance);
}

export default function StudyPage() {
  const { deckId } = useParams();
  const [direction, setDirection] = useState("jp_to_en");
  const [queue, setQueue] = useState(null);
  const [loading, setLoading] = useState(true);
  const [revealed, setRevealed] = useState(false);
  const [index, setIndex] = useState(0);
  const [sessionStats, setSessionStats] = useState({ reviewed: 0, correct: 0, easy: 0, hard: 0 });
  const [error, setError] = useState("");

  async function loadQueue() {
    setLoading(true);
    setError("");
    setRevealed(false);
    setIndex(0);
    try {
      const data = await api.studyQueue(deckId, direction);
      setQueue(data);
    } catch (loadError) {
      setError(loadError.message);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadQueue();
  }, [deckId, direction]);

  const currentCard = queue?.cards[index];

  useEffect(() => {
    function onKeyDown(event) {
      if (!currentCard) {
        return;
      }

      if (event.code === "Space") {
        event.preventDefault();
        setRevealed(true);
      }

      const rating = ratingOrder.find((item) => item.hotkey === event.key);
      if (rating && revealed) {
        event.preventDefault();
        submitReview(rating.key);
      }
    }

    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, [currentCard, revealed]);

  async function submitReview(rating) {
    if (!currentCard) {
      return;
    }

    try {
      setError("");
      await api.reviewCard({
        card_id: currentCard.id,
        rating,
        direction
      });

      setSessionStats((stats) => ({
        reviewed: stats.reviewed + 1,
        correct: stats.correct + (rating === "good" || rating === "easy" ? 1 : 0),
        easy: stats.easy + (rating === "easy" ? 1 : 0),
        hard: stats.hard + (rating === "hard" ? 1 : 0)
      }));
      setRevealed(false);
      setIndex((current) => current + 1);
    } catch (reviewError) {
      setError(reviewError.message);
    }
  }

  const accuracy = useMemo(() => {
    if (!sessionStats.reviewed) {
      return 0;
    }
    return Math.round((sessionStats.correct / sessionStats.reviewed) * 100);
  }, [sessionStats]);

  if (loading) {
    return <div className="page-shell centered">Loading study queue...</div>;
  }

  if (error) {
    return <div className="page-shell centered error-text">{error}</div>;
  }

  return (
    <div className="page-shell">
      <section className="study-header">
        <div>
          <p className="eyebrow">Study session</p>
          <h2>{queue?.deck_title}</h2>
          <p>{queue?.due_count} cards are due right now.</p>
        </div>
        <div className="study-toolbar">
          <button
            className="ghost-button"
            onClick={() => setDirection((current) => (current === "jp_to_en" ? "en_to_jp" : "jp_to_en"))}
            type="button"
          >
            Switch to {direction === "jp_to_en" ? "EN → JP" : "JP → EN"}
          </button>
          <Link className="ghost-button" to="/">
            Back to dashboard
          </Link>
        </div>
      </section>

      <section className="study-layout">
        <aside className="content-card session-sidebar">
          <h3>Session stats</h3>
          <div className="session-stats">
            <div>
              <span>Reviewed</span>
              <strong>{sessionStats.reviewed}</strong>
            </div>
            <div>
              <span>Accuracy</span>
              <strong>{accuracy}%</strong>
            </div>
            <div>
              <span>Easy marks</span>
              <strong>{sessionStats.easy}</strong>
            </div>
            <div>
              <span>Hard marks</span>
              <strong>{sessionStats.hard}</strong>
            </div>
          </div>
          <p className="shortcut-note">Press Space to flip. Use 1, 2, 3, 4 for Again, Hard, Good, Easy.</p>
        </aside>

        <div className="study-main">
          {currentCard ? (
            <>
              <StudyCard
                card={currentCard}
                direction={direction}
                revealed={revealed}
                onReveal={() => setRevealed(true)}
                onSpeak={() => speakJapanese(currentCard)}
              />

              <div className="rating-row">
                {ratingOrder.map((rating) => (
                  <button
                    className="rating-button"
                    disabled={!revealed}
                    key={rating.key}
                    onClick={() => submitReview(rating.key)}
                    type="button"
                  >
                    <span>{rating.label}</span>
                    <small>{rating.hotkey}</small>
                  </button>
                ))}
              </div>
            </>
          ) : (
            <section className="content-card session-summary">
              <p className="eyebrow">Session complete</p>
              <h3>You cleared the current queue.</h3>
              <p>
                Reviewed {sessionStats.reviewed} cards with {accuracy}% accuracy. Come back later for new due cards or
                switch decks now.
              </p>
              <div className="inline-actions">
                <button className="primary-button inline-button" onClick={loadQueue} type="button">
                  Refresh queue
                </button>
                <Link className="ghost-button" to="/">
                  Return home
                </Link>
              </div>
            </section>
          )}
        </div>
      </section>
    </div>
  );
}
