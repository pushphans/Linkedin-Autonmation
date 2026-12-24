export interface ResumeRecord {
  id: string;
  file_name: string;
  file_path: string | null;
  content: string | null;
  is_active: boolean;
}

export interface JobRecord {
  id: string;
  title: string;
  company: string | null;
  url: string | null;
  source: string | null;
  location: string | null;
  score: number | null;
  match_reason: string | null;
  discovered_at: string | null;
}

export interface ApplicationRecord {
  id: string;
  job_id: string | null;
  resume_id: string | null;
  run_id: string | null;
  status: string;
  applied_at: string | null;
  error_message: string | null;
  raw_payload: string | null;
}

export interface ContactRecord {
  id: string;
  name: string | null;
  email: string | null;
  linkedin_url: string | null;
  company: string | null;
  source: string | null;
  found_at: string | null;
}

export interface MessageRecord {
  id: string;
  contact_id: string | null;
  channel: string;
  subject: string | null;
  body: string | null;
  status: string;
  sent_at: string | null;
  run_id: string | null;
  error_message: string | null;
  to?: string | null;
}

export interface ActivityRecord {
  id: number;
  run_id: string | null;
  level: string;
  message: string;
  created_at: string;
}

export interface Config {
  max_applies_per_day: number;
  dry_run: boolean;
  keywords: string[];
}

const BASE = ((import.meta as Record<string, unknown>).env?.VITE_API_URL as string | undefined) ?? "http://localhost:8000";

async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
  const response = await fetch(`${BASE}${path}`, {
    ...options,
    method: options.method ?? "GET",
    headers: {
      "Content-Type": "application/json",
      ...(options.headers as Record<string, string> | undefined),
    },
  });
  if (!response.ok) {
    throw new Error(`Request failed: ${response.status}`);
  }
  return response.json() as Promise<T>;
}

export const api = {
  health: () => request<{ status: string }>("/api/health"),
  listResumes: () => request<ResumeRecord[]>("/api/resumes"),
  createResume: (payload: { file_name: string; content?: string; file_path?: string }) =>
    request<ResumeRecord>("/api/resumes", { method: "POST", body: JSON.stringify(payload) }),
  setActiveResume: (resumeId: string) =>
    request<{ ok: boolean }>(`/api/resumes/${resumeId}/set-active`, { method: "POST" }),
  getConfig: () => request<Config>("/api/config"),
  updateConfig: (config: Record<string, unknown>) =>
    request<Config>("/api/config", { method: "POST", body: JSON.stringify(config) }),
  triggerRun: (trigger: "manual" | "schedule") =>
    request<{ run_id: string }>("/api/run", { method: "POST", body: JSON.stringify({ trigger }) }),
  listJobs: () => request<JobRecord[]>("/api/jobs"),
  listApplications: () => request<ApplicationRecord[]>("/api/applications"),
  listContacts: () => request<ContactRecord[]>("/api/outreach/contacts"),
  listMessages: () => request<MessageRecord[]>("/api/outreach/messages"),
  listActivity: () => request<ActivityRecord[]>("/api/activity"),
};
