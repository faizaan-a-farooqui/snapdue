export type Tag = "academic" | "recreational" | "cocurricular" | "none";
export interface SnapEvent {
  id: string; title: string; time: string | null;
  summary: string; tag: Tag; rawText: string; createdAt: string;
}
export const TAG_COLORS: Record<Tag, string> = {
  academic: "#3b82f6", recreational: "#22c55e", cocurricular: "#f97316", none: "#64748b",
};