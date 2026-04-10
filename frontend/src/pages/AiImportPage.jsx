import { useEffect, useState } from "react";
import { api } from "../api/client";

function cardToForm(card) {
  return {
    ...card,
    tags: (card.tags || []).join(", ")
  };
}

export default function AiImportPage() {
  const [status, setStatus] = useState({ enabled: false, model: null });
  const [customDecks, setCustomDecks] = useState([]);
  const [sourceText, setSourceText] = useState("");
  const [titleHint, setTitleHint] = useState("");
  const [deckId, setDeckId] = useState("");
  const [deckName, setDeckName] = useState("");
  const [cards, setCards] = useState([]);
  const [summary, setSummary] = useState("");
  const [file, setFile] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  useEffect(() => {
    async function load() {
      try {
        const [aiStatus, decks] = await Promise.all([api.aiStatus(), api.decks("custom")]);
        setStatus(aiStatus);
        setCustomDecks(decks);
      } catch (loadError) {
        setError(loadError.message);
      }
    }

    load();
  }, []);

  async function handleGenerate(event) {
    event.preventDefault();
    setLoading(true);
    setError("");
    setSuccess("");

    try {
      const formData = new FormData();
      formData.append("text", sourceText);
      formData.append("title_hint", titleHint);
      if (file) {
        formData.append("file", file);
      }
      const response = await api.generateCards(formData);
      setSummary(response.summary);
      setCards(response.cards.map(cardToForm));
      if (!deckName && !deckId) {
        setDeckName(response.title);
      }
    } catch (generateError) {
      setError(generateError.message);
    } finally {
      setLoading(false);
    }
  }

  function updateCard(index, field, value) {
    setCards((current) =>
      current.map((card, cardIndex) => (cardIndex === index ? { ...card, [field]: value } : card))
    );
  }

  async function handleSave() {
    setLoading(true);
    setError("");
    setSuccess("");
    try {
      await api.saveGeneratedCards({
        deck_id: deckId ? Number(deckId) : null,
        deck_name: deckId ? null : deckName,
        description: summary,
        difficulty: "Custom",
        jlpt_level: "Custom",
        cards: cards.map((card) => ({
          japanese: card.japanese,
          english: card.english,
          reading: card.reading,
          example_sentence: card.example_sentence,
          notes: card.notes,
          tags: card.tags
            .split(",")
            .map((tag) => tag.trim())
            .filter(Boolean)
        }))
      });
      setSuccess("Generated cards were saved to your deck.");
      setCards([]);
      const decks = await api.decks("custom");
      setCustomDecks(decks);
    } catch (saveError) {
      setError(saveError.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="page-shell">
      <section className="content-card">
        <div className="section-heading">
          <h2>AI flashcard generator</h2>
          <span>{status.enabled ? `Using ${status.model}` : "API key required"}</span>
        </div>
        <p className="support-text">
          Upload notes, paste class material, or drop in a PDF. The AI extracts vocabulary and phrases, then you edit
          every card before saving.
        </p>

        {!status.enabled ? (
          <p className="error-text">Add `OPENAI_API_KEY` to the backend `.env` file to enable generation.</p>
        ) : null}

        <form className="stack-form" onSubmit={handleGenerate}>
          <label>
            Title hint
            <input value={titleHint} onChange={(event) => setTitleHint(event.target.value)} />
          </label>
          <label>
            Source text
            <textarea
              rows="8"
              placeholder="Paste Japanese notes, vocabulary lists, transcripts, or study material here..."
              value={sourceText}
              onChange={(event) => setSourceText(event.target.value)}
            />
          </label>
          <label>
            Optional file upload
            <input accept=".txt,.pdf" onChange={(event) => setFile(event.target.files?.[0] || null)} type="file" />
          </label>
          {error ? <p className="error-text">{error}</p> : null}
          {success ? <p className="success-text">{success}</p> : null}
          <button className="primary-button inline-button" disabled={loading || !status.enabled} type="submit">
            {loading ? "Generating..." : "Generate draft cards"}
          </button>
        </form>
      </section>

      {cards.length ? (
        <section className="content-card">
          <div className="section-heading">
            <h2>Review generated cards</h2>
            <span>{cards.length} cards</span>
          </div>
          <div className="split-fields">
            <label>
              Save into existing deck
              <select value={deckId} onChange={(event) => setDeckId(event.target.value)}>
                <option value="">Create new deck</option>
                {customDecks.map((deck) => (
                  <option key={deck.id} value={deck.id}>
                    {deck.title}
                  </option>
                ))}
              </select>
            </label>
            <label>
              New deck name
              <input disabled={Boolean(deckId)} value={deckName} onChange={(event) => setDeckName(event.target.value)} />
            </label>
          </div>

          <div className="generated-list">
            {cards.map((card, index) => (
              <article className="generated-card" key={`${card.japanese}-${index}`}>
                <div className="split-fields">
                  <label>
                    Japanese
                    <input value={card.japanese} onChange={(event) => updateCard(index, "japanese", event.target.value)} />
                  </label>
                  <label>
                    English
                    <input value={card.english} onChange={(event) => updateCard(index, "english", event.target.value)} />
                  </label>
                </div>
                <div className="split-fields">
                  <label>
                    Reading
                    <input value={card.reading || ""} onChange={(event) => updateCard(index, "reading", event.target.value)} />
                  </label>
                  <label>
                    Tags
                    <input value={card.tags} onChange={(event) => updateCard(index, "tags", event.target.value)} />
                  </label>
                </div>
                <label>
                  Example sentence
                  <textarea
                    rows="2"
                    value={card.example_sentence || ""}
                    onChange={(event) => updateCard(index, "example_sentence", event.target.value)}
                  />
                </label>
                <label>
                  Notes
                  <textarea rows="2" value={card.notes || ""} onChange={(event) => updateCard(index, "notes", event.target.value)} />
                </label>
              </article>
            ))}
          </div>

          <button className="primary-button inline-button" disabled={loading} onClick={handleSave} type="button">
            {loading ? "Saving..." : "Save reviewed cards"}
          </button>
        </section>
      ) : null}
    </div>
  );
}
