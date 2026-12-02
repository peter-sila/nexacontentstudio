import ContentLibrary from "./pages/ContentLibrary";
import { useEffect, useState } from "react";

import {
  checkApiHealth,
  loginUser,
  clearAccessToken,
  getDashboardTest,
} from "./services/api";

import ContentIdeas from "./pages/ContentIdeas";

import "./App.css";

const navigation = [
  {
    section: "WORKSPACE",
    items: [
      "Overview",
      "Content Ideas",
      "Content Library",
      "Content Approval",
    ],
  },
  {
    section: "PUBLISHING",
    items: [
      "Publishing Calendar",
      "Publishing Queue",
      "Publishing History",
    ],
  },
  {
    section: "SYSTEM",
    items: [
      "Platform Management",
      "Settings",
    ],
  },
];

function App() {
  const [activePage, setActivePage] = useState("Overview");

  const [token, setToken] = useState(null);
  const [currentUser, setCurrentUser] = useState(null);

  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");

  const [loginLoading, setLoginLoading] = useState(false);
  const [loginError, setLoginError] = useState("");

  const [apiStatus, setApiStatus] = useState("Checking...");

  // Check backend health
  useEffect(() => {
    let active = true;

    checkApiHealth()
      .then(() => {
        if (active) {
          setApiStatus("Connected");
        }
      })
      .catch(() => {
        if (active) {
          setApiStatus("Offline");
        }
      });

    return () => {
      active = false;
    };
  }, []);

  // Login
  async function handleLogin(event) {
    event.preventDefault();

    setLoginError("");
    setLoginLoading(true);

    try {
      const userData = await loginUser(username, password);

      await getDashboardTest();

      setToken(true);
      setCurrentUser(userData);
      setPassword("");
    } catch (error) {
      setLoginError(error.message || "Unable to sign in.");
    } finally {
      setLoginLoading(false);
    }
  }

  // Logout
  function handleLogout() {
    clearAccessToken();

    setToken(null);
    setCurrentUser(null);

    setUsername("");
    setPassword("");
    setLoginError("");

    setActivePage("Overview");
  }

  // Dashboard statistics
  const stats = [
    {
      label: "Content Ideas",
      value: "0",
      detail: "Ideas awaiting creation",
    },
    {
      label: "Generated Content",
      value: "0",
      detail: "Content in your library",
    },
    {
      label: "Pending Approval",
      value: "0",
      detail: "Awaiting your review",
    },
    {
      label: "Scheduled Posts",
      value: "0",
      detail: "Posts in publishing queue",
    },
  ];

  // Login screen
  if (!token || !currentUser) {
    return (
      <div className="login-page">
        <div className="login-card">
          <div className="brand login-brand">
            <div className="brand-icon">N</div>

            <div>
              <h2>Nexa</h2>
              <span>CONTENT STUDIO</span>
            </div>
          </div>

          <h1>Welcome back</h1>

          <p className="login-description">
            Sign in to manage your content and publishing workspace.
          </p>

          <form onSubmit={handleLogin}>
            <label htmlFor="username">Username</label>

            <input
              id="username"
              type="text"
              value={username}
              onChange={(event) =>
                setUsername(event.target.value)
              }
              placeholder="Enter your username"
              autoComplete="username"
              required
            />

            <label htmlFor="password">Password</label>

            <input
              id="password"
              type="password"
              value={password}
              onChange={(event) =>
                setPassword(event.target.value)
              }
              placeholder="Enter your password"
              autoComplete="current-password"
              required
            />

            {loginError && (
              <div className="login-error">
                {loginError}
              </div>
            )}

            <button
              className="primary-button login-button"
              type="submit"
              disabled={loginLoading}
            >
              {loginLoading ? "Signing in..." : "Sign In"}
            </button>
          </form>

          <p className="login-footer">
            Secure access to your content workspace
          </p>
        </div>
      </div>
    );
  }

  // Main application
  return (
    <div className="app">

      {/* Sidebar */}
      <aside className="sidebar">

        <div className="brand">
          <div className="brand-icon">N</div>

          <div>
            <h2>Nexa</h2>
            <span>CONTENT STUDIO</span>
          </div>
        </div>

        <div className="workspace-label">
          MAIN MENU
        </div>

        {navigation.map((group) => (
          <div className="nav-group" key={group.section}>
            <p>{group.section}</p>

            {group.items.map((item) => (
              <button
                key={item}
                className={`nav-item ${
                  activePage === item ? "active" : ""
                }`}
                onClick={() => setActivePage(item)}
              >
                {item === "Overview" ? "▦" : "◈"} {item}
              </button>
            ))}
          </div>
        ))}

        <div className="sidebar-footer">
          <div>
            <strong>{currentUser.full_name}</strong>
            <span>
              {currentUser.roles?.join(", ")}
            </span>
          </div>
        </div>

      </aside>

      {/* Main Content */}
      <main className="main-content">

        {/* Topbar */}
        <header className="topbar">

          <div>
            <span className="breadcrumb">
              Workspace /
            </span>

            <strong>{activePage}</strong>
          </div>

          <div className="topbar-right">

            <span className="status">
              <i
                className={
                  apiStatus === "Connected" ? "" : "offline"
                }
              />

              {apiStatus === "Checking..."
                ? "Checking API..."
                : apiStatus === "Connected"
                  ? "API Connected"
                  : "API Offline"}
            </span>

            <button
              className="logout-button"
              onClick={handleLogout}
            >
              Logout
            </button>

          </div>
        </header>

        {/* Page Content */}
        <section className="page-content">

          {/* Content Ideas Page */}
          {activePage === "Content Ideas" ? (
            <ContentIdeas />
          ) : activePage === "Content Library" ? (
            <ContentLibrary />
          ) : activePage === "Overview" ? (

            /* Dashboard Overview */
            <>
              <div className="welcome">
                <div>
                  <span className="eyebrow">
                    CONTENT MANAGEMENT
                  </span>

                  <h1>Dashboard Overview</h1>

                  <p>
                    Manage your AI-generated content and social media publishing.
                  </p>
                </div>

                <button
                  className="primary-button"
                  onClick={() => setActivePage("Content Ideas")}
                >
                  + Create Content
                </button>
              </div>

              <div className="stats-grid">
                {stats.map((stat) => (
                  <div className="stat-card" key={stat.label}>
                    <span>{stat.label}</span>
                    <h2>{stat.value}</h2>
                    <p>{stat.detail}</p>
                  </div>
                ))}
              </div>

              <div className="content-grid">

                <div className="panel">
                  <div className="panel-heading">
                    <h3>Recent Content</h3>

                    <button
                      onClick={() =>
                        setActivePage("Content Library")
                      }
                    >
                      View all
                    </button>
                  </div>

                  <div className="empty-state">
                    <div className="empty-icon">◈</div>

                    <h3>No content available yet</h3>

                    <p>
                      Your generated content will appear here.
                    </p>
                  </div>
                </div>

                <div className="panel">
                  <div className="panel-heading">
                    <h3>Publishing Platforms</h3>
                  </div>

                  <div className="platform-row">
                    <span className="platform-icon linkedin">
                      in
                    </span>

                    <div>
                      <strong>LinkedIn</strong>
                      <span>Publishing enabled</span>
                    </div>

                    <i className="connected" />
                  </div>

                  <div className="platform-row">
                    <span className="platform-icon instagram">
                      ◎
                    </span>

                    <div>
                      <strong>Instagram</strong>
                      <span>Publishing enabled</span>
                    </div>

                    <i className="connected" />
                  </div>

                  <div className="platform-row">
                    <span className="platform-icon facebook">
                      f
                    </span>

                    <div>
                      <strong>Facebook</strong>
                      <span>Publishing enabled</span>
                    </div>

                    <i className="connected" />
                  </div>
                </div>

              </div>

              <div className="panel activity-panel">
                <h3>Recent Activity</h3>

                <p>
                  Your workflow activity will appear here once connected to the backend.
                </p>
              </div>
            </>

          ) : (

            /* Other Pages - Temporary Placeholders */
            <div className="panel page-placeholder">
              <h3>{activePage}</h3>

              <p>
                This section is ready for implementation.
                We'll connect it to your FastAPI backend and Google Sheets.
              </p>
            </div>

          )}

        </section>
      </main>
    </div>
  );
}

export default App;
