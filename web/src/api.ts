import type { SnapEvent } from "./types";

async function req<T>(url: string, init?: RequestInit): Promise<T> {
  const r = await fetch(url, { headers: { "Content-Type": "application/json" }, ...init });
  if (!r.ok) throw new Error(`${r.status} ${await r.text()}`);
  return r.status === 204 ? (undefined as T) : r.json();
}

export const api = {
  list: () => req<SnapEvent[]>("/api/events"),
  update: (id: string, patch: Partial<Pick<SnapEvent, "title" | "time" | "summary" | "tag">>) =>
    req<SnapEvent>(`/api/events/${id}`, { method: "PATCH", body: JSON.stringify(patch) }),
  remove: (id: string) => req<void>(`/api/events/${id}`, { method: "DELETE" }),
};