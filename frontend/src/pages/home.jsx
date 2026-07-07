import { useState } from "react";
import FileUpload from "../components/FileUpload";
import Dashboard from "../components/Dashboard";
import Charts from "../components/Charts";
import Insights from "../components/Insights";

function Home() {

    const [data, setData] = useState(null);

    return (
        <div className="min-h-screen bg-slate-100">

            <div className="bg-blue-700 text-white p-6 shadow-lg">

                <h1 className="text-4xl font-bold">
                    InsightFlow AI
                </h1>

                <p className="mt-2 text-blue-100">
                    AI Powered Data Analytics Platform
                </p>

            </div>

            <div className="max-w-7xl mx-auto p-8">

                <FileUpload setData={setData} />

                {data && (
                    <>
                        <Dashboard data={data} />
                        <Charts data={data} />
                        <Insights data={data} />
                    </>
                )}

            </div>

        </div>
    );
}

export default Home;