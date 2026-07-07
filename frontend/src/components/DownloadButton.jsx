function DownloadButton({ data }) {
  if (!data) return null;

  const downloadFile = () => {
    window.open(
      `http://127.0.0.1:8000${data.cleaned_file}`,
      "_blank"
    );
  };

  return (
    <div className="mt-10 text-center">

      <button
        onClick={downloadFile}
        className="bg-green-600 hover:bg-green-700 text-white px-8 py-3 rounded-xl shadow-lg transition"
      >
        ⬇ Download Cleaned CSV
      </button>

    </div>
  );
}

export default DownloadButton;