import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
  ResponsiveContainer
} from "recharts";

function ModelChart({ analytics }) {
  const data = analytics?.model_usage || [];

  return (
    <div className="chart-card">
      <h2>Model Usage</h2>

      {data.length === 0 ? (
        <p>No model usage data available.</p>
      ) : (
        <ResponsiveContainer width="100%" height={300}>
          <BarChart data={data}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="model" />
            <YAxis />
            <Tooltip />
            <Bar
              dataKey="requests"
              fill="#818cf8"
              name="Requests"
            />
          </BarChart>
        </ResponsiveContainer>
      )}
    </div>
  );
}

export default ModelChart;