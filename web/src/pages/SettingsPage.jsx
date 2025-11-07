import './AgentForm.css';

import React, {
  useEffect,
  useState,
} from 'react';

import {
  FaEdit,
  FaTrash,
} from 'react-icons/fa';
import {
  useLocation,
  useNavigate,
} from 'react-router-dom';

import TopBar from '../components/TopBar';

const TABS = [
  { key: "hr", label: "Heart Rate" },
  { key: "bp", label: "BP Range" },
  { key: "spo2", label: "SpO₂ Range" },
  { key: "steps", label: "Steps Range" }, // Added Steps tab
];

const endpoints = {
  hr: "/settings/heart-rate",
  bp: "/settings/bp",
  spo2: "/settings/spo2",
  steps: "/settings/steps", // Backend endpoint for steps
};

const PAGE_SIZE = 10;

const SettingsPage = ({ initialTab = "hr" }) => {
  const location = useLocation();
  const navigate = useNavigate();
  // Use tab from location.state if present
  const [tab, setTab] = useState(
    location.state?.tab || initialTab
  );
  const [data, setData] = useState([]);
  const [editRow, setEditRow] = useState(null);
  const [form, setForm] = useState({});
  const [toast, setToast] = useState(null);
  const [page, setPage] = useState(1);

  // Fetch data for current tab
  const fetchData = async () => {
    const res = await fetch(`http://127.0.0.1:8000${endpoints[tab]}`);
    const d = await res.json();
    setData(d);
  };

  useEffect(() => {
    fetchData();
    setEditRow(null);
    setForm({});
    setPage(1); // Reset to first page on tab change
  }, [tab]);

  // Update tab if location.state changes (when navigating from TopBar)
  useEffect(() => {
    if (location.state?.tab && location.state.tab !== tab) {
      setTab(location.state.tab);
    }
    // eslint-disable-next-line
  }, [location.state]);

  // Handle create/edit form submit
  const handleSubmit = async (e) => {
    e.preventDefault();
    let url = `http://127.0.0.1:8000${endpoints[tab]}`;
    let method = "POST";
    if (editRow) {
      url += `/${editRow.id || editRow.rowid}`;
      method = "PUT";
    }
    await fetch(url, {
      method,
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(form),
    });
    setToast(editRow ? "Updated!" : "Created!");
    setTimeout(() => setToast(null), 1500);
    setEditRow(null);
    setForm({});
    fetchData();
  };

  // Handle delete
  const handleDelete = async (row) => {
    let url = `http://127.0.0.1:8000${endpoints[tab]}/${row.id || row.rowid}`;
    await fetch(url, { method: "DELETE" });
    setToast("Deleted!");
    setTimeout(() => setToast(null), 1500);
    fetchData();
  };

  // Render form fields based on tab
  const renderFields = () => {
    if (tab === "hr") {
      return (
        <>
          <input placeholder="Age Min" value={form.age_min || ""} onChange={e => setForm(f => ({ ...f, age_min: e.target.value }))} />
          <input placeholder="Age Max" value={form.age_max || ""} onChange={e => setForm(f => ({ ...f, age_max: e.target.value }))} />
          <input placeholder="Normal Min" value={form.normal_range_min || ""} onChange={e => setForm(f => ({ ...f, normal_range_min: e.target.value }))} />
          <input placeholder="Normal Max" value={form.normal_range_max || ""} onChange={e => setForm(f => ({ ...f, normal_range_max: e.target.value }))} />
          <input placeholder="Low RHR Min" value={form.low_rhr_min || ""} onChange={e => setForm(f => ({ ...f, low_rhr_min: e.target.value }))} />
          <input placeholder="Low RHR Max" value={form.low_rhr_max || ""} onChange={e => setForm(f => ({ ...f, low_rhr_max: e.target.value }))} />
          <input placeholder="High RHR" value={form.high_rhr || ""} onChange={e => setForm(f => ({ ...f, high_rhr: e.target.value }))} />
        </>
      );
    }
    if (tab === "bp") {
      return (
        <>
         <input placeholder="Age Min" value={form.age_min || ""} onChange={e => setForm(f => ({ ...f, age_min: e.target.value }))} />
<input placeholder="Age Max" value={form.age_max || ""} onChange={e => setForm(f => ({ ...f, age_max: e.target.value }))} />

{/* Normal */}
<input placeholder="Normal Sys Min" value={form.normal_sys_min || ""} onChange={e => setForm(f => ({ ...f, normal_sys_min: e.target.value }))} />
<input placeholder="Normal Sys Max" value={form.normal_sys_max || ""} onChange={e => setForm(f => ({ ...f, normal_sys_max: e.target.value }))} />
<input placeholder="Normal Dia Min" value={form.normal_dia_min || ""} onChange={e => setForm(f => ({ ...f, normal_dia_min: e.target.value }))} />
<input placeholder="Normal Dia Max" value={form.normal_dia_max || ""} onChange={e => setForm(f => ({ ...f, normal_dia_max: e.target.value }))} />

{/* Elevated */}
<input placeholder="Elevated Sys Min" value={form.elevated_sys_min || ""} onChange={e => setForm(f => ({ ...f, elevated_sys_min: e.target.value }))} />
<input placeholder="Elevated Sys Max" value={form.elevated_sys_max || ""} onChange={e => setForm(f => ({ ...f, elevated_sys_max: e.target.value }))} />
<input placeholder="Elevated Dia Min" value={form.elevated_dia_min || ""} onChange={e => setForm(f => ({ ...f, elevated_dia_min: e.target.value }))} />
<input placeholder="Elevated Dia Max" value={form.elevated_dia_max || ""} onChange={e => setForm(f => ({ ...f, elevated_dia_max: e.target.value }))} />

{/* Stage 1 */}
<input placeholder="Stage1 Sys Min" value={form.stage1_sys_min || ""} onChange={e => setForm(f => ({ ...f, stage1_sys_min: e.target.value }))} />
<input placeholder="Stage1 Sys Max" value={form.stage1_sys_max || ""} onChange={e => setForm(f => ({ ...f, stage1_sys_max: e.target.value }))} />
<input placeholder="Stage1 Dia Min" value={form.stage1_dia_min || ""} onChange={e => setForm(f => ({ ...f, stage1_dia_min: e.target.value }))} />
<input placeholder="Stage1 Dia Max" value={form.stage1_dia_max || ""} onChange={e => setForm(f => ({ ...f, stage1_dia_max: e.target.value }))} />

{/* Stage 2 */}
<input placeholder="Stage2 Sys Min" value={form.stage2_sys_min || ""} onChange={e => setForm(f => ({ ...f, stage2_sys_min: e.target.value }))} />
<input placeholder="Stage2 Sys Max" value={form.stage2_sys_max || ""} onChange={e => setForm(f => ({ ...f, stage2_sys_max: e.target.value }))} />
<input placeholder="Stage2 Dia Min" value={form.stage2_dia_min || ""} onChange={e => setForm(f => ({ ...f, stage2_dia_min: e.target.value }))} />
<input placeholder="Stage2 Dia Max" value={form.stage2_dia_max || ""} onChange={e => setForm(f => ({ ...f, stage2_dia_max: e.target.value }))} />

{/* Crisis */}
<input placeholder="Crisis Sys Min" value={form.crisis_sys_min || ""} onChange={e => setForm(f => ({ ...f, crisis_sys_min: e.target.value }))} />
<input placeholder="Crisis Sys Max" value={form.crisis_sys_max || ""} onChange={e => setForm(f => ({ ...f, crisis_sys_max: e.target.value }))} />
<input placeholder="Crisis Dia Min" value={form.crisis_dia_min || ""} onChange={e => setForm(f => ({ ...f, crisis_dia_min: e.target.value }))} />
<input placeholder="Crisis Dia Max" value={form.crisis_dia_max || ""} onChange={e => setForm(f => ({ ...f, crisis_dia_max: e.target.value }))} />

        </>
      );
    }
    if (tab === "spo2") {
      return (
        <>
          <input placeholder="Status" value={form.status || ""} onChange={e => setForm(f => ({ ...f, status: e.target.value }))} />
          <input placeholder="SpO₂ Min" value={form.spo2_min || ""} onChange={e => setForm(f => ({ ...f, spo2_min: e.target.value }))} />
          <input placeholder="SpO₂ Max" value={form.spo2_max || ""} onChange={e => setForm(f => ({ ...f, spo2_max: e.target.value }))} />
          <input placeholder="Typical Min" value={form.typical_min || ""} onChange={e => setForm(f => ({ ...f, typical_min: e.target.value }))} />
          <input placeholder="Typical Max" value={form.typical_max || ""} onChange={e => setForm(f => ({ ...f, typical_max: e.target.value }))} />
        </>
      );
    }
    if (tab === "steps") {
      return (
        <>
          <input placeholder="Age Min" value={form.age_min || ""} onChange={e => setForm(f => ({ ...f, age_min: e.target.value }))} />
          <input placeholder="Age Max" value={form.age_max || ""} onChange={e => setForm(f => ({ ...f, age_max: e.target.value }))} />
          <input placeholder="Sedentary Min" value={form.sedentary_min || ""} onChange={e => setForm(f => ({ ...f, sedentary_min: e.target.value }))} />
          <input placeholder="Sedentary Max" value={form.sedentary_max || ""} onChange={e => setForm(f => ({ ...f, sedentary_max: e.target.value }))} />
          <input placeholder="Moderately Active Min" value={form.moderately_active_min || ""} onChange={e => setForm(f => ({ ...f, moderately_active_min: e.target.value }))} />
          <input placeholder="Moderately Active Max" value={form.moderately_active_max || ""} onChange={e => setForm(f => ({ ...f, moderately_active_max: e.target.value }))} />
          <input placeholder="Highly Active" value={form.highly_active || ""} onChange={e => setForm(f => ({ ...f, highly_active: e.target.value }))} />
        </>
      );
    }
    return null;
  };

  // Pagination logic
  const totalPages = Math.ceil(data.length / PAGE_SIZE);
  const pagedData = data.slice((page - 1) * PAGE_SIZE, page * PAGE_SIZE);

  // Render table columns dynamically
  const renderTable = () => {
    if (!data.length) return <div style={{ color: "#888", margin: 16 }}>No data found.</div>;
    const cols = Object.keys(data[0]);
    return (
      <>
        <table className="agent-list-table">
          <thead>
            <tr>
              {cols.map(col => <th key={col}>{col}</th>)}
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            {pagedData.map(row => (
              <tr key={row.id || row.rowid}>
                {cols.map(col => <td key={col}>{row[col]}</td>)}
                <td>
                  <button
                    className="icon-btn"
                    title="Edit"
                    onClick={() => { setEditRow(row); setForm(row); }}
                  >
                    <FaEdit color="green" />
                  </button>
                  <button
                    className="icon-btn"
                    title="Delete"
                    onClick={() => handleDelete(row)}
                  >
                    <FaTrash color="red" />
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
        {totalPages > 1 && (
          <div style={{
            display: "flex",
            justifyContent: "center",
            alignItems: "center",
            margin: "18px 0 0 0",
            gap: 8
          }}>
            <button
              className="pagination-btn"
              onClick={() => setPage(p => Math.max(1, p - 1))}
              disabled={page === 1}
              style={{ minWidth: 36 }}
            >
              &lt;
            </button>
            {[...Array(totalPages)].map((_, idx) => (
              <button
                key={idx + 1}
                className={`pagination-btn${page === idx + 1 ? " selected" : ""}`}
                onClick={() => setPage(idx + 1)}
                style={{ minWidth: 36 }}
              >
                {idx + 1}
              </button>
            ))}
            <button
              className="pagination-btn"
              onClick={() => setPage(p => Math.min(totalPages, p + 1))}
              disabled={page === totalPages}
              style={{ minWidth: 36 }}
            >
              &gt;
            </button>
          </div>
        )}
      </>
    );
  };

  return (
    <div style={{ minHeight: "100vh", background: "#f4f7fa" }}>
      <TopBar onMenuClick={(menu) => {
        if (menu === "logout") navigate("/login");
        if (menu === "hr") setTab("hr");
        if (menu === "bp") setTab("bp");
        if (menu === "spo2") setTab("spo2");
        if (menu === "steps") setTab("steps");
      }} />
      <div style={{ maxWidth: 1100, margin: "30px auto", background: "#fff", borderRadius: 10, padding: 24, boxShadow: "0 2px 10px #0001" }}>
        <div className="settings-tabs">
          {TABS.map(t => (
            <button
              key={t.key}
              className={`settings-tab-btn${tab === t.key ? " selected" : ""}`}
              onClick={() => setTab(t.key)}
              type="button"
            >
              {t.label}
            </button>
          ))}
        </div>
        <div style={{ marginBottom: 18 }}>
          <form onSubmit={handleSubmit} style={{ display: "flex", gap: 12, flexWrap: "wrap" }}>
            {renderFields()}
            <button type="submit" className="agent-list-button">
              {editRow ? "Update" : "Create"}
            </button>
            {editRow && (
              <button type="button" className="agent-list-button" style={{ background: "#aaa" }} onClick={() => { setEditRow(null); setForm({}); }}>
                Cancel
              </button>
            )}
          </form>
        </div>
        {toast && (
          <div style={{
            background: "#43a047",
            color: "#fff",
            padding: "10px 24px",
            borderRadius: "6px",
            marginBottom: 18,
            fontWeight: 500,
            boxShadow: "0 2px 8px #0002"
          }}>
            {toast}
          </div>
        )}
        {renderTable()}
      </div>
    </div>
  );
};

export default SettingsPage;
