export const TAGS = ["academic", "recreational", "cocurricular", "none"] as const;
export type Tag = (typeof TAGS)[number];

export interface SnapEvent {
  id: string;
  title: string;
  time: string | null; // ISO8601 or null
  summary: string;
  tag: Tag;
  rawText: string;
  textHash: string;
  createdAt: string;
}
export type NewEvent = Omit<SnapEvent, "id" | "createdAt" | "textHash">;
export type EventPatch = Partial<Pick<SnapEvent, "title" | "time" | "summary" | "tag">>;