import { useState } from "react";
import api from "../api/api";
import FileUpload from "../components/FileUpload";
import InteractiveCharts from "../components/InteractiveCharts";
import { FiTrendingUp, FiSettings, FiCheck, FiDownload } from "react-icons/fi";

export default function DashboardPage() {
  const [dataset, setDataset] = useState(null);
  const [analysis, setAnalysis] = useState(null);
  const [charts, setCharts] = useState([]);
  const [loading, setLoading] = useState(false);
  const [reportLoading, setReportLoading] = useState(false);

  const handleDatasetReady = async (datasetData) => {
    setDataset(datasetData);
    setLoading(true);
    try {
      // 1. Fetch analysis details
      const analysisRes = await api.get(`/api/v1/analysis/dataset/${datasetData.id}`);
      setAnalysis(analysisRes.data);

      // 2. Fetch chart structures
      const chartsRes = await api.get(`/api/v1/analysis/dataset/${datasetData.id}/charts`);
      setCharts(chartsRes.data.charts);
    } catch (err) {
      console.error(err);
      alert("Failed to load profiling analysis metadata.");
    } finally {
      setLoading(false);
    }
  };

  const handleDownloadReport = async (format) => {
    if (!dataset) return;
    setReportLoading(true);
    try {
      // Step 1: generate the report and get its ID
      const generateRes = await api.post(
        `/api/v1/reports/generate?dataset_id=${dataset.id}&report_type=${format}`
      );
      const reportId = generateRes.data.id;

      // Step 2: download via axios so the Authorization header is included
      const downloadRes = await api.get(`/api/v1/reports/${reportId}/download`, {
        responseType: "blob",
      });

      // Step 3: trigger browser download using a blob URL
      const ext = format.toLowerCase() === "excel" ? "xlsx" : format.toLowerCase();
      const filename = `report_${dataset.id}.${ext}`;
      const url = window.URL.createObjectURL(new Blob([downloadRes.data]));
      const link = document.createElement("a");
      link.href = url;
      link.setAttribute("download", filename);
      document.body.appendChild(link);
      link.click();
      link.remove();
      window.URL.revokeObjectURL(url);
    } catch (err) {
      console.error(err);
      alert(err.response?.data?.error?.message || "Error generating report file.");
    } finally {
      setReportLoading(false);
    }
  };

  return (
    <div className="flex-1 overflow-y-auto bg-slate-950 p-6 md:p-8 text-white">
      {/* Upper Welcome Header */}
      <header className="mb-8 flex flex-col justify-between gap-4 sm:flex-row sm:items-center">
        <div>
          <h1 className="text-3xl font-extrabold tracking-tight">Analytics Dashboard</h1>
          <p className="text-sm text-slate-400">Process spreadsheets and extract instant visual reports.</p>
        </div>
      </header>

      {/* Upload and Meta widgets */}
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
        <div className="lg:col-span-2">
          <FileUpload onUploadSuccess={handleDatasetReady} />
        </div>
        
        {/* Quick Help Card */}
        <div className="rounded-2xl border border-slate-800 bg-slate-900/30 p-6 shadow-xl backdrop-blur-md">
          <h2 className="text-lg font-bold text-white tracking-wide">Platform Status</h2>
          <div className="mt-4 space-y-3.5">
            <div className="flex items-center gap-3">
              <span className="flex h-6 w-6 items-center justify-center rounded-full bg-green-500/10 text-green-400 text-xs font-semibold">
                <FiCheck />
              </span>
              <span className="text-sm text-slate-300">FastAPI API Services (Live)</span>
            </div>
            <div className="flex items-center gap-3">
              <span className="flex h-6 w-6 items-center justify-center rounded-full bg-green-500/10 text-green-400 text-xs font-semibold">
                <FiCheck />
              </span>
              <span className="text-sm text-slate-300">Celery Tasks Broker (Connected)</span>
            </div>
            <div className="flex items-center gap-3">
              <span className="flex h-6 w-6 items-center justify-center rounded-full bg-green-500/10 text-green-400 text-xs font-semibold">
                <FiCheck />
              </span>
              <span className="text-sm text-slate-300">Postgres Ingestion (Connected)</span>
            </div>
          </div>
        </div>
      </div>

      {loading && (
        <div className="mt-12 flex flex-col items-center justify-center gap-4">
          <div className="h-10 w-10 animate-spin rounded-full border-t-2 border-b-2 border-blue-500"></div>
          <p className="text-sm text-slate-400">Analyzing your dataset...</p>
        </div>
      )}

      {/* Analysis Output Section */}
      {!loading && analysis && (
        <div className="mt-12 space-y-8 animate-fade-in">
          
          {/* Key Metric Gauges */}
          <div className="grid grid-cols-2 gap-4 sm:grid-cols-4">
            <div className="rounded-xl border border-slate-800 bg-slate-900/50 p-5">
              <span className="text-xs font-semibold uppercase tracking-wider text-slate-500">Total Records</span>
              <p className="mt-2 text-2xl font-bold text-white">{analysis.rows}</p>
            </div>
            <div className="rounded-xl border border-slate-800 bg-slate-900/50 p-5">
              <span className="text-xs font-semibold uppercase tracking-wider text-slate-500">Total Columns</span>
              <p className="mt-2 text-2xl font-bold text-white">{analysis.columns}</p>
            </div>
            <div className="rounded-xl border border-slate-800 bg-slate-900/50 p-5">
              <span className="text-xs font-semibold uppercase tracking-wider text-slate-500">Quality Score</span>
              <p className="mt-2 text-2xl font-bold text-green-400">{analysis.quality_score}%</p>
            </div>
            <div className="rounded-xl border border-slate-800 bg-slate-900/50 p-5">
              <span className="text-xs font-semibold uppercase tracking-wider text-slate-500">Security Index</span>
              <p className="mt-2 text-2xl font-bold text-red-400">{analysis.risk_score}%</p>
            </div>
          </div>

          <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
            
            {/* AI Insights */}
            <div className="lg:col-span-2 rounded-2xl border border-slate-800 bg-slate-900/40 p-6 shadow-xl">
              <h3 className="text-lg font-bold text-white tracking-wide">Data Insights</h3>
              <div className="mt-4 space-y-3">
                {analysis.insights?.map((insight, idx) => (
                  <p key={idx} className="text-sm leading-relaxed text-slate-300">• {insight}</p>
                ))}
              </div>
            </div>

            {/* Actions / Export widget */}
            <div className="rounded-2xl border border-slate-800 bg-slate-900/40 p-6 shadow-xl">
              <h3 className="text-lg font-bold text-white tracking-wide">Download Business Report</h3>
              <div className="mt-6 space-y-3">
                <button
                  onClick={() => handleDownloadReport("PDF")}
                  disabled={reportLoading}
                  className="flex w-full items-center justify-between rounded-xl bg-blue-600/10 border border-blue-500/20 py-3.5 px-4 font-semibold text-blue-400 hover:bg-blue-600/20 transition disabled:opacity-50"
                >
                  <span>Interactive PDF Document</span>
                  <FiDownload />
                </button>
                <button
                  onClick={() => handleDownloadReport("EXCEL")}
                  disabled={reportLoading}
                  className="flex w-full items-center justify-between rounded-xl bg-green-600/10 border border-green-500/20 py-3.5 px-4 font-semibold text-green-400 hover:bg-green-600/20 transition disabled:opacity-50"
                >
                  <span>Styled Excel Workbook</span>
                  <FiDownload />
                </button>
              </div>
            </div>
          </div>

          {/* Interactive Plotly Charts */}
          <InteractiveCharts charts={charts} />

          {/* Dynamic Recommendations */}
          <div className="rounded-2xl border border-slate-800 bg-slate-900/40 p-6 shadow-xl">
            <h3 className="text-lg font-bold text-white tracking-wide font-sans">Business Recommendations</h3>
            <div className="mt-4 space-y-3">
              {analysis.recommendations?.map((rec, idx) => (
                <p key={idx} className="text-sm leading-relaxed text-slate-300">• {rec}</p>
              ))}
            </div>
          </div>

        </div>
      )}
    </div>
  );
}