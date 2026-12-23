import { useEffect, useState } from "react";
import { api } from "../api";
import type { ResumeRecord } from "../api";

export default function ResumePage() {
  const [resumes, setResumes] = useState<ResumeRecord[]>([]);
  const [fileName, setFileName] = useState("");
  const [content, setContent] = useState("");

  useEffect(() => {
    api.listResumes().then(setResumes).catch(() => {});
  }, []);

  const refresh = () => {
    api.listResumes().then(setResumes).catch(() => {});
  };

  const upload = async (e: React.FormEvent) => {
    e.preventDefault();
    await api.createResume({ file_name: fileName, content });
    setFileName("");
    setContent("");
  };

  const setActive = async (resumeId: string) => {
    await api.setActiveResume(resumeId);
    refresh();
  };

  return (
    <div>
      <h2>Resume</h2>
      <form onSubmit={upload}>
        <input
          placeholder="File name"
          value={fileName}
          onChange={(e) => setFileName(e.target.value)}
        />
        <textarea
          placeholder="Content"
          value={content}
          onChange={(e) => setContent(e.target.value)}
        />
        <button type="submit">Upload</button>
      </form>
      <ul>
        {resumes.map((r) => (
          <li key={r.id}>
            {r.file_name}
            <button onClick={() => setActive(r.id)}>Set active</button>
          </li>
        ))}
      </ul>
    </div>
  );
}
