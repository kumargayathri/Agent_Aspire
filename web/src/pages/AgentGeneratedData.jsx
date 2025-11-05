import './AgentForm.css'; // for pagination/footer/table styles

import React, {
  useEffect,
  useState,
} from 'react';

import {
  useNavigate,
  useParams,
} from 'react-router-dom';

import TopBar from '../components/TopBar';
import AgentSidebar from './AgentSidebar';

const PAGE_SIZE = 10;

const AgentGeneratedData = () => {
  const { id } = useParams();
  const navigate = useNavigate();
  const [data, setData] = useState([]);
  const [agent, setAgent] = useState(null);
  const [page, setPage] = useState(1);

  useEffect(() => {
    fetch(`http://127.0.0.1:8000/agents/${id}/generated-data`)
      .then(res => res.json())
      .then(setData);
    fetch(`http://127.0.0.1:8000/agents/${id}`)
      .then(res => res.json())
      .then(setAgent);
    setPage(1);
  }, [id]);

  const totalPages = Math.ceil(data.length / PAGE_SIZE);
  const pagedData = data.slice((page - 1) * PAGE_SIZE, page * PAGE_SIZE);

  // Professional Pagination component (same as AgentList)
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

  const columns = data.length > 0 ? Object.keys(data[0]) : [];

  return (
    <div style={{ display: "flex", flexDirection: "column", minHeight: "100vh", background: "#f4f7fa" }}>
      <TopBar />
      <div style={{ display: "flex", flex: 1, minHeight: 0 }}>
        <AgentSidebar selectedAgent={Number(id)} />
        <div className="agent-form-container" style={{ flex: 1 }}>
          <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between" }}>
            <h2 style={{ margin: 0 }}>
              Generated Data {agent && agent.name ? `for ${agent.name}` : ""}
            </h2>
            <button className="agent-list-button" onClick={() => navigate("/agent-list")}>
              Back to Agents
            </button>
          </div>
          <div className="agent-list-table-wrapper">
            <table className="agent-list-table">
              <thead>
                <tr>
                  {columns.map(col => (
                    <th key={col}>{col}</th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {pagedData.length > 0 ? (
                  pagedData.map((row, idx) => (
                    <tr key={row.id || idx}>
                      {columns.map(col => (
                        <td key={col}>{String(row[col])}</td>
                      ))}
                    </tr>
                  ))
                ) : (
                  <tr>
                    <td colSpan={columns.length} style={{ textAlign: "center", color: "#888" }}>
                      No generated data found.
                    </td>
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

export default AgentGeneratedData;
