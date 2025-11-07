import './AgentForm.css'; // reuse table/modal styles
import { fetchRangesByAge } from "../utils/fetchRange";
import React, {
  useEffect,
  useState,
} from 'react';

import {
  FaEdit,
  FaTrash,
} from 'react-icons/fa';
import { useNavigate } from 'react-router-dom';

import TopBar from '../components/TopBar';
import { authFetch } from '../utils/authFetch';
import AgentSidebar from './AgentSidebar';

const PAGE_SIZE = 10;

const AgentList = () => {
  const [agents, setAgents] = useState([]);
  const [selectedAgent, setSelectedAgent] = useState(null);
  const [page, setPage] = useState(1);
  const [toast, setToast] = useState(null);
  const navigate = useNavigate();
  const [hrRanges, setHrRanges] = useState([]);
  const [bpRanges, setBpRanges] = useState([]);
  const [spo2Ranges, setSpo2Ranges] = useState([]);
  const [stepRanges, setStepRanges] = useState([]);
  const [rangeMap, setRangeMap] = useState({});
  // Fetch all agents
  const fetchAgents = () => {
    authFetch("http://127.0.0.1:8000/agents")
      .then((res) => res.json())
      .then((data) => setAgents(data.agents || []));
  };

  useEffect(() => {
    fetchAgents();
  }, []);

  // Pagination logic
  const totalPages = Math.ceil(agents.length / PAGE_SIZE);
  const paginatedAgents = agents.slice((page - 1) * PAGE_SIZE, page * PAGE_SIZE);


  //   const fetchAllHrRanges = async (agentsList) => {
  //   const hrMap = {};
  //   const bpMap = {};
  //   const stepMap = {};
  //   const spo2Map = {};
  //   for (const agent of agentsList) {
  //     const { hrOptions } = await fetchRangesByAge(agent.age);
  //     hrMap[agent.id] = hrOptions;
  //     const { bpOptions } = await fetchRangesByAge(agent.age);
  //     bpMap[agent.id] = bpOptions;
  //     const { stepOptions } = await fetchRangesByAge(agent.age);
  //     stepMap[agent.id] = stepOptions;
  //     const { spo2Options } = await fetchRangesByAge(agent.age);
  //     spo2Map[agent.id] = spo2Options;
  //   }
  //   setHrRanges(hrMap);
  //   setBpRanges(bpMap);
  //   setStepRanges(stepMap);
  //   setSpo2Ranges(spo2Map);
  // };
//   const fetchAllRanges = async (agentsList) => {
//   try {
//     const uniqueAges = [...new Set(agentsList.map((a) => a.age))];
//     const hrMap = {};
//     const bpMap = {};
//     const stepMap = {};
//     const spo2Map = {};

//     // Fetch all age ranges once per unique age
//     for (const age of uniqueAges) {
//       const { hrOptions, bpOptions, stepOptions, spo2Options } = await fetchRangesByAge(age);

//       // Apply the fetched ranges to all agents with this age
//       agentsList
//         .filter((a) => a.age === age)
//         .forEach((agent) => {
//           hrMap[agent.id] = hrOptions;
//           bpMap[agent.id] = bpOptions;
//           stepMap[agent.id] = stepOptions;
//           spo2Map[agent.id] = spo2Options;
//         });
//     }

//     // Set all maps once
//     setHrRanges(hrMap);
//     setBpRanges(bpMap);
//     setStepRanges(stepMap);
//     setSpo2Ranges(spo2Map);
//   } catch (err) {
//     console.error("❌ Error fetching ranges:", err);
//   }
// };
// useEffect(() => {
//   // ✅ Only run if agents exist and have a valid age
//   if (!agents || agents.length === 0) return;

//   const validAgents = agents.filter(a => a.age !== null && a.age !== undefined);

//   if (validAgents.length === 0) return; // skip if no valid ages

//   fetchAllRanges(validAgents);
// }, [agents]);

  //   useEffect(() => {
  //   if (agents.length > 0) fetchAllHrRanges(agents);
  // }, [agents]);
  // Edit agent
  const handleEdit = (agentId) => {
    navigate(`/agents/${agentId}`);
  };
 
  const handleToggleStatus = async (agentId) => {
    try {
      const res = await fetch(`http://127.0.0.1:8000/agents/${agentId}/status`, {
        method: "PUT",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${localStorage.getItem("token")}`,
        },
      });
      if (res.ok) {
        fetchAgents(); // Refresh list
       
        setTimeout(() => setToast(null), 2000);
      } else {
        alert("Failed to toggle delete status");
      }
    } catch (err) {
      console.error("Error toggling delete:", err);
      alert("Error toggling delete status");
    }
  };
  const handleDelete = async (agentId) => {
    if (window.confirm("Are you sure you want to delete this agent?")) {
      await fetch(`http://127.0.0.1:8000/agents/${agentId}`, { method: "DELETE" });
      // Refetch agents, then adjust page if needed
      const res = await fetch("http://127.0.0.1:8000/agents");
      const data = await res.json();
      const updatedAgents = data.agents || [];
      setAgents(updatedAgents);

      // If current page is now empty and not the first page, go to previous page
      const totalPagesNow = Math.ceil(updatedAgents.length / PAGE_SIZE);
      if (page > totalPagesNow && totalPagesNow > 0) {
        setPage(totalPagesNow);
      }
      if (selectedAgent === agentId) setSelectedAgent(null);

      // Show toast
      setToast("Agent deleted successfully!");
      setTimeout(() => setToast(null), 2000);
    }
  };

  // Professional Pagination component
  const Pagination = () => (
    <div className="pagination-footer">
      <button
        className="pagination-btn"
        onClick={() => setPage((p) => Math.max(1, p - 1))}
        disabled={page === 1}
        aria-label="Previous Page"
      >
        &lt;
      </button>
      {[...Array(totalPages)].map((_, idx) => (
        <button
          key={idx + 1}
          className={`pagination-btn${page === idx + 1 ? " selected" : ""}`}
          onClick={() => setPage(idx + 1)}
          aria-label={`Page ${idx + 1}`}
        >
          {idx + 1}
        </button>
      ))}
      <button
        className="pagination-btn"
        onClick={() => setPage((p) => Math.min(totalPages, p + 1))}
        disabled={page === totalPages || totalPages === 0}
        aria-label="Next Page"
      >
        &gt;
      </button>
    </div>
  );

  useEffect(() => {
    const fetchRanges = async () => {
      try {
        const uniqueAges = [...new Set(agents.map(a => a.age))];
        const tempMap = {};

        for (const age of uniqueAges) {
          const ranges = await fetchRangesByAge(age);
          agents
            .filter(a => a.age === age)
            .forEach(a => {
              tempMap[a.id] = ranges; // ✅ one entry per agent
            });
        }
        setRangeMap(tempMap);
      } catch (err) {
        console.error("❌ Error fetching ranges:", err);
      }
    };

    if (agents.length) fetchRanges();
  }, [agents]);


  // --------------------------
  // Helpers
  // --------------------------
  const getLabel = (agentId, key, value) => {
    const options = rangeMap[agentId]?.[key] || [];
    const found = options.find(o => o.value === value);
    return found ? found.label : "-";
  };
return (
    <div style={{ display: "flex", flexDirection: "column", minHeight: "100vh", background: "#f4f7fa" }}>
        <TopBar />
        <div style={{ display: "flex", flex: 1, minHeight: 0 }}>
            <AgentSidebar
                selectedAgent={selectedAgent}
                onSelect={setSelectedAgent}
            />

            <div className="agent-form-container" style={{ flex: 1 }}>
                <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between" }}>
                    <h2 style={{ margin: 0 }}>Agent List</h2>
                    <button
                        className="agent-list-button"
                        onClick={() => navigate("/agent-form")}
                    >
                        New Agent
                    </button>
                </div>
                {toast && (
                    <div style={{
                        position: "fixed",
                        top: 20,
                        right: 30,
                        background: "#43a047",
                        color: "#fff",
                        padding: "12px 24px",
                        borderRadius: "6px",
                        zIndex: 9999,
                        fontWeight: 500,
                        boxShadow: "0 2px 8px #0002"
                    }}>
                        {toast}
                    </div>
                )}
                <div className="agent-list-table-wrapper">
                    <table className="agent-list-table">
                       <thead>
                <tr style={{ backgroundColor: "#f0f0f0" }}>
                  <th>Agent Name</th>
                  <th>Age</th>
                  <th>Gender</th>
                  <th>Race</th>
                  <th>Weight</th>
                  <th>Weight Type</th>
                  <th>Weight Freq</th>
                  <th>Weight Changed From</th>
                  <th>Weight Changed TO</th>
                  <th>HR Range</th>
                  <th>BP Range</th>
                  <th>Steps Range</th>
                  <th>SpO₂ Range</th>
                  <th>Deep Sleep From</th>
                  <th>Deep Sleep To</th>
                  <th>Light Sleep From</th>
                  <th>Light Sleep To</th>
                  <th>Middle Sleep From</th>
                  <th>Middle Sleep To</th>
                  <th>Data Freq</th>
                  <th>Status</th>
                  <th>Actions</th>
                </tr>
              </thead>
                        {/* <thead>
                            <tr>
                                {columns.map(col => (
                                    <th key={col}>{col}</th>
                                ))}
                                <th>Actions</th>
                            </tr>
                        </thead> */}
              <tbody>       
                {paginatedAgents.length > 0 ? (
                  paginatedAgents.map((item) => (
                    <tr key={item.id}>
                      <td>{item.name}</td>
                      <td>{item.age}</td>
                      <td>{item.gender}</td>
                      <td>{item.race}</td>
                      <td>{item.weight}</td>
                      <td>{item.weight_change_type}</td>
                      <td>{item.weight_freq}</td>
                      <td>{item.weight_changed_from}</td>
                      <td>{item.weight_changed_to}</td>
                      <td>{getLabel(item.id, "hrOptions", item.heart_rate_label)}</td>
                      <td>{getLabel(item.id, "bpOptions", item.bp_label)}</td>
                      <td>{getLabel(item.id, "stepOptions", item.step_label)}</td>
                      <td>{getLabel(item.id, "spo2Options", item.spo2_label)}</td>
                      <td>{item.sleep_deep_from}</td>
                      <td>{item.sleep_deep_to}</td>
                      <td>{item.sleep_light_from}</td>
                      <td>{item.sleep_light_to}</td>
                      <td>{item.sleep_middle_from}</td>
                      <td>{item.sleep_middle_to}</td>
                      <td>{item.agent_duration}</td>
                      <td>
                        <label className="switch" >
                        <input type="checkbox" checked={item.status === 'active'} onChange={() => handleToggleStatus(item.id)} />
                        <span className="slider round"></span>
                        </label>
                       </td>
                           
                        <td>
                            <button className="icon-btn" title="Edit" onClick={() => handleEdit(item.id)}>
                                <FaEdit color="green"/>
                            </button>
                            <button className="icon-btn" title="Delete" onClick={() => handleDelete(item.id)}>
                                <FaTrash color="red" />
                            </button>
                        </td>
                          </tr>
                                ))
                            ) : (
                                <tr>
                                    <td colSpan={12} style={{ textAlign: "center", color: "#888" }}>No agents found.</td>
                                </tr>
                            )}
                        </tbody>
                    </table>
                </div>
                <Pagination />
            </div>
        </div>
    </div>
);
};

export default AgentList;
