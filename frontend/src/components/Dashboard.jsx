import StatCard from "./StatCard";

function Dashboard({ data }) {
  if (!data) return null;

  const totalMissing = Object.values(
    data.analysis.missing_values
  ).reduce((a, b) => a + b, 0);

  return (
    <div className="mt-10">

      <h2 className="text-3xl font-bold mb-6">
        Dashboard
      </h2>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">

        <StatCard
          title="Total Rows"
          value={data.analysis.rows}
          color="bg-blue-600"
        />

        <StatCard
          title="Columns"
          value={data.analysis.columns}
          color="bg-green-600"
        />

        <StatCard
          title="Missing Values"
          value={totalMissing}
          color="bg-orange-500"
        />

        <StatCard
          title="Duplicates"
          value={data.analysis.duplicate_rows}
          color="bg-purple-600"
        />

      </div>

    </div>
  );
}

export default Dashboard;