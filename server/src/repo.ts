import { promises as fs } from "node:fs";
import { createHash, randomUUID } from "node:crypto";
import path from "node:path";
import { fileURLToPath } from "node:url";
import type { SnapEvent, NewEvent, EventPatch } from "./types.js";

const projectRoot = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "../..");

export interface EventRepo {
  list(): Promise<SnapEvent[]>;
  add(e: NewEvent): Promise<SnapEvent | null>; // null = duplicate
  update(id: string, patch: EventPatch): Promise<SnapEvent | null>;
  remove(id: string): Promise<boolean>;
}

export class JsonFileRepo implements EventRepo {
  constructor(private file = path.join(projectRoot, "data", "events.json")) {}

  private async load(): Promise<SnapEvent[]> {
    try {
      const contents = await fs.readFile(this.file, "utf8");
      const parsed: unknown = JSON.parse(contents);
      if (!Array.isArray(parsed)) {
        throw new Error(`Invalid event data in ${this.file}: expected an array.`);
      }
      return parsed as SnapEvent[];
    } catch (error) {
      if (error instanceof Error && "code" in error && error.code === "ENOENT") return [];
      throw error;
    }
  }
  private async save(all: SnapEvent[]) {
    await fs.mkdir(path.dirname(this.file), { recursive: true });
    await fs.writeFile(this.file, JSON.stringify(all, null, 2));
  }

  async list() {
    const all = await this.load();
    return all.sort((a, b) =>
      a.time && b.time ? a.time.localeCompare(b.time) : a.time ? -1 : b.time ? 1 : 0);
  }
  async add(e: NewEvent) {
    const all = await this.load();
    const textHash = createHash("sha256").update(e.rawText).digest("hex");
    if (all.some(x => x.textHash === textHash)) return null;
    const ev: SnapEvent = { ...e, id: randomUUID(), textHash, createdAt: new Date().toISOString() };
    all.push(ev);
    await this.save(all);
    return ev;
  }
  async update(id: string, patch: EventPatch) {
    const all = await this.load();
    const i = all.findIndex(x => x.id === id);
    if (i < 0) return null;
    all[i] = { ...all[i], ...patch };
    await this.save(all);
    return all[i];
  }
  async remove(id: string) {
    const all = await this.load();
    const next = all.filter(x => x.id !== id);
    if (next.length === all.length) return false;
    await this.save(next);
    return true;
  }
}