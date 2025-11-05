import './TopBar.css';

import React, {
  useEffect,
  useRef,
  useState,
} from 'react';

import {
  FaCloudSun,
  FaHeartbeat,
  FaSignOutAlt,
  FaTint,
  FaWalking,
} from 'react-icons/fa';
import { FiSettings } from 'react-icons/fi';
import { useNavigate } from 'react-router-dom';

const TopBar = ({ onMenuClick }) => {
    const navigate = useNavigate();
    const [settingsOpen, setSettingsOpen] = useState(false);
    const settingsRef = useRef();

    // Close dropdown when clicking outside
    useEffect(() => {
        if (!settingsOpen) return;
        const handleClick = (e) => {
            if (settingsRef.current && !settingsRef.current.contains(e.target)) {
                setSettingsOpen(false);
            }
        };
        document.addEventListener("mousedown", handleClick);
        return () => document.removeEventListener("mousedown", handleClick);
    }, [settingsOpen]);

    const handleMenu = (menu) => {
        setSettingsOpen(false);
        if (onMenuClick) {
            onMenuClick(menu);
        } else {
            // Fallback: navigate to settings page with tab
            if (menu === "logout") {
                navigate("/login");
            } else if (menu === "hr") {
                navigate("/settings", { state: { tab: "hr" } });
            } else if (menu === "bp") {
                navigate("/settings", { state: { tab: "bp" } });
            } else if (menu === "spo2") {
                navigate("/settings", { state: { tab: "spo2" } });
            } else if (menu === "steps") {
                navigate("/settings", { state: { tab: "steps" } });
            }
        }
    };

    return (
        <header className="topbar-root">
            <div className="topbar-title">Aspire Agent Emulation System</div>
            <div className="topbar-actions" ref={settingsRef}>
                <button
                    className="topbar-action-btn"
                    onClick={async () => {
                        const token = localStorage.getItem("token");
                        try {
                            const res = await fetch("http://127.0.0.1:8000/agents/generate-data", {
                                method: "POST",
                                headers: { Authorization: `Bearer ${token}` }
                            });
                            if (!res.ok) {
                                const msg = await res.text();
                                alert("Failed to generate data: " + msg);
                            } else {
                                alert("Data generation triggered!");
                            }
                        } catch (err) {
                            alert("Failed to connect to backend: " + err.message);
                        }
                    }}
                >
                    Test Generate Data
                </button>
                <button
                    className="topbar-action-btn"
                    onClick={() => navigate("/agent-list")}
                >
                    Agents
                </button>
                <button
                    className="topbar-settings-btn"
                    onClick={() => setSettingsOpen((v) => !v)}
                    title="Settings"
                    style={{
                        background: "transparent",
                        color: "#fff",
                        border: "none",
                        padding: "6px 10px",
                        borderRadius: "5px",
                        display: "flex",
                        alignItems: "center",
                        justifyContent: "center",
                    }}
                >
                    <FiSettings size={20} color="#fff" />
                </button>
                {settingsOpen && (
                    <div className="topbar-dropdown">
                        <button onClick={() => handleMenu("hr")}>
                            <FaHeartbeat /> Heart Rate Settings
                        </button>
                        <button onClick={() => handleMenu("bp")}>
                            <FaTint /> BP Range Settings
                        </button>
                        <button onClick={() => handleMenu("spo2")}>
                            <FaCloudSun /> SpO₂ Range Settings
                        </button>
                        <button onClick={() => handleMenu("steps")}>
                            <FaWalking /> Steps Range Settings
                        </button>
                        <hr style={{ margin: "8px 0", borderColor: "#ccc", background: "#ccc", height: "1px" }} />
                        <button onClick={() => handleMenu("logout")}>
                            <FaSignOutAlt /> Logout
                        </button>
                    </div>
                )}
            </div>
        </header>
    );
};

export default TopBar;
