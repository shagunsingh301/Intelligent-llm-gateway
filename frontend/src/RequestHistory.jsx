import { useEffect, useState } from "react";

function RequestHistory() {
  const [requests, setRequests] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  async function fetchRequests(showLoader = false) {
    try {
      if (showLoader) {
        setLoading(true);
      }

      const response = await fetch(
        "http://127.0.0.1:8000/requests"
      );

      if (!response.ok) {
        throw new Error("Unable to fetch request history");
      }

      const data = await response.json();

      setRequests(data);
      setError("");

    } catch (err) {
      setError(err.message);
    } finally {
      if (showLoader) {
        setLoading(false);
      }
    }
  }

  useEffect(() => {
    fetchRequests(true);

    const handleUpdate = () => {
      fetchRequests(false);
    };

    window.addEventListener(
      "gateway-data-updated",
      handleUpdate
    );

    return () => {
      window.removeEventListener(
        "gateway-data-updated",
        handleUpdate
      );
    };
  }, []);

  return (
    <div className="history-card">

      <div className="history-header">
        <h2>Recent Request History</h2>

        <button onClick={() => fetchRequests(true)}>
          Refresh History
        </button>
      </div>

      {loading && <p>Loading requests...</p>}

      {error && <p className="error-message">{error}</p>}

      {!loading && !error && requests.length === 0 && (
        <p>No requests found.</p>
      )}

      {!loading && !error && requests.length > 0 && (
        <div className="table-container">
          <table>
            <thead>
              <tr>
                <th>Query</th>
                <th>Model</th>
                <th>Cache</th>
                <th>Tokens</th>
                <th>Latency</th>
                <th>Estimated Cost</th>
              </tr>
            </thead>

            <tbody>
              {requests.map((request) => (
                <tr key={request.id}>
                  <td>{request.query}</td>
                  <td>{request.model}</td>

                  <td>
                    <span className={request.cache_hit ? "hit" : "miss"}>
                      {request.cache_hit ? "HIT" : "MISS"}
                    </span>
                  </td>

                  <td>
                    {request.input_tokens + request.output_tokens}
                  </td>

                  <td>
                    {Number(request.latency_ms).toFixed(2)} ms
                  </td>

                  <td>
                    ${Number(request.estimated_cost || 0).toFixed(8)}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}

export default RequestHistory;
