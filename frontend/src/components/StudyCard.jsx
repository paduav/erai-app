export default function StudyCard({ card, direction, revealed, onReveal, onSpeak }) {
  const prompt = direction === "jp_to_en" ? card.japanese : card.english;
  const answer = direction === "jp_to_en" ? card.english : card.japanese;
  const subPrompt = direction === "jp_to_en" ? card.reading : "Recall the Japanese expression";

  return (
    <section className={`study-card ${revealed ? "revealed" : ""}`}>
      <div className="study-card-inner">
        <div className="study-face">
          <span className="eyebrow">Prompt</span>
          <h2>{prompt}</h2>
          <p>{subPrompt || "Think of the meaning before you flip."}</p>
          <div className="study-meta">
            {card.tags.map((tag) => (
              <span key={tag} className="tag">
                {tag}
              </span>
            ))}
          </div>
          <div className="study-card-actions">
            <button className="secondary-button" onClick={onReveal} type="button">
              Flip card
            </button>
            <button className="ghost-button" onClick={onSpeak} type="button">
              Listen
            </button>
          </div>
        </div>

        {revealed ? (
          <div className="study-answer">
            <span className="eyebrow">Answer</span>
            <h3>{answer}</h3>
            {direction === "en_to_jp" && card.reading ? <p>Reading: {card.reading}</p> : null}
            {card.example_sentence ? <p className="example-sentence">{card.example_sentence}</p> : null}
          </div>
        ) : null}
      </div>
    </section>
  );
}
