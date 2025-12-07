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
import TestList from './pages/TestList';
import TestCreate from './pages/TestCreate';
import TestTake from './pages/TestTake';
import TestResults from './pages/TestResults';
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
            <Route
              path="/tests"
              element={
                <PrivateRoute>
                  <TestList />
                </PrivateRoute>
              }
            />
            <Route
              path="/tests/create"
              element={
                <PrivateRoute>
                  <TestCreate />
                </PrivateRoute>
              }
            />
            <Route
              path="/tests/:testId/edit"
              element={
                <PrivateRoute>
                  <TestCreate />
                </PrivateRoute>
              }
            />
            <Route
              path="/tests/:testId/take"
              element={
                <PrivateRoute>
                  <TestTake />
                </PrivateRoute>
              }
            />
            <Route
              path="/tests/results/:attemptId"
              element={
                <PrivateRoute>
                  <TestResults />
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
