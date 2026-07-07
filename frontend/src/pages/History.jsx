import { useEffect, useState } from "react";
import axios from "../api/api";

export default function History() {
  const [history, setHistory] = useState([]);
  const [search, setSearch] = useState("");
  const [selectedAnalysis, setSelectedAnalysis] = useState(null);

  useEffect(() => {
    loadHistory();
  }, []);

  // Load Analysis History
  const loadHistory = async () => {
    try {
      const res = await axios.get("/history/");
      setHistory(res.data);
    } catch (err) {
      console.error("Error loading history:", err);
    }
  };

  // View Analysis
  const viewHistory = async (id) => {
    try {
      const res = await axios.get(`/history/${id}`);
      setSelectedAnalysis(res.data);
    } catch (err) {
      console.error("View failed:", err);
    }
  };

  // Delete Analysis
  const deleteHistory = async (id) => {
    const confirmDelete = window.confirm(
      "Are you sure you want to delete this analysis?"
    );

    if (!confirmDelete) return;

    try {
      await axios.delete(`/history/${id}`);
      loadHistory();
    } catch (err) {
      console.error("Delete failed:", err);
    }
  };

  // Search
  const filteredHistory = history.filter((item) =>
    item.filename.toLowerCase().includes(search.toLowerCase())
  );

  return (
    <div className="max-w-7xl mx-auto p-8">

      {/* Header */}

      <div className="flex justify-between items-center mb-8">

        <h1 className="text-4xl font-bold text-blue-700">
          Analysis History
        </h1>

        <input
          type="text"
          placeholder="Search filename..."
          className="border rounded-lg px-4 py-2 w-72 focus:ring-2 focus:ring-blue-500 focus:outline-none"
          value={search}
          onChange={(e) => setSearch(e.target.value)}
        />

      </div>

      {/* History Table */}

      <div className="overflow-x-auto bg-white rounded-xl shadow-xl">

        <table className="min-w-full">

          <thead className="bg-blue-600 text-white">

            <tr>

              <th className="p-4">ID</th>

              <th className="p-4">Filename</th>

              <th className="p-4">Rows</th>

              <th className="p-4">Columns</th>

              <th className="p-4">Date</th>

              <th className="p-4">Actions</th>

            </tr>

          </thead>

          <tbody>

            {filteredHistory.length === 0 ? (

              <tr>

                <td
                  colSpan="6"
                  className="text-center py-10 text-gray-500 text-lg"
                >
                  📂 No analysis found.
                </td>

              </tr>

            ) : (

              filteredHistory.map((item) => (

                <tr
                  key={item.id}
                  className="border-b hover:bg-gray-100 transition text-center"
                >

                  <td className="p-4">{item.id}</td>

                  <td className="p-4 font-semibold">
                    {item.filename}
                  </td>

                  <td className="p-4">
                    {item.rows}
                  </td>

                  <td className="p-4">
                    {item.columns}
                  </td>

                  <td className="p-4">
                    {new Date(item.created_at).toLocaleString()}
                  </td>

                  <td className="p-4">

                    <div className="flex justify-center gap-3">

                      <button
                        onClick={() => viewHistory(item.id)}
                        className="bg-blue-600 hover:bg-blue-700 text-white px-4 py-2 rounded-lg"
                      >
                        View
                      </button>

                      <button
                        onClick={() => deleteHistory(item.id)}
                        className="bg-red-600 hover:bg-red-700 text-white px-4 py-2 rounded-lg"
                      >
                        Delete
                      </button>

                    </div>

                  </td>

                </tr>

              ))

            )}

          </tbody>

        </table>

      </div>
            {/* View Analysis Modal */}

      {selectedAnalysis && (

        <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50">

          <div className="bg-white rounded-2xl shadow-2xl w-[800px] max-w-[95%] max-h-[90vh] overflow-y-auto">

            {/* Header */}

            <div className="flex justify-between items-center border-b p-6">

              <h2 className="text-3xl font-bold text-blue-700">
                Analysis Details
              </h2>

              <button
                onClick={() => setSelectedAnalysis(null)}
                className="text-3xl font-bold text-gray-500 hover:text-red-600"
              >
                ×
              </button>

            </div>

            {/* Body */}

            <div className="p-6">

              <div className="grid grid-cols-2 gap-6">

                <div className="bg-gray-100 rounded-lg p-4">

                  <p className="text-gray-500 font-medium">
                    Filename
                  </p>

                  <p className="text-lg font-semibold">
                    {selectedAnalysis.filename}
                  </p>

                </div>

                <div className="bg-gray-100 rounded-lg p-4">

                  <p className="text-gray-500 font-medium">
                    Rows
                  </p>

                  <p className="text-lg font-semibold">
                    {selectedAnalysis.rows}
                  </p>

                </div>

                <div className="bg-gray-100 rounded-lg p-4">

                  <p className="text-gray-500 font-medium">
                    Columns
                  </p>

                  <p className="text-lg font-semibold">
                    {selectedAnalysis.columns}
                  </p>

                </div>

                <div className="bg-gray-100 rounded-lg p-4">

                  <p className="text-gray-500 font-medium">
                    Missing Values
                  </p>

                  <p className="text-lg font-semibold text-red-600">
                    {selectedAnalysis.missing_values}
                  </p>

                </div>

                <div className="bg-gray-100 rounded-lg p-4">

                  <p className="text-gray-500 font-medium">
                    Duplicate Rows
                  </p>

                  <p className="text-lg font-semibold">
                    {selectedAnalysis.duplicate_rows}
                  </p>

                </div>

                <div className="bg-gray-100 rounded-lg p-4">

                  <p className="text-gray-500 font-medium">
                    Created At
                  </p>

                  <p className="text-lg font-semibold">
                    {new Date(
                      selectedAnalysis.created_at
                    ).toLocaleString()}
                  </p>

                </div>

              </div>

              {/* AI Insights */}

              <div className="mt-8">

                <h3 className="text-2xl font-bold text-blue-700 mb-4">
                  🤖 AI Insights
                </h3>

                <div className="bg-blue-50 border border-blue-200 rounded-xl p-5">

                  <pre className="whitespace-pre-wrap text-gray-700 leading-7">
                    {selectedAnalysis.insights}
                  </pre>

                </div>

              </div>
                            {/* Footer */}

              <div className="flex justify-end gap-4 mt-8">

                <button
                  onClick={() => setSelectedAnalysis(null)}
                  className="px-6 py-3 bg-gray-500 hover:bg-gray-600 text-white rounded-lg transition"
                >
                  Close
                </button>

                <button
                  className="px-6 py-3 bg-green-600 hover:bg-green-700 text-white rounded-lg transition"
                  onClick={() =>
                    alert("Download Report feature coming in next update 🚀")
                  }
                >
                  Download Report
                </button>

              </div>

            </div>

          </div>

        </div>

      )}

    </div>
  );
}
      
