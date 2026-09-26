import React from "react";
import { BrowserRouter, Routes, Route } from "react-router-dom";
import DashboardPage from "../pages/DashboardPage";
import AIAssistantPage from "../pages/AIAssistantPage";
import LoginPage from "../pages/LoginPage";
import RegisterPage from "../pages/RegisterPage";
import "../App.css";
function App() {
  return (
    <BrowserRouter>
      {" "}
      <Routes>
        {" "}
        {/* Existing Dashboard */}{" "}
        <Route path="/" element={<DashboardPage />} /> {/* AI Assistant */}{" "}
        <Route path="/ai" element={<AIAssistantPage />} />{" "}
        {/* Authentication */} <Route path="/login" element={<LoginPage />} />{" "}
        <Route path="/register" element={<RegisterPage />} />{" "}
      </Routes>{" "}
    </BrowserRouter>
  );
}
export default App;
