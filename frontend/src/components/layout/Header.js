import React, { useState } from "react";
import Login from "../auth/Login";
import Register from "../auth/Register";

function Header() {
  const [showLogin, setShowLogin] = useState(false);
  const [showRegister, setShowRegister] = useState(false);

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
  };

  return (
    <>
      <header className="App-header">
        <h1>🛒 E-Commerce Microservices Platform</h1>

        <p>Fully Integrated Microservices Architecture</p>

        <div className="auth-buttons">
          <button type="button" className="auth-button" onClick={openLogin}>
            Login
          </button>

          <button type="button" className="auth-button" onClick={openRegister}>
            Sign Up
          </button>
        </div>
      </header>

      {/* Login Modal */}
      {showLogin && <Login onClose={closeModals} onRegister={openRegister} />}

      {/* Register Modal */}
      {showRegister && <Register onClose={closeModals} onLogin={openLogin} />}
    </>
  );
}

export default Header;
