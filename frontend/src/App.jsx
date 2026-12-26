import { useEffect, useState } from "react";
import "./App.css";
import CacheChart from "./CacheChart";

function App() {
  const [analytics, setAnalytics] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  async function fetchAnalytics() {
    try {
      setLoading(true);
      setError("");

      const response = await fetch("http://127.0.0.1:8000/analytics");

      if (!response.ok) {
        throw new Error("Failed to fetch analytics");
      }

      const data = await response.json();
      console.log("Analytics received:", data);
      setAnalytics(data);

    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    fetchAnalytics();
  }, []);

  if (loading) {
    return <h2 className="message">Loading analytics...</h2>;
  }

  if (error) {
    return (
      <div className="message">
        <h2>Unable to connect to backend</h2>
        <p>{error}</p>
        <button onClick={fetchAnalytics}>Retry</button>
      </div>
    );
  }

  const cards = [
    {
      title: "Total Requests",
      value: analytics.total_requests,
    },
    {
      title: "Cache Hit Rate",
      value: `${analytics.cache_hit_rate_percent}%`,
    },
    {
      title: "Total Tokens",
      value: analytics.total_tokens.toLocaleString(),
    },
    {
      title: "Estimated Cost",
      value: `$${analytics.total_estimated_cost_usd}`,
    },
    {
      title: "Average Latency",
      value: `${analytics.average_latency_ms} ms`,
    },
    {
      title: "Cache Hits",
      value: analytics.cache_hits,
    },
  ];

  return (
    <div className="dashboard">

      <header className="header">
        <div>
          <h1>Intelligent LLM Gateway</h1>
          <p>Semantic Caching & Cost-Aware Routing</p>
        </div>

        <button onClick={fetchAnalytics}>
          Refresh Data
        </button>
      </header>

      <section className="stats-grid">
        {cards.map((card) => (
          <div className="stat-card" key={card.title}>
            <p>{card.title}</p>
            <h2>{card.value}</h2>
          </div>
        ))}
      </section>

      <section className="summary">
        <h2>Request Summary</h2>
        <CacheChart analytics={analytics} />

        <p>
          Cache Misses: <strong>{analytics.cache_misses}</strong>
        </p>

        <p>
          Cache Hits: <strong>{analytics.cache_hits}</strong>
        </p>

        <p>
          Average Latency: <strong>{analytics.average_latency_ms} ms</strong>
        </p>
      </section>

    </div>
  );
}

export default App;