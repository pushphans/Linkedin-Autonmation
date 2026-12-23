import { useEffect, useState } from "react";
import { api } from "../api";
import type { ActivityRecord } from "../api";

export default function ActivityPage() {
  const [activity, setActivity] = useState<ActivityRecord[]>([]);

  useEffect(() => {
    api.listActivity().then(setActivity).catch(() => {});
  }, []);

  return (
    <div>
      <h2>Activity Log</h2>
      <ul>
        {activity.map((a) => (
          <li key={a.id}>
            <span>{a.message}</span>
          </li>
        ))}
      </ul>
    </div>
  );
}
