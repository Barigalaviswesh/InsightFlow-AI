function Charts({ data }) {
  if (!data) return null;

  const titles = [
    "📊 Sales by Product",
    "📈 Sales Trend",
    "🥧 Sales by Region",
    "📉 Profit Distribution",
  ];

  return (
    <div className="mt-10">

      <h2 className="text-3xl font-bold mb-6">
        📊 Generated Charts
      </h2>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">

        {data.generated_charts.map((chart, index) => {

          // Extract only the filename
          const filename = chart.split(/[/\\]/).pop();

          return (
            <div
              key={index}
              className="bg-white rounded-xl shadow-lg p-5 hover:shadow-xl transition"
            >

              <h3 className="text-xl font-semibold mb-4">
                {titles[index]}
              </h3>

              <img
                src={`http://127.0.0.1:8000/static/charts/${filename}`}
                alt={titles[index]}
                className="rounded-lg w-full"
              />

            </div>
          );
        })}

      </div>

    </div>
  );
}

export default Charts;