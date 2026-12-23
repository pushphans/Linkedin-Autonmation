import { useEffect, useState } from "react";
import { api } from "../api";
import type { Config } from "../api";

export default function SettingsPage() {
  const [config, setConfig] = useState<Config | null>(null);
  const [maxAppliesPerDay, setMaxAppliesPerDay] = useState("");
  const [dryRun, setDryRun] = useState(false);
  const [keywordsInput, setKeywordsInput] = useState("");

  useEffect(() => {
    api.getConfig()
      .then((c) => {
        setConfig(c);
        setMaxAppliesPerDay(String(c.max_applies_per_day));
        setDryRun(c.dry_run);
        setKeywordsInput((c.keywords ?? []).join(", "));
      })
      .catch(() => {});
  }, []);

  if (config === null) {
    return <div><h2>Settings</h2></div>;
  }

  const save = async (e: React.FormEvent) => {
    e.preventDefault();
    const keywords = keywordsInput
      .split(",")
      .map((k) => k.trim())
      .filter(Boolean);
    await api.updateConfig({
      max_applies_per_day: Number(maxAppliesPerDay),
      dry_run: dryRun,
      keywords,
    });
    api.getConfig().then(setConfig).catch(() => {});
  };

  return (
    <div>
      <h2>Settings</h2>
      <p>Max applies per day: {config.max_applies_per_day}</p>
      <ul>
        {(config.keywords ?? []).map((k) => (
          <li key={k}>{k}</li>
        ))}
      </ul>
      <form onSubmit={save}>
        <input
          placeholder="Max applies per day"
          value={maxAppliesPerDay}
          onChange={(e) => setMaxAppliesPerDay(e.target.value)}
        />
        <label>
          <input
            type="checkbox"
            checked={dryRun}
            onChange={(e) => setDryRun(e.target.checked)}
          />{" "}
          dry_run
        </label>
        <input
          placeholder="Keywords (comma separated)"
          value={keywordsInput}
          onChange={(e) => setKeywordsInput(e.target.value)}
        />
        <button type="submit">Save</button>
      </form>
    </div>
  );
}
