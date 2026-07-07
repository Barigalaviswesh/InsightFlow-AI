import { Link } from "react-router-dom";

export default function Navbar() {

    return (

        <nav className="bg-blue-700 text-white shadow">

            <div className="max-w-7xl mx-auto flex justify-between items-center p-4">

                <h1 className="text-2xl font-bold">
                    InsightFlow AI
                </h1>

                <div className="flex gap-6">

                    <Link
                        to="/"
                        className="hover:text-yellow-300"
                    >
                        Dashboard
                    </Link>

                    <Link
                        to="/history"
                        className="hover:text-yellow-300"
                    >
                        History
                    </Link>

                </div>

            </div>

        </nav>

    );
}