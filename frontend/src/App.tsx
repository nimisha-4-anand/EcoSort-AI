import { useEffect, useMemo, useState } from "react";
import { Bar, BarChart, CartesianGrid, Legend, Pie, PieChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { get, post } from "./api";

type Page = "dashboard" | "classify" | "knowledge" | "disposal" | "recycling" | "history" | "monitor" | "analytics" | "about";
type Result = { status?: string; data?: Record<string, unknown>; message?: string; error_category?: string };

const nav: { id: Page; label: string; icon: string }[] = [
  { id: "dashboard", label: "Dashboard", icon: "▦" },
  { id: "classify", label: "Smart Classification", icon: "◉" },
  { id: "knowledge", label: "Knowledge Search", icon: "⌕" },
  { id: "disposal", label: "Disposal Guide", icon: "♻" },
  { id: "recycling", label: "Recycling Checker", icon: "↻" },
  { id: "history", label: "Classification History", icon: "≡" },
  { id: "monitor", label: "Tool Monitor", icon: "▣" },
  { id: "analytics", label: "Analytics & Reports", icon: "◫" },
  { id: "about", label: "About Project", icon: "i" },
];

function ResultCard({ result }: { result: Result | null }) {
  if (!result) return null;
  if (result.status === "REJECTED" || result.status === "FAILED") {
    return <div className="alert error">{result.message || "The request could not be completed."}</div>;
  }
  const data = result.data || {};
  if (data.status === "NO_RESULT") return <div className="alert warning">{String(data.message || "No matching result.")}</div>;
  return (
    <div className="result-card">
      <div className="result-title">{String(data.waste_item || data.material || data.category || "Result")}</div>
      {Object.entries(data).filter(([key]) => !["status", "matching_status"].includes(key)).map(([key, value]) => (
        <div className="data-row" key={key}><span>{key.replace(/_/g, " ")}</span><strong>{typeof value === "boolean" ? (value ? "Yes" : "No") : String(value)}</strong></div>
      ))}
    </div>
  );
}

function QueryPage({ title, subtitle, endpoint, placeholder, action }: { title: string; subtitle: string; endpoint: string; placeholder: string; action: string }) {
  const [query, setQuery] = useState("");
  const [result, setResult] = useState<Result | null>(null);
  const [loading, setLoading] = useState(false);
  const submit = async () => {
    if (!query.trim()) return;
    setLoading(true);
    setResult(null);
    try { setResult(await post(endpoint, query)); }
    catch (error) { setResult({ status: "FAILED", message: error instanceof Error ? error.message : "Request failed" }); }
    finally { setLoading(false); }
  };
  return (
    <section>
      <PageHeader title={title} subtitle={subtitle} />
      <div className="query-box">
        <label>{action}</label>
        <div className="search-row"><input value={query} onChange={e => setQuery(e.target.value)} onKeyDown={e => e.key === "Enter" && submit()} placeholder={placeholder} /><button onClick={submit} disabled={loading || !query.trim()}>{loading ? "Processing..." : action}</button></div>
      </div>
      <ResultCard result={result} />
    </section>
  );
}

function PageHeader({ title, subtitle }: { title: string; subtitle: string }) {
  return <header className="page-header"><div><h1>{title}</h1><p>{subtitle}</p></div></header>;
}

function Dashboard({ onNavigate }: { onNavigate: (page: Page) => void }) {
  const [stats, setStats] = useState<Record<string, unknown>>({});
  const [history, setHistory] = useState<Array<Record<string, unknown>>>([]);
  const [query, setQuery] = useState("");
  const [result, setResult] = useState<Result | null>(null);
  const load = async () => {
    try {
      const [s, h] = await Promise.all([get("/api/dashboard/stats"), get("/api/history")]);
      setStats(s); setHistory(h);
    } catch { /* polling will retry */ }
  };
  useEffect(() => { load(); const id = window.setInterval(load, 5000); return () => clearInterval(id); }, []);
  const classify = async () => {
    if (!query.trim()) return;
    setResult(await post("/api/classify", query));
    load();
  };
  const categoryData = Object.entries((stats.category_distribution as Record<string, number>) || {}).map(([name, value]) => ({ name, value }));
  return (
    <section>
      <PageHeader title="Good morning, EcoSort user" subtitle="Live waste-management performance from your database." />
      <div className="quick"><input value={query} onChange={e => setQuery(e.target.value)} placeholder="Quick classify: plastic bottle" /><button onClick={classify}>Classify now</button></div>
      <ResultCard result={result} />
      <div className="stat-grid">
        <Stat label="Total queries" value={String(stats.total_queries || 0)} tone="green" />
        <Stat label="Classified items" value={String(stats.total_classified || 0)} tone="blue" />
        <Stat label="Recyclable" value={String(stats.recyclable || 0)} tone="purple" />
        <Stat label="Recycling rate" value={`${stats.recycling_percentage || 0}%`} tone="orange" />
      </div>
      <div className="chart-grid">
        <div className="panel"><h3>Waste category distribution</h3>{categoryData.length ? <ResponsiveContainer height={230}><PieChart><Pie data={categoryData} dataKey="value" nameKey="name" innerRadius={55} outerRadius={85} fill="#16a34a" label /> <Tooltip /></PieChart></ResponsiveContainer> : <Empty>No classifications yet</Empty>}</div>
        <div className="panel"><h3>Recent classifications</h3>{history.length ? history.slice(0, 6).map((row, i) => <div className="history-line" key={i}><span>{String(row.waste_item)}</span><b>{String(row.category)}</b></div>) : <Empty>No recent activity</Empty>}</div>
      </div>
      <button className="link-button" onClick={() => onNavigate("classify")}>Open smart classification →</button>
    </section>
  );
}

function Stat({ label, value, tone }: { label: string; value: string; tone: string }) {
  return <div className={`stat ${tone}`}><span>{label}</span><strong>{value}</strong></div>;
}

function Empty({ children }: { children: React.ReactNode }) {
  return <div className="empty">{children}</div>;
}

function HistoryPage() {
  const [rows, setRows] = useState<Array<Record<string, unknown>>>([]);
  useEffect(() => { get("/api/history").then(setRows).catch(() => setRows([])); }, []);
  const download = () => {
    const csv = ["waste_item,category,bin_name,recyclable,confidence,created_at", ...rows.map(r => [r.waste_item, r.category, r.bin_name, r.recyclable, r.confidence, r.created_at].join(","))].join("\n");
    const link = document.createElement("a"); link.href = URL.createObjectURL(new Blob([csv], { type: "text/csv" })); link.download = "ecosort-history.csv"; link.click();
  };
  return <section><PageHeader title="Classification History" subtitle="Persistent records from the SQLite database." /><button onClick={download} disabled={!rows.length}>Download CSV</button><div className="table-wrap"><table><thead><tr><th>Waste item</th><th>Category</th><th>Bin</th><th>Confidence</th></tr></thead><tbody>{rows.map((r, i) => <tr key={i}><td>{String(r.waste_item)}</td><td>{String(r.category)}</td><td>{String(r.bin_name)}</td><td>{Math.round(Number(r.confidence) * 100)}%</td></tr>)}</tbody></table>{!rows.length && <Empty>No history recorded</Empty>}</div></section>;
}

function MonitorPage() {
  const [rows, setRows] = useState<Array<Record<string, unknown>>>([]);
  useEffect(() => { get("/api/logs").then(setRows).catch(() => setRows([])); }, []);
  return <section><PageHeader title="Tool Execution Monitor" subtitle="Latest backend tool calls, attempts, and fallbacks." /><div className="table-wrap"><table><thead><tr><th>Tool</th><th>Status</th><th>Attempts</th><th>Fallback</th></tr></thead><tbody>{rows.map((r, i) => <tr key={i}><td>{String(r.tool_name)}</td><td><span className={`badge ${String(r.status).toLowerCase()}`}>{String(r.status)}</span></td><td>{String(r.attempts)}</td><td>{r.fallback_used ? "Yes" : "No"}</td></tr>)}</tbody></table>{!rows.length && <Empty>No tool executions yet</Empty>}</div></section>;
}

function AnalyticsPage() {
  const [data, setData] = useState<Record<string, unknown>>({});
  useEffect(() => { get("/api/analytics").then(setData).catch(() => setData({})); }, []);
  const usage = Object.entries((data.tool_usage_distribution as Record<string, number>) || {}).map(([name, value]) => ({ name, value }));
  return <section><PageHeader title="Analytics & Reports" subtitle="Reliability metrics calculated from actual backend records." /><div className="stat-grid"><Stat label="Total interactions" value={String(data.total_interactions || 0)} tone="green" /><Stat label="Success rate" value={`${data.success_rate || 0}%`} tone="blue" /><Stat label="Retry count" value={String(data.retry_count || 0)} tone="purple" /><Stat label="Security pass rate" value={`${data.security_pass_rate || 0}%`} tone="orange" /></div><div className="panel"><h3>Tool usage distribution</h3>{usage.length ? <ResponsiveContainer height={270}><BarChart data={usage}><CartesianGrid strokeDasharray="3 3" /><XAxis dataKey="name" /><YAxis allowDecimals={false} /><Tooltip /><Legend /><Bar dataKey="value" fill="#0f6b45" /></BarChart></ResponsiveContainer> : <Empty>No usage recorded</Empty>}</div></section>;
}

function AboutPage() {
  return <section><PageHeader title="About EcoSort AI" subtitle="A transparent academic demonstration." /><div className="about-grid"><div className="panel"><h2>Project purpose</h2><p>EcoSort AI combines four backend tools with a structured execution engine to provide defensible waste-management guidance.</p><h3>Data note</h3><p>Knowledge entries are sample data for demonstration. Confirm local municipal rules before disposal.</p></div><div className="panel"><h2>Architecture</h2><ul><li>FastAPI REST + WebSocket backend</li><li>SQLite with SQLAlchemy persistence</li><li>Centralized tool registry and authorization</li><li>React + TypeScript responsive interface</li><li>Recharts database-driven analytics</li></ul></div></div></section>;
}

export default function App() {
  const [page, setPage] = useState<Page>("dashboard");
  const [menu, setMenu] = useState(false);
  const content = useMemo(() => {
    switch (page) {
      case "classify": return <QueryPage title="Smart Waste Classification" subtitle="Identify a known waste item using the centralized classifier." endpoint="/api/classify" placeholder="Example: plastic bottle" action="Classify" />;
      case "knowledge": return <QueryPage title="Waste Knowledge Search" subtitle="Search structured category descriptions." endpoint="/api/knowledge/search" placeholder="Example: What is hazardous waste?" action="Search" />;
      case "disposal": return <QueryPage title="Disposal Guide" subtitle="Get preparation, handling, and bin guidance." endpoint="/api/disposal/guide" placeholder="Example: How should I dispose of a battery?" action="Get guide" />;
      case "recycling": return <QueryPage title="Recycling Checker" subtitle="Check whether a known material is recyclable." endpoint="/api/recycling/check" placeholder="Example: Can I recycle newspaper?" action="Check" />;
      case "history": return <HistoryPage />;
      case "monitor": return <MonitorPage />;
      case "analytics": return <AnalyticsPage />;
      case "about": return <AboutPage />;
      default: return <Dashboard onNavigate={setPage} />;
    }
  }, [page]);
  return <div className="app-shell"><aside className={menu ? "sidebar open" : "sidebar"}><div className="brand"><span>♻</span><strong>EcoSort <em>AI</em></strong></div><nav>{nav.map(item => <button key={item.id} className={page === item.id ? "active" : ""} onClick={() => { setPage(item.id); setMenu(false); }}><span>{item.icon}</span>{item.label}</button>)}</nav><div className="sidebar-note">Smart Waste Segregation Assistant</div></aside><main><button className="menu-button" onClick={() => setMenu(!menu)}>☰</button>{content}</main></div>;
}

