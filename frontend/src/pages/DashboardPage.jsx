import { useState } from "react";

import FileUpload from "../components/FileUpload";
import Dashboard from "../components/Dashboard";
import Charts from "../components/Charts";
import Insights from "../components/Insights";
import DownloadButton from "../components/DownloadButton";

export default function DashboardPage() {

    const [data, setData] = useState(null);

    return (
        <div className="max-w-7xl mx-auto p-8">

            <FileUpload setData={setData} />

            {data && (
                <>
                    <Dashboard data={data} />
                    <Charts data={data} />
                    <Insights data={data} />
                    <DownloadButton data={data} />
                </>
            )}

        </div>
    );
}