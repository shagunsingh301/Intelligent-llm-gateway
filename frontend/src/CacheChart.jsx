import {
  PieChart,
  Pie,
  Cell,
  Tooltip,
  Legend,
  ResponsiveContainer
} from "recharts";

function CacheChart({ analytics }) {
  const data = [
    {
      name: "Cache Hits",
      value: analytics?.cache_hits || 0
    },
    {
      name: "Cache Misses",
      value: analytics?.cache_misses || 0
    }
  ];

  const COLORS = ["#22c55e", "#f97316"];

  return (
    <div className="chart-card">
      <h2>Cache Performance</h2>

      <ResponsiveContainer width="100%" height={300}>
        <PieChart>
          <Pie
            data={data}
            dataKey="value"
            nameKey="name"
            cx="50%"
            cy="50%"
            outerRadius={100}
            label
          >
            {data.map((entry, index) => (
              <Cell
                key={entry.name}
                fill={COLORS[index]}
              />
            ))}
          </Pie>

          <Tooltip />
          <Legend />
        </PieChart>
      </ResponsiveContainer>
    </div>
  );
}

export default CacheChart;