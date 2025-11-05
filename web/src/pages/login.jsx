import './login.css';

import React, { useState } from 'react';

import axios from 'axios';
import { FaUserShield } from 'react-icons/fa';

const Login = ({ onLoginSuccess }) => {
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const handleLogin = async (e) => {
    e.preventDefault();
    setError("");
    setLoading(true);

    try {
      const response = await axios.post("http://127.0.0.1:8000/login", {
        username,
        password,
      });

      if (response.data && response.data.access_token) {
        localStorage.setItem("token", response.data.access_token);
        onLoginSuccess();
      } else {
        setError("Invalid username or password");
      }
    } catch (err) {
      setError("Invalid username or password");
    }
    setLoading(false);
  };

  return (
    <div className="container login-flex-layout">
      <div className="login-side-header">
        <FaUserShield size={64} color="#36c0ff" className="login-app-logo-large" />
        <span className="login-app-title-side">
          Aspire Healthspan<br />Agent Emulation Portal
        </span>
      </div>
      <div className="card" style={{
        boxShadow: "0 8px 32px 0 rgba(54,192,255,0.18)",
        border: "1.5px solid #36c0ff",
        background: "rgba(255,255,255,0.98)",
        backdropFilter: "blur(2px)"
      }}>
        <div style={{
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          marginBottom: 18,
          gap: 10
        }}>
          <FaUserShield size={38} color="#36c0ff" />
          <h2 className="title" style={{
            margin: 0,
            color: "#36c0ff",
            fontWeight: 700,
            fontSize: "1.5rem",
            letterSpacing: "1px"
          }}>Admin Login</h2>
        </div>
        <form onSubmit={handleLogin} className="form">
          <input
            type="text"
            placeholder="Username"
            value={username}
            onChange={(e) => setUsername(e.target.value)}
            className="input"
            required
            autoFocus
            autoComplete="username"
            style={{ borderColor: "#36c0ff" }}
          />
          <input
            type="password"
            placeholder="Password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            className="input"
            required
            autoComplete="current-password"
            style={{ borderColor: "#36c0ff" }}
          />
          <button type="submit" className="button" disabled={loading} style={{
            background: "linear-gradient(135deg, #36c0ff 0%, #26eecf 100%)",
            fontWeight: 600,
            letterSpacing: "0.5px"
          }}>
            {loading ? "Logging in..." : "Login"}
          </button>
        </form>
        {error && <p className="error">{error}</p>}
        <div style={{
          marginTop: 18,
          fontSize: 13,
          color: "#888"
        }}>
          <span>Demo: <b>admin</b> / <b>admin123</b></span>
        </div>
      </div>
    </div>
  );
};

export default Login;
