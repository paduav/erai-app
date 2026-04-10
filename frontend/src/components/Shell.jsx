import { Link, useLocation } from "react-router-dom";
import { useAuth } from "../contexts/AuthContext";

const links = [
  { to: "/", label: "Dashboard" },
  { to: "/decks", label: "Custom Decks" },
  { to: "/ai-import", label: "AI Import" }
];

export default function Shell({ children, theme, setTheme }) {
  const { user, logout } = useAuth();
  const location = useLocation();

  return (
    <div className="app-frame">
      <header className="topbar">
        <div>
          <p className="eyebrow">erAI</p>
          <img src="/src/images/erai-app-logo.png" width="300"></img>
        </div>
        <div className="topbar-actions">
          <button
            className="ghost-button"
            onClick={() => setTheme(theme === "dark" ? "light" : "dark")}
            type="button"
          >
            {theme === "dark" ? "Light mode" : "Dark mode"}
          </button>
          <div className="user-chip">
            <span>{user?.name}</span>
            <button className="text-button" onClick={logout} type="button">
              Log out
            </button>
          </div>
        </div>
      </header>

      <nav className="nav-tabs">
        {links.map((link) => (
          <Link
            key={link.to}
            className={location.pathname === link.to ? "nav-link active" : "nav-link"}
            to={link.to}
          >
            {link.label}
          </Link>
        ))}
      </nav>

      <main>{children}</main>
    </div>
  );
}
