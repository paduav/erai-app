const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";

function formatError(data) {
  if (!data) {
    return "Request failed";
  }

  if (typeof data.detail === "string") {
    return data.detail;
  }

  if (Array.isArray(data.detail)) {
    return data.detail
      .map((item) => item.msg || item.message || JSON.stringify(item))
      .join(". ");
  }

  if (typeof data.message === "string") {
    return data.message;
  }

  return "Request failed";
}

async function request(path, options = {}) {
  const token = localStorage.getItem("kc-token");
  const headers = new Headers(options.headers || {});

  if (!(options.body instanceof FormData)) {
    headers.set("Content-Type", "application/json");
  }
  if (token) {
    headers.set("Authorization", `Bearer ${token}`);
  }

  let response;
  try {
    response = await fetch(`${API_BASE_URL}${path}`, {
      ...options,
      headers
    });
  } catch {
    throw new Error(`Cannot reach the API at ${API_BASE_URL}. Start the backend server and try again.`);
  }

  if (response.status === 204) {
    return null;
  }

  const data = await response.json().catch(() => ({}));
  if (!response.ok) {
    throw new Error(formatError(data));
  }
  return data;
}

export const api = {
  signup: (payload) => request("/auth/signup", { method: "POST", body: JSON.stringify(payload) }),
  login: (payload) => request("/auth/login", { method: "POST", body: JSON.stringify(payload) }),
  me: () => request("/auth/me"),
  dashboard: () => request("/dashboard"),
  decks: (scope = "all") => request(`/decks?scope=${scope}`),
  deck: (deckId) => request(`/decks/${deckId}`),
  createDeck: (payload) => request("/decks", { method: "POST", body: JSON.stringify(payload) }),
  updateDeck: (deckId, payload) => request(`/decks/${deckId}`, { method: "PUT", body: JSON.stringify(payload) }),
  deleteDeck: (deckId) => request(`/decks/${deckId}`, { method: "DELETE" }),
  createCard: (deckId, payload) => request(`/decks/${deckId}/cards`, { method: "POST", body: JSON.stringify(payload) }),
  updateCard: (cardId, payload) => request(`/cards/${cardId}`, { method: "PUT", body: JSON.stringify(payload) }),
  deleteCard: (cardId) => request(`/cards/${cardId}`, { method: "DELETE" }),
  studyQueue: (deckId, direction) => request(`/study/queue/${deckId}?direction=${direction}`),
  reviewCard: (payload) => request("/study/review", { method: "POST", body: JSON.stringify(payload) }),
  aiStatus: () => request("/ai/status"),
  generateCards: (formData) => request("/ai/generate", { method: "POST", body: formData }),
  saveGeneratedCards: (payload) => request("/ai/save", { method: "POST", body: JSON.stringify(payload) })
};
