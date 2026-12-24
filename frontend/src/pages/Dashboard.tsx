import { useEffect, useState } from "react";
import { api } from "../api";
import type { ResumeRecord, JobRecord, ApplicationRecord, MessageRecord } from "../api";

export default function Dashboard() {
  const [resumes, setResumes] = useState<ResumeRecord[]>([]);
  const [jobs, setJobs] = useState<JobRecord[]>([]);
  const [applications, setApplications] = useState<ApplicationRecord[]>([]);
  const [messages, setMessages] = useState<MessageRecord[]>([]);

  const refresh = () => {
    api.listResumes().then(setResumes).catch(() => {});
    api.listJobs().then(setJobs).catch(() => {});
    api.listApplications().then(setApplications).catch(() => {});
    api.listMessages().then(setMessages).catch(() => {});
  };

  useEffect(() => {
    refresh();
  }, []);

  const runNow = async () => {
    await api.triggerRun("manual");
    refresh();
  };

  return (
    <div>
      <h2>Overview</h2>
      <p>Resumes: {resumes.length}</p>
      <p>Jobs found: {jobs.length}</p>
      <p>Applications: {applications.length}</p>
      <p>Messages sent: {messages.length}</p>
      <button onClick={runNow}>Run now</button>
    </div>
  );
}
