import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api } from "../api/client";

function OverviewCard({ label, value, hint }) {
  return (
    <article className="metric-card">
      <p>{label}</p>
      <strong>{value}</strong>
      <span>{hint}</span>
    </article>
  );
}

function DeckListSection({ title, items }) {
  return (
    <section className="content-card">
      <div className="section-heading">
        <h2>{title}</h2>
        <span>{items.length} decks</span>
      </div>
      <div className="deck-grid">
        {items.map((deck) => (
          <article className="deck-card" key={deck.id}>
            <div className="deck-card-header">
              <div>
                <p className="eyebrow">
                  {deck.difficulty} • {deck.jlpt_level}
                </p>
                <h3>{deck.title}</h3>
              </div>
              <span className="pill">{deck.due_today} due</span>
            </div>
            <p>{deck.description}</p>
            <div className="deck-progress">
              <span>{deck.learned_cards} learned</span>
              <span>{deck.total_cards} total</span>
              <span>{deck.accuracy_percent}% accuracy</span>
            </div>
            <Link className="primary-button inline-button" to={`/study/${deck.id}`}>
              Study now
            </Link>
          </article>
        ))}
        {!items.length ? <p className="empty-state">Nothing here yet.</p> : null}
      </div>
    </section>
  );
}

export default function DashboardPage() {
  const [dashboard, setDashboard] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    let active = true;
    async function loadDashboard() {
      try {
        const data = await api.dashboard();
        if (active) {
          setDashboard(data);
        }
      } catch (loadError) {
        if (active) {
          setError(loadError.message);
        }
      } finally {
        if (active) {
          setLoading(false);
        }
      }
    }

    loadDashboard();
    return () => {
      active = false;
    };
  }, []);

  if (loading) {
    return <div className="page-shell centered">Loading dashboard...</div>;
  }

  if (error) {
    return <div className="page-shell centered error-text">{error}</div>;
  }

  return (
    <div className="page-shell">
      <section className="hero-banner">
        <div>
          <p className="eyebrow">Today&apos;s focus</p>
          <h2>Study what is due, keep the streak alive, and let the intervals stretch naturally.</h2>
        </div>
        <Link className="primary-button inline-button" to="/decks">
          Build a custom deck
        </Link>
      </section>

      <section className="metrics-grid">
        <OverviewCard label="Cards learned" value={dashboard.overview.cards_learned} hint="Reviewed successfully at least once" />
        <OverviewCard label="Due today" value={dashboard.overview.due_today} hint="Ready for focused review" />
        <OverviewCard label="Accuracy" value={`${dashboard.overview.accuracy_percent}%`} hint="Across all study sessions" />
        <OverviewCard label="Daily streak" value={dashboard.overview.daily_streak} hint={`${dashboard.overview.reviews_today} reviews completed today`} />
      </section>

      <DeckListSection title="Beginner to Advanced" items={Object.values(dashboard.difficulty_paths).flat()} />
      <DeckListSection title="JLPT Paths" items={Object.values(dashboard.jlpt_paths).flat()} />
      <DeckListSection title="Your Custom Decks" items={dashboard.custom_decks} />
    </div>
  );
}
