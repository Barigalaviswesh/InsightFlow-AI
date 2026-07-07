function StatCard({ title, value, color }) {
  return (
    <div
      className={`${color} rounded-xl shadow-lg p-6 hover:scale-105 transition duration-300`}
    >
      <p className="text-white text-sm font-medium">
        {title}
      </p>

      <h1 className="text-white text-5xl font-bold mt-4">
        {value}
      </h1>
    </div>
  );
}

export default StatCard;