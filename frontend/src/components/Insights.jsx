function Insights({ data }) {
  if (!data) return null;

  const icons = [
    "✅",
    "💰",
    "📈",
    "💵",
    "🏆",
    "🌍",
  ];

  return (
    <div className="mt-10">

      <h2 className="text-3xl font-bold mb-6">
        💡 AI Insights
      </h2>

      <div className="grid gap-4">

        {data.generated_insights.map((insight, index) => (

          <div
            key={index}
            className="bg-white rounded-xl shadow-lg p-5 hover:shadow-xl transition"
          >

            <div className="flex items-center gap-4">

              <div className="text-3xl">
                {icons[index] || "🤖"}
              </div>

              <p className="text-lg font-medium text-gray-700">
                {insight}
              </p>

            </div>

          </div>

        ))}

      </div>

    </div>
  );
}

export default Insights;