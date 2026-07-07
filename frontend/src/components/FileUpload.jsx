import { useState } from "react";
import API from "../api/api";

function FileUpload({ setData }) {
  const [file, setFile] = useState(null);
  const [loading, setLoading] = useState(false);

  const uploadFile = async () => {
    if (!file) {
      alert("Please select a file.");
      return;
    }

    setLoading(true);

    const formData = new FormData();
    formData.append("file", file);

    try {
      const response = await API.post("/upload/", formData, {
        headers: {
          "Content-Type": "multipart/form-data",
        },
      });

      setData(response.data);
      alert("Upload Successful!");
    } catch (error) {
      console.error(error);
      alert("Upload Failed!");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="bg-white rounded-2xl shadow-lg p-8 mt-8">

      <h2 className="text-3xl font-bold text-gray-800 mb-2">
        📂 Upload Dataset
      </h2>

      <p className="text-gray-500 mb-6">
        Upload CSV or Excel files to generate analytics and AI insights.
      </p>

      <div className="border-2 border-dashed border-blue-400 rounded-xl p-8 text-center bg-blue-50">

        <input
          type="file"
          onChange={(e) => setFile(e.target.files[0])}
          className="mb-4"
        />

        {file && (
          <p className="text-green-600 font-semibold mb-4">
            Selected File: {file.name}
          </p>
        )}

        <button
          onClick={uploadFile}
          disabled={loading}
          className="bg-blue-600 hover:bg-blue-700 text-white px-8 py-3 rounded-xl font-semibold transition"
        >
          {loading ? "Uploading..." : "Upload Dataset"}
        </button>

      </div>

    </div>
  );
}

export default FileUpload;