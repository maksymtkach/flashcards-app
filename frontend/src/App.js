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
import StudySession from './pages/StudySession';
import './App.css';

function App() {
  return (
    <AuthProvider>
      <Router>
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
              path="/study/:deckId"
              element={
                <PrivateRoute>
                  <StudySession />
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
