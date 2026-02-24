import { useState, useEffect } from 'react'
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom'
import Auth from './components/Auth'
import Chatbot_UI from './components/Chatbot_UI'
import './App.css'

function App() {
  const [authState, setAuthState] = useState({
    isAuthenticated: false,
    user: null,
    loading: false  // Set to false initially
  });

  useEffect(() => {
    // Check if user is logged in
    const checkAuth = async () => {
      try {
        // Replace with your actual auth check logic
        const token = localStorage.getItem('token');
        if (token) {
          const response = await fetch('http:127.0.0.1:5000/api/auth/verify', {
            method: 'GET',
            headers: {
              'Authorization': `Bearer ${token}`
            }
          });
          
          if (response.ok) {
            const user = await response.json();
            setAuthState({
              isAuthenticated: true,
              user,
              loading: false
            });
          } else {
            throw new Error('Invalid token');
          }
        }
      } catch (error) {
        console.error('Auth check failed:', error.message);
        localStorage.removeItem('token');
        setAuthState({
          isAuthenticated: false,
          user: null,
          loading: false
        });
      }
    };

    checkAuth();
  }, []);

  const handleLogout = () => {
    localStorage.removeItem('token');
    setAuthState({
      isAuthenticated: false,
      user: null,
      loading: false
    });
  };

  if (authState.loading) {
    return <div>Loading...</div>;
  }

  return (
    <Router>
      <Routes>
        <Route
          path="/login"
          element={
            authState.isAuthenticated ? (
              <Navigate to="/chat" replace />
            ) : (
              <Auth setAuthState={setAuthState} />
            )
          }
        />
        <Route
          path="/chat"
          element={
            authState.isAuthenticated ? (
              <Chatbot_UI user={authState.user} onLogout={handleLogout} />
            ) : (
              <Navigate to="/login" replace />
            )
          }
        />
        <Route
          path="/"
          element={<Navigate to={authState.isAuthenticated ? "/chat" : "/login"} replace />}
        />
      </Routes>
    </Router>
  )
}

export default App
