import { useState } from "react";
import { Navigate } from "react-router-dom";
import { useAuth } from "../contexts/AuthContext";

const initialForm = {
  name: "",
  email: "",
  password: ""
};

export default function AuthPage() {
  const { user, login, signup } = useAuth();
  const [mode, setMode] = useState("login");
  const [form, setForm] = useState(initialForm);
  const [error, setError] = useState("");
  const [saving, setSaving] = useState(false);

  if (user) {
    return <Navigate to="/" replace />;
  }

  async function handleSubmit(event) {
    event.preventDefault();
    setSaving(true);
    setError("");

    try {
      if (mode === "login") {
        await login({ email: form.email, password: form.password });
      } else {
        await signup(form);
      }
    } catch (submitError) {
      setError(submitError.message);
    } finally {
      setSaving(false);
    }
  }

  return (
    <div className="auth-layout">
      <section className="hero-panel">
        <p className="eyebrow">Spaced repetition, designed for calm focus</p>
        <h1>Build lasting Japanese recall with AI-assisted flashcards.</h1>
        <p>
          Study prebuilt JLPT paths, create your own decks, and turn notes or PDFs into editable flashcards before
          they enter your review queue.
        </p>
      </section>

      <section className="auth-card">
        <div className="segment-control">
          <button
            className={mode === "login" ? "active" : ""}
            onClick={() => setMode("login")}
            type="button"
          >
            Log in
          </button>
          <button
            className={mode === "signup" ? "active" : ""}
            onClick={() => setMode("signup")}
            type="button"
          >
            Sign up
          </button>
        </div>

        <form className="stack-form" onSubmit={handleSubmit}>
          {mode === "signup" ? (
            <label>
              Name
              <input
                required
                value={form.name}
                onChange={(event) => setForm((current) => ({ ...current, name: event.target.value }))}
              />
            </label>
          ) : null}

          <label>
            Email
            <input
              required
              type="email"
              value={form.email}
              onChange={(event) => setForm((current) => ({ ...current, email: event.target.value }))}
            />
          </label>

          <label>
            Password
            <input
              required
              type="password"
              value={form.password}
              onChange={(event) => setForm((current) => ({ ...current, password: event.target.value }))}
            />
          </label>

          {error ? <p className="error-text">{error}</p> : null}

          <button className="primary-button" disabled={saving} type="submit">
            {saving ? "Working..." : mode === "login" ? "Enter studio" : "Create account"}
          </button>
        </form>
      </section>
    </div>
  );
}
