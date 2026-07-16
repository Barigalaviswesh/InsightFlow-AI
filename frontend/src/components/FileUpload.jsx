import { useState } from "react";
import api from "../api/api";
import { FiUploadCloud, FiFile, FiCheckCircle } from "react-icons/fi";

export default function FileUpload({ onUploadSuccess }) {
  const [file, setFile] = useState(null);
  const [loading, setLoading] = useState(false);
  const [dragOver, setDragOver] = useState(false);

  const handleUpload = async () => {
    if (!file) return;

    setLoading(true);
    const formData = new FormData();
    formData.append("file", file);

    try {
      const response = await api.post("/api/v1/datasets/upload", formData, {
        headers: { "Content-Type": "multipart/form-data" }
      });
      onUploadSuccess(response.data);
    } catch (error) {
      console.error(error);
      alert(error.response?.data?.error?.message || error.response?.data?.detail || "Upload failed");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="rounded-2xl border border-slate-800 bg-slate-900/40 p-6 shadow-xl backdrop-blur-md">
      <h2 className="text-xl font-bold text-white tracking-wide">Upload Dataset</h2>
      <p className="mt-1 text-sm text-slate-400">Upload a CSV or Excel file to start analyzing your data.</p>
      
      <div
        onDragOver={(e) => { e.preventDefault(); setDragOver(true); }}
        onDragLeave={() => setDragOver(false)}
        onDrop={(e) => {
          e.preventDefault();
          setDragOver(false);
          if (e.dataTransfer.files?.[0]) setFile(e.dataTransfer.files[0]);
        }}
        className={`mt-6 flex flex-col items-center justify-center rounded-xl border-2 border-dashed p-8 text-center transition-all ${
          dragOver ? "border-blue-500 bg-blue-500/5" : "border-slate-800 hover:border-slate-700 bg-slate-950/20"
        }`}
      >
        <input
          type="file"
          id="file-upload-input"
          className="hidden"
          accept=".csv,.xlsx,.xls"
          onChange={(e) => { if (e.target.files?.[0]) setFile(e.target.files[0]); }}
        />
        
        <label htmlFor="file-upload-input" className="cursor-pointer group flex flex-col items-center">
          <FiUploadCloud className="text-4xl text-slate-500 group-hover:text-blue-400 transition" />
          <span className="mt-3 text-sm font-semibold text-slate-300">Click to upload or drag & drop</span>
          <span className="mt-1 text-xs text-slate-500">Supports CSV, XLS, XLSX up to 50MB</span>
        </label>

        {file && (
          <div className="mt-4 flex items-center gap-2 rounded-lg bg-blue-500/10 border border-blue-500/20 py-2 px-4 text-xs font-medium text-blue-400">
            <FiFile />
            <span>{file.name} ({(file.size / 1024).toFixed(1)} KB)</span>
            <FiCheckCircle className="ml-1" />
          </div>
        )}
      </div>

      {file && (
        <button
          onClick={handleUpload}
          disabled={loading}
          className="mt-4 w-full rounded-xl bg-blue-600 py-3 font-semibold text-white transition hover:bg-blue-700 active:scale-[0.99] disabled:opacity-50"
        >
          {loading ? "Analyzing..." : "Run Analysis"}
        </button>
      )}
    </div>
  );
}