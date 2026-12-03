import React from "react";
import { BrowserRouter, Routes, Route } from "react-router-dom";

import { AuthProvider } from "../context/AuthContext";

import DashboardPage from "../pages/DashboardPage";
import AIAssistantPage from "../pages/AIAssistantPage";

import "../App.css";

function App() {
  return (
    <BrowserRouter>
      <AuthProvider>
        <Routes>
          {/* Dashboard / Home */}
          <Route path="/" element={<DashboardPage />} />

          {/* AI Assistant */}
          <Route path="/ai" element={<AIAssistantPage />} />
        </Routes>
      </AuthProvider>
    </BrowserRouter>
  );
}

export default App;
