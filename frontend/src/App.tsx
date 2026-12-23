import { useState } from "react";
import Dashboard from "./pages/Dashboard";
import ResumePage from "./pages/ResumePage";
import JobsPage from "./pages/JobsPage";
import ApplicationsPage from "./pages/ApplicationsPage";
import OutreachPage from "./pages/OutreachPage";
import ActivityPage from "./pages/ActivityPage";
import SettingsPage from "./pages/SettingsPage";

const PAGES = [
  { id: "dashboard", label: "Dashboard", component: Dashboard },
  { id: "resume", label: "Resume", component: ResumePage },
  { id: "jobs", label: "Jobs", component: JobsPage },
  { id: "applications", label: "Applications", component: ApplicationsPage },
  { id: "outreach", label: "Cold Email", component: OutreachPage },
  { id: "activity", label: "Activity Log", component: ActivityPage },
  { id: "settings", label: "Settings", component: SettingsPage },
];

export default function App() {
  const [page, setPage] = useState("dashboard");
  const Current = PAGES.find((p) => p.id === page)?.component ?? Dashboard;
  return (
    <div>
      <h1>LinkedIn Autonmation</h1>
      <nav>
        {PAGES.map((p) => (
          <button key={p.id} onClick={() => setPage(p.id)}>
            {p.label}
          </button>
        ))}
      </nav>
      <Current />
    </div>
  );
}
