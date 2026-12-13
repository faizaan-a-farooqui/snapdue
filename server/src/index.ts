import express from "express";
import cors from "cors";
import path from "node:path";
import { existsSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { JsonFileRepo } from "./repo.js";
import { eventsRouter } from "./routes.js";

const projectRoot = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "../..");
const app = express();
app.use(cors());
app.use(express.json({ limit: "1mb" }));
app.use("/api/events", eventsRouter(new JsonFileRepo()));

// production: serve the built React app
const dist = path.join(projectRoot, "web", "dist");
if (existsSync(dist)) {
  app.use(express.static(dist));
  app.get("/{*path}", (req, res, next) => {
    if (req.path.startsWith("/api/")) return next();
    return res.sendFile(path.join(dist, "index.html"));
  });
}

const port = Number(process.env.PORT ?? 3000);
app.listen(port, () => console.log(`API on http://localhost:${port}`));