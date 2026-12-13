import { useState } from "react";
import type { SnapEvent, Tag } from "./types";

interface Props {
  event: SnapEvent;
  onSave: (id: string, patch: Partial<SnapEvent>) => Promise<void>;
  onDelete: (id: string) => Promise<void>;
  onClose: () => void;
}

export default function EditPanel({ event, onSave, onDelete, onClose }: Props) {
  const [title, setTitle] = useState(event.title);
  const [time, setTime] = useState(event.time?.slice(0, 16) ?? "");
  const [summary, setSummary] = useState(event.summary);
  const [tag, setTag] = useState<Tag>(event.tag);

  return (
    <aside className="panel">
      <label>Title<input value={title} onChange={e => setTitle(e.target.value)} /></label>
      <label>When
        <input type="datetime-local" value={time} onChange={e => setTime(e.target.value)} />
      </label>
      <label>Summary<textarea value={summary} onChange={e => setSummary(e.target.value)} /></label>
      <label>Tag
        <select value={tag} onChange={e => setTag(e.target.value as Tag)}>
          <option value="academic">Academic</option>
          <option value="recreational">Recreational</option>
          <option value="cocurricular">Co-curricular</option>
          <option value="none">None</option>
        </select>
      </label>
      <div className="row">
        <button onClick={() => onSave(event.id, { title, time: time || null, summary, tag })}>Save</button>
        <button onClick={() => onDelete(event.id)}>Delete</button>
        <button onClick={onClose}>Close</button>
      </div>
    </aside>
  );
}