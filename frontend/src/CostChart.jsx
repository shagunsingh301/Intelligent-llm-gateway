import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
  ResponsiveContainer
} from "recharts";

function CostChart({ analytics }) {
  const data = analytics?.model_usage || [];

  return (
    <div className="chart-card">
      <h2>Estimated Cost by Model</h2>

      {data.length === 0 ? (
        <p>No cost data available.</p>
      ) : (
        <ResponsiveContainer width="100%" height={300}>
          <BarChart data={data}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="model" />
            <YAxis />
            <Tooltip
              formatter={(value) => [
                `$${Number(value).toFixed(10)}`,
                "Estimated Cost"
              ]}
            />
            <Bar
              dataKey="estimated_cost_usd"
              fill="#22c55e"
              name="Estimated Cost"
            />
          </BarChart>
        </ResponsiveContainer>
      )}
    </div>
  );
}

export default CostChart;