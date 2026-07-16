import { useState } from "react";
import { Link, useLocation } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { FiTrendingUp, FiFolder, FiGrid, FiSettings, FiLogOut, FiChevronLeft, FiChevronRight } from "react-icons/fi";

export default function Sidebar() {
  const [collapsed, setCollapsed] = useState(false);
  const { logout, user } = useAuth();
  const location = useLocation();

  const menuItems = [
    { name: "Dashboard", path: "/", icon: <FiGrid /> },
    { name: "Uploads History", path: "/history", icon: <FiFolder /> },
    { name: "Settings", path: "/settings", icon: <FiSettings /> }
  ];

  return (
    <aside
      className={`relative min-h-screen border-r border-slate-800 bg-slate-950 text-slate-400 transition-all duration-300 ${
        collapsed ? "w-20" : "w-64"
      }`}
    >
      {/* Collapse Toggle */}
      <button
        onClick={() => setCollapsed(!collapsed)}
        className="absolute -right-3.5 top-8 flex h-7 w-7 items-center justify-center rounded-full border border-slate-800 bg-slate-900 text-slate-400 shadow-md hover:text-white"
      >
        {collapsed ? <FiChevronRight /> : <FiChevronLeft />}
      </button>

      {/* Brand Header */}
      <div className="flex h-20 items-center gap-3 px-6">
        <span className="text-2xl text-blue-500"><FiTrendingUp /></span>
        {!collapsed && (
          <span className="text-lg font-bold text-white tracking-wider">InsightFlow AI</span>
        )}
      </div>

      {/* Navigation Items */}
      <nav className="mt-6 space-y-1.5 px-3">
        {menuItems.map((item) => {
          const active = location.pathname === item.path;
          return (
            <Link
              key={item.name}
              to={item.path}
              className={`flex items-center gap-4 rounded-xl py-3 px-4 font-medium transition active:scale-[0.98] ${
                active
                  ? "bg-blue-600/10 text-blue-400 border border-blue-500/20"
                  : "hover:bg-slate-900/50 hover:text-slate-200"
              }`}
            >
              <span className="text-xl">{item.icon}</span>
              {!collapsed && <span>{item.name}</span>}
            </Link>
          );
        })}
      </nav>

      {/* User Footer Profile & Logout */}
      <div className="absolute bottom-6 w-full px-3">
        {!collapsed && user && (
          <div className="mb-4 flex items-center gap-3 rounded-xl bg-slate-900/40 p-3 border border-slate-900">
            <div className="flex h-10 w-10 items-center justify-center rounded-full bg-blue-600 font-bold text-white">
              {user.username[0].toUpperCase()}
            </div>
            <div className="overflow-hidden">
              <p className="text-sm font-semibold text-white truncate">{user.username}</p>
              <p className="text-xs text-slate-500 truncate">{user.email}</p>
            </div>
          </div>
        )}
        <button
          onClick={logout}
          className="flex w-full items-center gap-4 rounded-xl py-3 px-4 font-medium transition hover:bg-red-500/10 hover:text-red-400"
        >
          <span className="text-xl"><FiLogOut /></span>
          {!collapsed && <span>Sign Out</span>}
        </button>
      </div>
    </aside>
  );
}
