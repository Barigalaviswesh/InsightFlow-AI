import { useEffect, useState } from "react";
import api from "../api/api";
import { FiSearch, FiTrash2, FiFileText, FiRefreshCw, FiChevronLeft, FiChevronRight } from "react-icons/fi";

export default function History() {
  const [datasets, setDatasets] = useState([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [pages, setPages] = useState(1);
  const [search, setSearch] = useState("");
  const [loading, setLoading] = useState(false);
  
  const [selectedAnalysis, setSelectedAnalysis] = useState(null);
  const [analysisLoading, setAnalysisLoading] = useState(false);

  useEffect(() => {
    loadHistory();
  }, [page, search]);

  const loadHistory = async () => {
    setLoading(true);
    try {
      const res = await api.get("/api/v1/datasets/", {
        params: {
          page: page,
          limit: 8,
          search: search || undefined
        }
      });
      setDatasets(res.data.items);
      setTotal(res.data.total);
      setPages(res.data.pages);
    } catch (err) {
      console.error("Error loading upload list history:", err);
    } finally {
      setLoading(false);
    }
  };

  const deleteDataset = async (id) => {
    const confirmDelete = window.confirm("Are you sure you want to soft-delete this dataset record?");
    if (!confirmDelete) return;

    try {
      await api.delete(`/api/v1/datasets/${id}`);
      loadHistory();
    } catch (err) {
      console.error("Failed to delete dataset:", err);
    }
  };

  const viewAnalysis = async (datasetId) => {
    setAnalysisLoading(true);
    try {
      const res = await api.get(`/api/v1/analysis/dataset/${datasetId}`);
      setSelectedAnalysis(res.data);
    } catch (err) {
      alert("Analysis history records pending or failed to parse.");
    } finally {
      setAnalysisLoading(false);
    }
  };

  return (
    <div className="flex-1 overflow-y-auto bg-slate-950 p-6 md:p-8 text-white">
      {/* Header */}
      <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between mb-8">
        <div>
          <h1 className="text-3xl font-extrabold tracking-tight">Upload History</h1>
          <p className="text-sm text-slate-400">View and explore historically indexed spreadsheets.</p>
        </div>
        
        {/* Search */}
        <div className="relative">
          <span className="absolute inset-y-0 left-0 flex items-center pl-3 text-slate-500">
            <FiSearch />
          </span>
          <input
            type="text"
            placeholder="Search filenames..."
            className="w-72 rounded-lg border border-slate-800 bg-slate-900/50 py-2 pl-10 pr-4 text-sm text-white placeholder-slate-500 outline-none transition focus:border-blue-500"
            value={search}
            onChange={(e) => { setSearch(e.target.value); setPage(1); }}
          />
        </div>
      </div>

      {loading ? (
        <div className="flex h-64 items-center justify-center">
          <div className="h-10 w-10 animate-spin rounded-full border-t-2 border-b-2 border-blue-500"></div>
        </div>
      ) : (
        <div className="rounded-2xl border border-slate-800 bg-slate-900/40 shadow-xl overflow-hidden">
          <table className="w-full text-left text-sm text-slate-400">
            <thead className="bg-slate-950 text-xs font-semibold uppercase tracking-wider text-slate-400 border-b border-slate-800">
              <tr>
                <th className="py-4 px-6">Dataset Name</th>
                <th className="py-4 px-6">Size</th>
                <th className="py-4 px-6">Format</th>
                <th className="py-4 px-6">Upload Date</th>
                <th className="py-4 px-6">Profiling Status</th>
                <th className="py-4 px-6 text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800">
              {datasets.length === 0 ? (
                <tr>
                  <td colSpan="6" className="text-center py-12 text-slate-500">
                    No matching spreadsheets found.
                  </td>
                </tr>
              ) : (
                datasets.map((item) => (
                  <tr key={item.id} className="hover:bg-slate-900/30 transition">
                    <td className="py-4 px-6 font-semibold text-white truncate max-w-xs">
                      {item.filename}
                    </td>
                    <td className="py-4 px-6">
                      {(item.file_size / 1024).toFixed(1)} KB
                    </td>
                    <td className="py-4 px-6">
                      <span className="rounded-md bg-blue-500/10 border border-blue-500/20 py-1 px-2.5 text-xs text-blue-400">
                        {item.file_format}
                      </span>
                    </td>
                    <td className="py-4 px-6">
                      {new Date(item.created_at).toLocaleDateString()}
                    </td>
                    <td className="py-4 px-6">
                      {item.is_cleaned ? (
                        <span className="text-green-400 font-semibold flex items-center gap-1.5">
                          <span className="h-2 w-2 rounded-full bg-green-400 animate-pulse"></span>
                          Analyzed
                        </span>
                      ) : (
                        <span className="text-amber-400 font-semibold flex items-center gap-1.5">
                          <span className="h-2 w-2 rounded-full bg-amber-400"></span>
                          Pending
                        </span>
                      )}
                    </td>
                    <td className="py-4 px-6 text-right">
                      <div className="flex justify-end gap-3">
                        <button
                          onClick={() => viewAnalysis(item.id)}
                          className="flex items-center gap-1 text-xs font-semibold text-blue-400 hover:text-blue-300"
                        >
                          <FiFileText /> Explore
                        </button>
                        <button
                          onClick={() => deleteDataset(item.id)}
                          className="flex items-center gap-1 text-xs font-semibold text-red-500 hover:text-red-400"
                        >
                          <FiTrash2 /> Drop
                        </button>
                      </div>
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>

          {/* Pagination Controls */}
          {pages > 1 && (
            <div className="flex items-center justify-between border-t border-slate-800 bg-slate-950 px-6 py-4">
              <span className="text-xs text-slate-500">
                Showing page {page} of {pages}
              </span>
              <div className="flex gap-2">
                <button
                  disabled={page === 1}
                  onClick={() => setPage(page - 1)}
                  className="flex h-8 w-8 items-center justify-center rounded-lg border border-slate-800 bg-slate-900 text-slate-400 hover:text-white disabled:opacity-30"
                >
                  <FiChevronLeft />
                </button>
                <button
                  disabled={page === pages}
                  onClick={() => setPage(page + 1)}
                  className="flex h-8 w-8 items-center justify-center rounded-lg border border-slate-800 bg-slate-900 text-slate-400 hover:text-white disabled:opacity-30"
                >
                  <FiChevronRight />
                </button>
              </div>
            </div>
          )}
        </div>
      )}

      {/* Analysis Details Drawer/Modal */}
      {selectedAnalysis && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/60 backdrop-blur-sm p-4">
          <div className="w-full max-w-3xl rounded-2xl border border-slate-800 bg-slate-900 p-8 shadow-2xl animate-scale-up max-h-[90vh] overflow-y-auto">
            <div className="flex items-center justify-between border-b border-slate-800 pb-4">
              <h2 className="text-2xl font-bold text-white">Statistical Insights Profile</h2>
              <button
                onClick={() => setSelectedAnalysis(null)}
                className="text-slate-400 hover:text-white text-2xl font-semibold"
              >
                &times;
              </button>
            </div>
            
            <div className="mt-6 space-y-6">
              <div className="grid grid-cols-2 gap-4 sm:grid-cols-4">
                <div className="rounded-xl bg-slate-950 p-4 border border-slate-800/50">
                  <span className="text-xs text-slate-500 font-semibold uppercase">Total Rows</span>
                  <p className="mt-1 text-lg font-bold">{selectedAnalysis.rows}</p>
                </div>
                <div className="rounded-xl bg-slate-950 p-4 border border-slate-800/50">
                  <span className="text-xs text-slate-500 font-semibold uppercase">Columns</span>
                  <p className="mt-1 text-lg font-bold">{selectedAnalysis.columns}</p>
                </div>
                <div className="rounded-xl bg-slate-950 p-4 border border-slate-800/50">
                  <span className="text-xs text-slate-500 font-semibold uppercase">Quality Index</span>
                  <p className="mt-1 text-lg font-bold text-green-400">{selectedAnalysis.quality_score}%</p>
                </div>
                <div className="rounded-xl bg-slate-950 p-4 border border-slate-800/50">
                  <span className="text-xs text-slate-500 font-semibold uppercase">Risk Score</span>
                  <p className="mt-1 text-lg font-bold text-red-400">{selectedAnalysis.risk_score}%</p>
                </div>
              </div>

              <div>
                <h3 className="text-sm font-semibold uppercase tracking-wider text-slate-500">Derived Business Findings</h3>
                <div className="mt-3 space-y-2">
                  {selectedAnalysis.insights?.map((insight, idx) => (
                    <p key={idx} className="text-sm text-slate-300 bg-slate-950 p-3 rounded-lg border border-slate-800/30 leading-relaxed">
                      {insight}
                    </p>
                  ))}
                </div>
              </div>

              <div>
                <h3 className="text-sm font-semibold uppercase tracking-wider text-slate-500">Action Recommendations</h3>
                <div className="mt-3 space-y-2">
                  {selectedAnalysis.recommendations?.map((rec, idx) => (
                    <p key={idx} className="text-sm text-slate-300 bg-slate-950 p-3 rounded-lg border border-slate-800/30 leading-relaxed">
                      {rec}
                    </p>
                  ))}
                </div>
              </div>
            </div>
            
            <div className="mt-8 flex justify-end">
              <button
                onClick={() => setSelectedAnalysis(null)}
                className="rounded-xl bg-slate-800 hover:bg-slate-700 py-2.5 px-6 text-sm font-semibold transition"
              >
                Close Profile
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
