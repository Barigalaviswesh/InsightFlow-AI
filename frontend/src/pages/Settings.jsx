import { useState, useEffect } from "react";
import api from "../api/api";
import { FiCheck, FiSave, FiLock } from "react-icons/fi";

export default function Settings() {
  const [theme, setTheme] = useState("light");
  const [notifications, setNotifications] = useState(true);
  const [oldPassword, setOldPassword] = useState("");
  const [newPassword, setNewPassword] = useState("");
  const [passwordStatus, setPasswordStatus] = useState("");
  const [settingsStatus, setSettingsStatus] = useState("");

  useEffect(() => {
    loadSettings();
  }, []);

  const loadSettings = async () => {
    try {
      const res = await api.get("/api/v1/settings/");
      setTheme(res.data.theme);
      setNotifications(res.data.notifications_enabled);
    } catch (err) {
      console.error(err);
    }
  };

  const handleSaveSettings = async () => {
    setSettingsStatus("");
    try {
      await api.put("/api/v1/settings/", {
        theme: theme,
        notifications_enabled: notifications
      });
      setSettingsStatus("Settings saved successfully.");
      setTimeout(() => setSettingsStatus(""), 3000);
    } catch (err) {
      console.error(err);
      alert("Error saving settings.");
    }
  };

  const handleChangePassword = async (e) => {
    e.preventDefault();
    setPasswordStatus("");
    try {
      await api.post("/api/v1/auth/change-password", {
        old_password: oldPassword,
        new_password: newPassword
      });
      setPasswordStatus("Password changed successfully.");
      setOldPassword("");
      setNewPassword("");
      setTimeout(() => setPasswordStatus(""), 3000);
    } catch (err) {
      setPasswordStatus(err.response?.data?.detail || "Password change failed.");
    }
  };

  return (
    <div className="flex-1 overflow-y-auto bg-slate-950 p-6 md:p-8 text-white">
      <div className="mb-8">
        <h1 className="text-3xl font-extrabold tracking-tight">SaaS Settings</h1>
        <p className="text-sm text-slate-400">Configure theme options and update security credentials.</p>
      </div>

      <div className="grid grid-cols-1 gap-8 lg:grid-cols-2">
        {/* General Options */}
        <div className="rounded-2xl border border-slate-800 bg-slate-900/40 p-6 shadow-xl backdrop-blur-md">
          <h2 className="text-lg font-bold text-white tracking-wide mb-6">Preferences</h2>
          
          <div className="space-y-6">
            <div>
              <label className="block text-sm font-semibold text-slate-400">Select Interface Theme</label>
              <select
                className="mt-2 w-full rounded-xl border border-slate-800 bg-slate-950/50 py-2.5 px-4 text-white outline-none transition focus:border-blue-500"
                value={theme}
                onChange={(e) => setTheme(e.target.value)}
              >
                <option value="light">Light Mode Theme</option>
                <option value="dark">Enterprise Dark Theme</option>
              </select>
            </div>

            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-semibold text-white">Email alerts and notifications</p>
                <p className="text-xs text-slate-500">Receive summaries upon processing task completions.</p>
              </div>
              <input
                type="checkbox"
                checked={notifications}
                onChange={(e) => setNotifications(e.target.checked)}
                className="h-5 w-5 rounded border-slate-800 text-blue-600 bg-slate-950/50 outline-none focus:ring-blue-500"
              />
            </div>

            {settingsStatus && (
              <p className="text-xs text-green-400 font-semibold">{settingsStatus}</p>
            )}

            <button
              onClick={handleSaveSettings}
              className="flex items-center gap-2 rounded-xl bg-blue-600 py-3 px-6 text-sm font-semibold text-white transition hover:bg-blue-700 active:scale-[0.98]"
            >
              <FiSave /> Save Configuration
            </button>
          </div>
        </div>

        {/* Change Password */}
        <div className="rounded-2xl border border-slate-800 bg-slate-900/40 p-6 shadow-xl backdrop-blur-md">
          <h2 className="text-lg font-bold text-white tracking-wide mb-6">Security Access</h2>
          
          <form className="space-y-4" onSubmit={handleChangePassword}>
            <div>
              <label className="block text-sm font-semibold text-slate-400">Old Password</label>
              <input
                type="password"
                required
                className="mt-2 w-full rounded-xl border border-slate-800 bg-slate-950/50 py-2.5 px-4 text-white outline-none transition focus:border-blue-500"
                value={oldPassword}
                onChange={(e) => setOldPassword(e.target.value)}
              />
            </div>

            <div>
              <label className="block text-sm font-semibold text-slate-400">New Password</label>
              <input
                type="password"
                required
                className="mt-2 w-full rounded-xl border border-slate-800 bg-slate-950/50 py-2.5 px-4 text-white outline-none transition focus:border-blue-500"
                value={newPassword}
                onChange={(e) => setNewPassword(e.target.value)}
              />
            </div>

            {passwordStatus && (
              <p className="text-xs font-semibold text-blue-400">{passwordStatus}</p>
            )}

            <button
              type="submit"
              className="flex items-center gap-2 rounded-xl bg-blue-600 py-3 px-6 text-sm font-semibold text-white transition hover:bg-blue-700 active:scale-[0.98]"
            >
              <FiLock /> Change Password
            </button>
          </form>
        </div>
      </div>
    </div>
  );
}
