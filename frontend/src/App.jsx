import { Routes, Route } from "react-router-dom";

import Navbar from "./components/Navbar";

import DashboardPage from "./pages/DashboardPage";
import History from "./pages/History";

function App() {

    return (
        <div className="min-h-screen bg-slate-100">

            <Navbar />

            <Routes>

                <Route
                    path="/"
                    element={<DashboardPage />}
                />

                <Route
                    path="/history"
                    element={<History />}
                />

            </Routes>

        </div>
    );
}

export default App;