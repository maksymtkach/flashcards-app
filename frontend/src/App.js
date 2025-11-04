/**
 * Main App Component
 * Handles routing and layout
 */

import React from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import { AuthProvider } from './contexts/AuthContext';
import PrivateRoute from './components/PrivateRoute';
import Login from './pages/Login';
import DeckList from './pages/DeckList';
import DeckDetail from './pages/DeckDetail';
import StudySession from './pages/StudySession';
import Statistics from './pages/Statistics';
import './App.css';

function App() {
  return (
    <AuthProvider>
      <Router future={{ v7_startTransition: true, v7_relativeSplatPath: true }}>
        <div className="App">
          <Routes>
            {/* Public routes */}
            <Route path="/login" element={<Login />} />

            {/* Protected routes */}
            <Route
              path="/decks"
              element={
                <PrivateRoute>
                  <DeckList />
                </PrivateRoute>
              }
            />
            <Route
              path="/decks/:deckId"
              element={
                <PrivateRoute>
                  <DeckDetail />
                </PrivateRoute>
              }
            />
            <Route
              path="/study/:deckId"
              element={
                <PrivateRoute>
                  <StudySession />
                </PrivateRoute>
              }
            />
            <Route
              path="/statistics"
              element={
                <PrivateRoute>
                  <Statistics />
                </PrivateRoute>
              }
            />

            {/* Default redirect */}
            <Route path="/" element={<Navigate to="/decks" />} />
          </Routes>
        </div>
      </Router>
    </AuthProvider>
  );
}

export default App;
