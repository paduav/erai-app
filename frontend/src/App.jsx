import { Navigate, Route, Routes } from "react-router-dom";
import { useEffect, useState } from "react";
import { useAuth } from "./contexts/AuthContext";
import Shell from "./components/Shell";
import AuthPage from "./pages/AuthPage";
import DashboardPage from "./pages/DashboardPage";
import StudyPage from "./pages/StudyPage";
import DecksPage from "./pages/DecksPage";
import AiImportPage from "./pages/AiImportPage";

function ProtectedRoute({ children }) {
  const { user, loading } = useAuth();

  if (loading) {
    return <div className="page-shell centered">Loading your decks...</div>;
  }

  if (!user) {
    return <Navigate to="/auth" replace />;
  }

  return children;
}

export default function App() {
  const [theme, setTheme] = useState(() => localStorage.getItem("kc-theme") || "dark");

  useEffect(() => {
    document.documentElement.dataset.theme = theme;
    localStorage.setItem("kc-theme", theme);
  }, [theme]);

  return (
    <Routes>
      <Route path="/auth" element={<AuthPage />} />
      <Route
        path="/*"
        element={
          <ProtectedRoute>
            <Shell theme={theme} setTheme={setTheme}>
              <Routes>
                <Route path="/" element={<DashboardPage />} />
                <Route path="/study/:deckId" element={<StudyPage />} />
                <Route path="/decks" element={<DecksPage />} />
                <Route path="/ai-import" element={<AiImportPage />} />
                <Route path="*" element={<Navigate to="/" replace />} />
              </Routes>
            </Shell>
          </ProtectedRoute>
        }
      />
    </Routes>
  );
}
