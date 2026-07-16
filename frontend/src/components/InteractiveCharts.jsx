import { useEffect, useRef } from "react";

export default function InteractiveCharts({ charts }) {
  if (!charts || charts.length === 0) return null;

  return (
    <div className="mt-8 space-y-8">
      <h3 className="text-xl font-bold text-white tracking-wide">Interactive Visualizations</h3>
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        {charts.map((chart) => (
          <PlotlyRenderer key={chart.id} chart={chart} />
        ))}
      </div>
    </div>
  );
}

function PlotlyRenderer({ chart }) {
  const containerRef = useRef(null);

  useEffect(() => {
    if (containerRef.current && window.Plotly) {
      const darkLayout = {
        paper_bgcolor: "rgba(15, 23, 42, 0.6)", // slate-900 with alpha
        plot_bgcolor: "rgba(15, 23, 42, 0.1)",
        font: { color: "#94a3b8", family: "Inter, sans-serif" }, // slate-400
        xaxis: { gridcolor: "#334155", zerolinecolor: "#334155" }, // slate-700
        yaxis: { gridcolor: "#334155", zerolinecolor: "#334155" },
        title: { font: { size: 14, color: "#f8fafc" } }, // slate-50
        responsive: true
      };

      const mergedLayout = {
        ...chart.layout,
        ...darkLayout,
        title: chart.title
      };

      window.Plotly.newPlot(containerRef.current, chart.data, mergedLayout, {
        responsive: true,
        displayModeBar: true,
        displaylogo: false
      });
    }
  }, [chart]);

  return (
    <div className="rounded-xl border border-slate-800 bg-slate-900/40 p-5 shadow-lg backdrop-blur-md">
      <div ref={containerRef} className="w-full h-80"></div>
    </div>
  );
}
