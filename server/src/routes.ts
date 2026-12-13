import { Router } from "express";
import { z } from "zod";
import { TAGS } from "./types.js";
import type { EventRepo } from "./repo.js";

const createSchema = z.object({
  title: z.string().min(1),
  time: z.string().nullable(),
  summary: z.string().default(""),
  tag: z.enum(TAGS),
  rawText: z.string().min(1),
});
const patchSchema = z.object({
  title: z.string().min(1),
  time: z.string().nullable(),
  summary: z.string(),
  tag: z.enum(TAGS),
}).partial();

export function eventsRouter(repo: EventRepo) {
  const r = Router();

  r.get("/", async (_req, res) => res.json(await repo.list()));

  r.post("/", async (req, res) => {
    const p = createSchema.safeParse(req.body);
    if (!p.success) return res.status(400).json(p.error.flatten());
    const ev = await repo.add(p.data);
    if (!ev) return res.status(409).json({ error: "duplicate" });
    res.status(201).json(ev);
  });

  r.patch("/:id", async (req, res) => {
    const p = patchSchema.safeParse(req.body);
    if (!p.success) return res.status(400).json(p.error.flatten());
    const ev = await repo.update(req.params.id, p.data);
    ev ? res.json(ev) : res.sendStatus(404);
  });

  r.delete("/:id", async (req, res) => {
    (await repo.remove(req.params.id)) ? res.sendStatus(204) : res.sendStatus(404);
  });

  return r;
}