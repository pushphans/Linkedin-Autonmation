import { useEffect, useState } from "react";
import { api } from "../api";
import type { JobRecord } from "../api";

export default function JobsPage() {
  const [jobs, setJobs] = useState<JobRecord[]>([]);

  useEffect(() => {
    api.listJobs().then(setJobs).catch(() => {});
  }, []);

  return (
    <div>
      <h2>Jobs</h2>
      <ul>
        {jobs.map((j) => (
          <li key={j.id}>
            <span>{j.title}</span>
            <span>{j.company}</span>
            <span>{j.location}</span>
            <span>{`score: ${j.score}`}</span>
            <span>{j.match_reason}</span>
          </li>
        ))}
      </ul>
    </div>
  );
}
