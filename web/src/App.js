// import logo from './logo.svg';
// import './App.css';

// function App() {
//   return (
//     <div className="App">
//       <header className="App-header">
//         <img src={logo} className="App-logo" alt="logo" />
//         <p>
//           Edit <code>src/App.js</code> and save to reload.
//         </p>
//         <a
//           className="App-link"
//           href="https://reactjs.org"
//           target="_blank"
//           rel="noopener noreferrer"
//         >
//           Learn React
//         </a>
//       </header>
//     </div>
//   );
// }

// export default App;

// export default App;
// import React, { useState } from "react";
import {
  BrowserRouter as Router,
  Navigate,
  Route,
  Routes,
  useNavigate,
} from 'react-router-dom';

import AgentForm from './pages/AgentForm';
import AgentGeneratedData from './pages/AgentGeneratedData';
import AgentList from './pages/AgentList';
import Dashboard from './pages/dashboard';
import EditAgent from './pages/EditAgent';
import Login from './pages/login';  // make sure file name matches (Login.jsx)
import SettingsPage from './pages/SettingsPage';

function App() {
  return (
    <Router>
      <Routes>
        <Route path="/login" element={<LoginWrapper />} />
        <Route path="/agent-form" element={<AgentForm />} />
        <Route path="/agent-list" element={<AgentList />} />
          <Route path="/edit-agent/:id" element={<EditAgent />} />
        <Route path="/dashboard" element={<Dashboard />} />
         <Route path="/agents/:id" element={<AgentForm />} />
        <Route path="/settings" element={<SettingsPage />} />
        <Route path="/agents/:id/generated-data" element={<AgentGeneratedData />} />
        {/* Default redirect */}
        <Route path="*" element={<Navigate to="/login" replace />} />
      </Routes>
    </Router>
  );
}

// Separate wrapper so we can handle navigation easily
const LoginWrapper = () => {
  const navigate = useNavigate();

  const handleLoginSuccess = () => {
    navigate("/agent-form");
  };

  return <Login onLoginSuccess={handleLoginSuccess} />;
};

export default App;
