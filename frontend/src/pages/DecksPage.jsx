import { useEffect, useMemo, useState } from "react";
import { api } from "../api/client";

const emptyDeckForm = {
  title: "",
  description: "",
  difficulty: "Custom",
  jlpt_level: "Custom"
};

const emptyCardForm = {
  japanese: "",
  english: "",
  reading: "",
  example_sentence: "",
  notes: "",
  tags: ""
};

function toCardPayload(form) {
  return {
    japanese: form.japanese,
    english: form.english,
    reading: form.reading,
    example_sentence: form.example_sentence,
    notes: form.notes,
    audio_hint: null,
    tags: form.tags
      .split(",")
      .map((tag) => tag.trim())
      .filter(Boolean)
  };
}

export default function DecksPage() {
  const [deckList, setDeckList] = useState([]);
  const [selectedDeckId, setSelectedDeckId] = useState(null);
  const [selectedDeck, setSelectedDeck] = useState(null);
  const [createMode, setCreateMode] = useState(false);
  const [deckForm, setDeckForm] = useState(emptyDeckForm);
  const [cardForm, setCardForm] = useState(emptyCardForm);
  const [editingCardId, setEditingCardId] = useState(null);
  const [error, setError] = useState("");
  const [saving, setSaving] = useState(false);

  const selectedDeckSummary = useMemo(
    () => deckList.find((deck) => deck.id === selectedDeckId) || null,
    [deckList, selectedDeckId]
  );

  async function loadDeckList(nextId) {
    const decks = await api.decks("custom");
    setDeckList(decks);
    const targetId = nextId === null ? decks[0]?.id ?? null : nextId ?? selectedDeckId ?? decks[0]?.id ?? null;
    setSelectedDeckId(targetId);
    if (targetId) {
      const fullDeck = await api.deck(targetId);
      setSelectedDeck(fullDeck);
      setDeckForm({
        title: fullDeck.title,
        description: fullDeck.description,
        difficulty: fullDeck.difficulty,
        jlpt_level: fullDeck.jlpt_level
      });
      setCreateMode(false);
    } else {
      setSelectedDeck(null);
      setDeckForm(emptyDeckForm);
      setCreateMode(true);
    }
  }

  useEffect(() => {
    loadDeckList().catch((loadError) => setError(loadError.message));
  }, []);

  async function handleCreateDeck(event) {
    event.preventDefault();
    setSaving(true);
    setError("");
    try {
      const deck = await api.createDeck(deckForm);
      await loadDeckList(deck.id);
      setDeckForm(emptyDeckForm);
    } catch (saveError) {
      setError(saveError.message);
    } finally {
      setSaving(false);
    }
  }

  async function handleUpdateDeck(event) {
    event.preventDefault();
    if (!selectedDeckId) {
      return;
    }
    setSaving(true);
    setError("");
    try {
      await api.updateDeck(selectedDeckId, deckForm);
      await loadDeckList(selectedDeckId);
    } catch (saveError) {
      setError(saveError.message);
    } finally {
      setSaving(false);
    }
  }

  async function handleDeleteDeck() {
    if (!selectedDeckId) {
      return;
    }
    setSaving(true);
    setError("");
    try {
      await api.deleteDeck(selectedDeckId);
      setSelectedDeckId(null);
      setSelectedDeck(null);
      await loadDeckList(null);
    } catch (saveError) {
      setError(saveError.message);
    } finally {
      setSaving(false);
    }
  }

  async function handleSaveCard(event) {
    event.preventDefault();
    if (!selectedDeckId) {
      return;
    }
    setSaving(true);
    setError("");
    try {
      if (editingCardId) {
        await api.updateCard(editingCardId, toCardPayload(cardForm));
      } else {
        await api.createCard(selectedDeckId, toCardPayload(cardForm));
      }
      setCardForm(emptyCardForm);
      setEditingCardId(null);
      await loadDeckList(selectedDeckId);
    } catch (saveError) {
      setError(saveError.message);
    } finally {
      setSaving(false);
    }
  }

  async function handleDeleteCard(cardId) {
    setSaving(true);
    setError("");
    try {
      await api.deleteCard(cardId);
      await loadDeckList(selectedDeckId);
    } catch (saveError) {
      setError(saveError.message);
    } finally {
      setSaving(false);
    }
  }

  function beginEditCard(card) {
    setEditingCardId(card.id);
    setCardForm({
      japanese: card.japanese,
      english: card.english,
      reading: card.reading || "",
      example_sentence: card.example_sentence || "",
      notes: card.notes || "",
      tags: card.tags.join(", ")
    });
  }

  return (
    <div className="page-shell two-column">
      <aside className="content-card">
        <div className="section-heading">
          <h2>Your decks</h2>
          <span>{deckList.length}</span>
        </div>
        <div className="deck-list">
          <button
            className={createMode ? "deck-list-item active" : "deck-list-item"}
            onClick={() => {
              setCreateMode(true);
              setSelectedDeckId(null);
              setSelectedDeck(null);
              setDeckForm(emptyDeckForm);
            }}
            type="button"
          >
            <strong>+ New deck</strong>
            <span>Start from scratch</span>
          </button>
          {deckList.map((deck) => (
            <button
              className={deck.id === selectedDeckId ? "deck-list-item active" : "deck-list-item"}
              key={deck.id}
              onClick={() =>
                loadDeckList(deck.id)
                  .then(() => setCreateMode(false))
                  .catch((loadError) => setError(loadError.message))
              }
              type="button"
            >
              <strong>{deck.title}</strong>
              <span>{deck.total_cards} cards</span>
            </button>
          ))}
          {!deckList.length ? <p className="empty-state">Create your first custom deck below.</p> : null}
        </div>
      </aside>

      <div className="stack-layout">
        <section className="content-card">
          <div className="section-heading">
            <h2>{selectedDeckSummary && !createMode ? "Edit deck" : "Create deck"}</h2>
            {selectedDeckSummary ? <span>{selectedDeckSummary.learned_cards} learned</span> : null}
          </div>
          <form className="stack-form" onSubmit={selectedDeckSummary && !createMode ? handleUpdateDeck : handleCreateDeck}>
            <label>
              Deck title
              <input
                required
                value={deckForm.title}
                onChange={(event) => setDeckForm((current) => ({ ...current, title: event.target.value }))}
              />
            </label>
            <label>
              Description
              <textarea
                rows="3"
                value={deckForm.description}
                onChange={(event) => setDeckForm((current) => ({ ...current, description: event.target.value }))}
              />
            </label>
            <div className="split-fields">
              <label>
                Difficulty
                <input
                  value={deckForm.difficulty}
                  onChange={(event) => setDeckForm((current) => ({ ...current, difficulty: event.target.value }))}
                />
              </label>
              <label>
                JLPT level
                <input
                  value={deckForm.jlpt_level}
                  onChange={(event) => setDeckForm((current) => ({ ...current, jlpt_level: event.target.value }))}
                />
              </label>
            </div>
            {error ? <p className="error-text">{error}</p> : null}
            <div className="inline-actions">
              <button className="primary-button inline-button" disabled={saving} type="submit">
                {saving ? "Saving..." : selectedDeckSummary && !createMode ? "Update deck" : "Create deck"}
              </button>
              {selectedDeckSummary && !createMode ? (
                <button className="danger-button" disabled={saving} onClick={handleDeleteDeck} type="button">
                  Delete deck
                </button>
              ) : null}
            </div>
          </form>
        </section>

        <section className="content-card">
          <div className="section-heading">
            <h2>{editingCardId ? "Edit flashcard" : "Add flashcard"}</h2>
            <span>{selectedDeck?.cards.length || 0} cards</span>
          </div>
          <form className="stack-form" onSubmit={handleSaveCard}>
            <div className="split-fields">
              <label>
                Japanese
                <input
                  required
                  value={cardForm.japanese}
                  onChange={(event) => setCardForm((current) => ({ ...current, japanese: event.target.value }))}
                />
              </label>
              <label>
                English
                <input
                  required
                  value={cardForm.english}
                  onChange={(event) => setCardForm((current) => ({ ...current, english: event.target.value }))}
                />
              </label>
            </div>
            <div className="split-fields">
              <label>
                Reading
                <input
                  value={cardForm.reading}
                  onChange={(event) => setCardForm((current) => ({ ...current, reading: event.target.value }))}
                />
              </label>
              <label>
                Tags
                <input
                  placeholder="verb, travel, formal"
                  value={cardForm.tags}
                  onChange={(event) => setCardForm((current) => ({ ...current, tags: event.target.value }))}
                />
              </label>
            </div>
            <label>
              Example sentence
              <textarea
                rows="2"
                value={cardForm.example_sentence}
                onChange={(event) => setCardForm((current) => ({ ...current, example_sentence: event.target.value }))}
              />
            </label>
            <label>
              Notes
              <textarea
                rows="2"
                value={cardForm.notes}
                onChange={(event) => setCardForm((current) => ({ ...current, notes: event.target.value }))}
              />
            </label>
            <div className="inline-actions">
              <button className="primary-button inline-button" disabled={saving || !selectedDeckId} type="submit">
                {editingCardId ? "Update card" : "Add card"}
              </button>
              {editingCardId ? (
                <button
                  className="ghost-button"
                  onClick={() => {
                    setEditingCardId(null);
                    setCardForm(emptyCardForm);
                  }}
                  type="button"
                >
                  Cancel
                </button>
              ) : null}
            </div>
          </form>
        </section>

        <section className="content-card">
          <div className="section-heading">
            <h2>Cards in deck</h2>
            <span>{selectedDeck?.cards.length || 0}</span>
          </div>
          <div className="card-list">
            {selectedDeck?.cards.map((card) => (
              <article className="card-row" key={card.id}>
                <div>
                  <strong>{card.japanese}</strong>
                  <p>
                    {card.english}
                    {card.reading ? ` • ${card.reading}` : ""}
                  </p>
                  {card.example_sentence ? <span>{card.example_sentence}</span> : null}
                </div>
                <div className="inline-actions">
                  <button className="ghost-button" onClick={() => beginEditCard(card)} type="button">
                    Edit
                  </button>
                  <button className="danger-button" onClick={() => handleDeleteCard(card.id)} type="button">
                    Delete
                  </button>
                </div>
              </article>
            ))}
            {!selectedDeck?.cards.length ? <p className="empty-state">No cards in this deck yet.</p> : null}
          </div>
        </section>
      </div>
    </div>
  );
}
