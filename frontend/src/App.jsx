import { useEffect, useState } from "react";
import "./App.css";

import CacheChart from "./CacheChart";
import ModelChart from "./ModelChart";
import CostChart from "./CostChart";
import RequestHistory from "./RequestHistory";
import QueryPlayground from "./QueryPlayground";

function App() {
  const [analytics, setAnalytics] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [systemOnline, setSystemOnline] = useState(false);

  // Check whether FastAPI backend is running
  async function checkBackendHealth() {
    try {
      const response = await fetch(
        "http://127.0.0.1:8000/health"
      );

      if (!response.ok) {
        throw new Error("Backend unavailable");
      }

      const data = await response.json();

      setSystemOnline(data.status === "healthy");
    } catch {
      setSystemOnline(false);
    }
  }

  // Fetch analytics from backend
  async function fetchAnalytics(showLoader = false) {
    try {
      if (showLoader) {
        setLoading(true);
      }

      setError("");

      const response = await fetch(
        "http://127.0.0.1:8000/analytics"
      );

      if (!response.ok) {
        throw new Error("Failed to fetch analytics");
      }

      const data = await response.json();

      setAnalytics(data);
    } catch (err) {
      setError(err.message);
    } finally {
      if (showLoader) {
        setLoading(false);
      }
    }
  }

  // Initial loading, health checks and automatic updates
  useEffect(() => {
    fetchAnalytics(true);
    checkBackendHealth();

    const healthInterval = setInterval(
      checkBackendHealth,
      10000
    );

    const handleUpdate = () => {
      fetchAnalytics(false);
    };

    window.addEventListener(
      "gateway-data-updated",
      handleUpdate
    );

    return () => {
      clearInterval(healthInterval);

      window.removeEventListener(
        "gateway-data-updated",
        handleUpdate
      );
    };
  }, []);

  if (loading) {
    return <h2 className="message">Loading analytics...</h2>;
  }

  if (error) {
    return (
      <div className="message">
        <h2>Unable to connect to backend</h2>
        <p>{error}</p>

        <button onClick={() => fetchAnalytics(true)}>
          Retry
        </button>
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
    {
      title: "Cache Misses",
      value: analytics.cache_misses,
    },
  ];

  return (
    <div className="dashboard">

      {/* Dashboard Header */}
      <header className="header">
        <div>
          <h1>Intelligent LLM Gateway</h1>
          <p>Semantic Caching & Cost-Aware Routing</p>
        </div>

        <div className="header-actions">
          <span
            className={`status-badge ${
              systemOnline ? "online" : "offline"
            }`}
          >
            <span className="status-dot"></span>
            {systemOnline
              ? "System Online"
              : "System Offline"}
          </span>

          <button onClick={() => fetchAnalytics()}>
            Refresh Data
          </button>
        </div>
      </header>

      {/* Query Playground */}
      <QueryPlayground />

      {/* Statistics Cards */}
      <section className="stats-grid">
        {cards.map((card) => (
          <div className="stat-card" key={card.title}>
            <p>{card.title}</p>
            <h2>{card.value}</h2>
          </div>
        ))}
      </section>

      {/* Analytics Section */}
      <section className="summary">
        <h2>Request Summary</h2>

        <div className="charts-grid">
          <CacheChart analytics={analytics} />
          <ModelChart analytics={analytics} />
          <CostChart analytics={analytics} />
        </div>

        {/* Request History */}
        <RequestHistory />

        <p>
          Cache Misses:{" "}
          <strong>{analytics.cache_misses}</strong>
        </p>

        <p>
          Cache Hits:{" "}
          <strong>{analytics.cache_hits}</strong>
        </p>

        <p>
          Average Latency:{" "}
          <strong>{analytics.average_latency_ms} ms</strong>
        </p>
      </section>

    </div>
  );
}

export default App;