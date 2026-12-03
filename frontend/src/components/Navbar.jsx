// Navbar.jsx
import React, { useState } from "react";
import { useAuth } from "../context/AuthContext";
import Login from "./auth/Login";
import Register from "./auth/Register";
import { useNavigate, Link } from "react-router-dom";

function Navbar() {
  const { user, isAuthenticated, logout } = useAuth();
  const navigate = useNavigate();

  const [showLogin, setShowLogin] = useState(false);
  const [showRegister, setShowRegister] = useState(false);
  const [showProfile, setShowProfile] = useState(false);

  const openLogin = () => {
    setShowRegister(false);
    setShowLogin(true);
  };

  const openRegister = () => {
    setShowLogin(false);
    setShowRegister(true);
  };

  const closeModals = () => {
    setShowLogin(false);
    setShowRegister(false);
    console.log("Modals closed  button");
    // navigate("/");
  };

  return (
    <>
      <nav className="navbar">
        <div className="navbar-left">
          <div className="navbar-logo">
            Shop<span>AI</span>
          </div>

          <div className="navbar-links">
            <a href="/">Home</a>

            {isAuthenticated && (
              <>
                <Link to="/orders">Orders</Link>
                <Link to="/shipping">Shipping Status</Link>
                <Link to="/ai-assistant">AI Assistant</Link>
              </>
            )}
          </div>
        </div>

        <div className="navbar-right">
          {!isAuthenticated ? (
            <>
              <button className="nav-login" onClick={openLogin}>
                Login
              </button>

              <button className="nav-register" onClick={openRegister}>
                Register
              </button>
            </>
          ) : (
            <div className="user-menu">
              <button
                className="user-button"
                onClick={() => setShowProfile(!showProfile)}
              >
                <div className="user-avatar">
                  {user?.name?.charAt(0)?.toUpperCase() || "U"}
                </div>

                <div className="user-info">
                  <span className="user-name">{user?.name || "User"}</span>

                  <span className="user-email">{user?.email}</span>
                </div>

                <span className="dropdown-arrow">▼</span>
              </button>

              {showProfile && (
                <div className="profile-dropdown">
                  <div className="dropdown-user">
                    <strong>{user?.name}</strong>
                    <span>{user?.email}</span>
                  </div>

                  <hr />

                  <Link to="/profile">👤 Profile</Link>
                  <Link to="/orders">📦 My Orders</Link>
                  <Link to="/shipping">🚚 Shipping Status</Link>
                  <Link to="/ai-assistant">🤖 AI Assistant</Link>

                  <hr />

                  <button
                    className="logout-button"
                    onClick={() => {
                      logout();
                      setShowProfile(false);
                    }}
                  >
                    🚪 Logout
                  </button>
                </div>
              )}
            </div>
          )}
        </div>
      </nav>

      {showLogin && <Login onClose={closeModals} onRegister={openRegister} />}

      {showRegister && <Register onClose={closeModals} onLogin={openLogin} />}
    </>
  );
}

export default Navbar;
