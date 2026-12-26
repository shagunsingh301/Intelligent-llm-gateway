import { useState } from "react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";

function QueryPlayground() {
  const [query, setQuery] = useState("");
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  function handleClear() {
  setQuery("");
  setResult(null);
  setError("");
}


  async function handleSubmit(e) {
    e.preventDefault();

    if (query.trim().length < 3) {
      setError("Please enter at least 3 characters.");
      return;
    }

    const controller = new AbortController();

    // Stop waiting after 30 seconds
    const timeout = setTimeout(() => {
      controller.abort();
    }, 30000);

    try {
      setLoading(true);
      setError("");
      setResult(null);

      const response = await fetch(
        "http://127.0.0.1:8000/ask",
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({
            query: query.trim(),
          }),
          signal: controller.signal,
        }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          data.detail || "Request failed"
        );
      }

      setResult(data);

      window.dispatchEvent(
        new Event("gateway-data-updated")
      );

    } catch (err) {
      if (err.name === "AbortError") {
        setError(
          "Request timed out. Please try again."
        );
      } else {
        setError(
          err.message || "Something went wrong."
        );
      }
    } finally {
      clearTimeout(timeout);
      setLoading(false);
    }
  }

  return (
    <section className="playground">
      <h2>Try the Gateway</h2>

      <p>
        Submit a question and see how the gateway processes it.
      </p>

      <form onSubmit={handleSubmit}>
        <textarea
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          placeholder="Ask something..."
          rows={4}
          maxLength={500}
          disabled={loading}
        />

        <div className="playground-actions">
  <button type="submit" disabled={loading}>
    {loading ? "Processing..." : "Send Query"}
  </button>

  <button
    type="button"
    onClick={handleClear}
    disabled={loading}
  >
    Clear
  </button>
</div>
      </form>

      {error && (
        <p className="error-message">{error}</p>
      )}

      {result && (
        <div className="result-card">
          <h3>AI Response</h3>

          <div className="markdown-answer">
            <ReactMarkdown remarkPlugins={[remarkGfm]}>
              {result.answer}
            </ReactMarkdown>
          </div>

          <div className="result-details">
            <span>Model: {result.model}</span>
            <span>
              Cache: {result.cache_hit ? "HIT" : "MISS"}
            </span>
            <span>Input Tokens: {result.input_tokens}</span>
            <span>Output Tokens: {result.output_tokens}</span>
            <span>Latency: {result.latency_ms} ms</span>
            <span>Cost: ${result.estimated_cost}</span>
          </div>
        </div>
      )}
    </section>
  );
}

export default QueryPlayground;
