import { useEffect, useState } from "react";
import { api } from "../api";
import type { ApplicationRecord } from "../api";

export default function ApplicationsPage() {
  const [applications, setApplications] = useState<ApplicationRecord[]>([]);

  useEffect(() => {
    api.listApplications().then(setApplications).catch(() => {});
  }, []);

  return (
    <div>
      <h2>Applications</h2>
      <ul>
        {applications.map((a) => (
          <li key={a.id}>
            <span>{a.job_id}</span>
            <span>{a.status}</span>
          </li>
        ))}
      </ul>
    </div>
  );
}
