import React from "react";
import { Link } from "react-router-dom";

function Header() {
  return (
    <header className="App-header">
      <h1>🛒 E-Commerce Microservices Platform</h1>
      <p>Fully Integrated Microservices Architecture</p>

      {/* NEW: Authentication navigation */}
      <div className="auth-buttons">
        <Link to="/login" className="auth-button">
          Login
        </Link>

        <Link to="/register" className="auth-button">
          Sign Up
        </Link>
      </div>
    </header>
  );
}

export default Header;
